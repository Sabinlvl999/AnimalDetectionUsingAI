from flask import Flask, render_template, request, jsonify
from ultralytics import YOLO
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Load YOLO model
model = YOLO(r"C:\Users\Lenovo\ai_project\runs\detect\train-3\weights\best.pt")

# Upload configuration
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10MB limit

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    return render_template("index.html")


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
        results = model(filepath)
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

        for cls_id, conf in zip(cls_ids, confs):
            class_name = result.names.get(int(cls_id), "Unknown")

            detections.append({
                "name": class_name,
                "confidence": float(conf),
                "confidence_percentage": f"{conf * 100:.1f}%",
                "bbox": boxes.xyxy.tolist()[0]  # optional bounding box
            })

        # Sort by confidence
        detections.sort(key=lambda x: x["confidence"], reverse=True)

        primary = detections[0]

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
            "detections": detections
        })

    except Exception as e:
        app.logger.error(f"Prediction error: {str(e)}")
        return jsonify({"error": "Server error occurred"}), 500

    finally:
        # Always cleanup file
        if filepath and os.path.exists(filepath):
            os.remove(filepath)


if __name__ == "__main__":
    app.run(debug=True)