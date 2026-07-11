from ultralytics import YOLO

def main():
    # Load model
    model = YOLO(r"runs/detect/train-3/weights/best.pt")

    # Validate
    metrics = model.val(data="dataset/data.yaml")

    print(metrics)

if __name__ == "__main__":
    main()