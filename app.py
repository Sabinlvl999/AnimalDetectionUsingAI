from flask import Flask, render_template, request, jsonify, Response
from ultralytics import YOLO
import os
import uuid
import cv2
import time 
from datetime import datetime
from werkzeug.utils import secure_filename
from collections import defaultdict
current_animals = defaultdict(int)
animal_counts = defaultdict(int)
tracked_animals = {}
camera_enabled = True


app = Flask(__name__)

# Load YOLO model
model = YOLO(r"runs/detect/runs/detect/wildlife_v2_continue-3/weights/best.pt")

# print("Classes in the model:")
# print(model.names)

# Upload configuration
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
DETECTED_FOLDER = os.path.join(app.static_folder, "detected")
SNAPSHOT_FOLDER = os.path.join(app.static_folder, "snapshots")

os.makedirs(SNAPSHOT_FOLDER, exist_ok=True)

os.makedirs(DETECTED_FOLDER, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10MB limit

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

CAMERA_URL = "http://192.168.18.148:8080/video"

camera = cv2.VideoCapture(CAMERA_URL)
camera_connected = camera.isOpened()
latest_frame = None

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    return render_template("index.html")

def generate_frames():
    global latest_frame, camera
    global camera_enabled

    fail_count = 0


    while True:
        if not camera_enabled:

            if camera:
                camera.release()

            camera = None

        try:
                if camera is None or not camera.isOpened():
                    print("Reconnecting camera...")
                    camera = cv2.VideoCapture(CAMERA_URL)
                    time.sleep(1)
                    continue


                success, frame = camera.read()

                if not success:

                    fail_count += 1

                    print(f"Failed to read frame ({fail_count})")

                    if fail_count >= 10:

                        print("Reconnecting camera...")

                        if camera:
                            camera.release()

                        camera = None
                        fail_count = 0

                    time.sleep(0.2)
                    continue

                # Reset failure counter after a successful frame
                fail_count = 0


                results = model.track(
                    frame,
                    persist=True,
                    conf=0.5,
                    tracker="bytetrack.yaml",
                    verbose=False
                    
                )
                result = results[0]

                current_animals.clear()

                if result.boxes is not None:

                    classes = result.boxes.cls.int().cpu().tolist()

                    for cls in classes:
                        animal = result.names[cls]
                        current_animals[animal] += 1

                if result.boxes is not None and result.boxes.id is not None:

                    ids = result.boxes.id.int().cpu().tolist()
                    classes = result.boxes.cls.int().cpu().tolist()

                    for track_id, cls in zip(ids, classes):

                        animal = result.names[cls]

                        if track_id not in tracked_animals:
                            tracked_animals[track_id] = animal
                            animal_counts[animal] += 1


           
                annotated = result.plot()

                latest_frame = annotated.copy()

                ret, buffer = cv2.imencode(".jpg", annotated)

                frame = buffer.tobytes()

                if not ret:
                    continue

            


                yield (
                    b'--frame\r\n'
                    b'Content-Type: image/jpeg\r\n\r\n' 
                    + buffer.tobytes() +
                    b'\r\n'
                )
        except Exception as e:
                print("Camera Error:", e)

                if camera:
                    camera.release()
                camera = None
                time.sleep(2)


@app.route("/toggle_camera", methods=["POST"])
def toggle_camera():

    global camera_enabled
    global camera

    camera_enabled = not camera_enabled

    if camera_enabled:

        if camera is None:
            camera = cv2.VideoCapture(CAMERA_URL)

    else:

        if camera:
            camera.release()

        camera = None

    return jsonify({
        "enabled": camera_enabled
    })
@app.route("/current_animals")
def current_animals_route():
    return jsonify(dict(current_animals))

@app.route("/detection_count")
def get_detection_count():
    return jsonify({
        "count": sum(animal_counts.values())
    })
@app.route("/detection_stats")
def get_detection_stats():
    return jsonify({
        "animals": dict(animal_counts),
        "total": sum(animal_counts.values())
    })     
@app.route("/camera_status")
def camera_status():

    return jsonify({
        "enabled": camera_enabled,
        "connected": camera is not None and camera.isOpened()
    })
@app.route("/reset_counts", methods=["POST"])
def reset_counts():

    animal_counts.clear()
    current_animals.clear()
    tracked_animals.clear()

    return jsonify({
        "success": True
    })

@app.route("/video_feed")
def video_feed():

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )
@app.route("/live")
def live():

    return render_template("live.html")


