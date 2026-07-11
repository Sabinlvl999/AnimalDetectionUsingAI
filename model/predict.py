from ultralytics import YOLO

model = YOLO(r"C:\Users\Lenovo\ai_project\runs\detect\train-3\weights\best.pt")

results = model(r"C:\Users\Lenovo\ai_project\dataset\train\images\0abe5e4f09bc1262.jpg")

results[0].show()
print(results[0].boxes)