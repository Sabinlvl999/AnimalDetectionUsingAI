from ultralytics import YOLO

if __name__ == "__main__":

    model = YOLO("runs/detect/runs/detect/wildlife_v2/weights/best.pt")

    model.train(
        data="dataset_v2/data.yaml",
        epochs=20,
        imgsz=640,
        batch=16,
        device=0,
        workers=0,          # Use 0 first on Windows
        project="runs/detect",
        name="wildlife_v2_continue"
    )