@app.route("/capture")
def capture():

    global latest_frame

    if latest_frame is None:

        return jsonify({
            "message":"No frame available."
        })

    filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"

    path = os.path.join(SNAPSHOT_FOLDER, filename)

    cv2.imwrite(path, latest_frame)

    return jsonify({
        "message":"Snapshot saved successfully!"
    })


@app.route("/predict", methods=["POST"])
def predict():
    filepath = None

    try:
        # Check file
        if "image" not in request.files:
            return jsonify({"error": "No image uploaded"}), 400

        file = request.files["image"]

        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type"}), 400

        # Secure unique filename
        filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        # Run YOLO prediction
        results = model(filepath, conf=0.4)
        result = results[0]

        # No detections
        if result.boxes is None or len(result.boxes) == 0:
            return jsonify({
                "name": "Not detected",
                "confidence": 0,
                "confidence_level": "None",
                "description": "No object detected. Try a clearer image.",
                "detections": []
            })

        detections = []

        # Extract results safely
        boxes = result.boxes

        cls_ids = boxes.cls.cpu().numpy()
        confs = boxes.conf.cpu().numpy()

        for i, (cls_id, conf) in enumerate(zip(cls_ids, confs)):


            class_name = result.names.get(int(cls_id), "Unknown")

            detections.append({
                "name": class_name,
                "confidence": float(conf),
                "confidence_percentage": f"{conf * 100:.1f}%",
                "bbox": boxes.xyxy[i].tolist()
            })

            if len(detections) == 0:
                return jsonify({
                    "name": "Not detected",
                    "confidence": 0,
                    "confidence_percentage": "0%",
                    "confidence_level": "None",
                    "description": "No animal detected with sufficient confidence.",
                    "detections": []
                 })
        # Sort by confidence
        detections.sort(key=lambda x: x["confidence"], reverse=True)

        primary = detections[0]
        
        animal_name = primary["name"]

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        detected_filename = f"{animal_name}_{timestamp}.jpg"

        detected_path = os.path.join(DETECTED_FOLDER, detected_filename)
        # Draw bounding boxes on the image
        annotated = result.plot()

        # Save detected image
        cv2.imwrite(detected_path, annotated)
        detected_url = f"/static/detected/{detected_filename}"

        # Confidence level logic
        if primary["confidence"] > 0.7:
            confidence_level = "High"
        elif primary["confidence"] > 0.4:
            confidence_level = "Medium"
        else:
            confidence_level = "Low"

        description = (
            f"Detected {primary['name']} with {confidence_level} confidence "
            f"({primary['confidence_percentage']})"
        )

        if len(detections) > 1:
            others = ", ".join(
                [f"{d['name']} ({d['confidence_percentage']})" for d in detections[1:3]]
            )
            description += f". Also detected: {others}"

        return jsonify({

                "name": primary["name"].title(),
                "confidence": primary["confidence"],
                "confidence_percentage": primary["confidence_percentage"],
                "confidence_level": confidence_level,
                "description": description,
                "detections": detections,
                "image": detected_url

            })

    except Exception as e:
        app.logger.error(f"Prediction error: {str(e)}")
        return jsonify({"error": "Server error occurred"}), 500

# finally:
#     if filepath and os.path.exists(filepath):
#         os.remove(filepath)

if __name__ == "__main__":
    app.run(debug=True)