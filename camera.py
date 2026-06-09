from ultralytics import YOLO
import cv2

model = YOLO(r"C:\Users\Lenovo\ai_project\runs\detect\train-3\weights\best.pt")

cap = cv2.VideoCapture("http://192.168.18.148:8080/video")

cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to get frame")
        break

    results = model(frame, conf=0.4, iou=0.5)

    annotated_frame = results[0].plot()

    cv2.imshow("YOLO Live Detection", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()