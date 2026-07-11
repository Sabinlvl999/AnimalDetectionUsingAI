import os

DATASET = r"C:\Users\Lenovo\ai_project\dataset_v2"

for split in ["train", "valid", "test"]:

    image_folder = os.path.join(DATASET, split, "images")
    label_folder = os.path.join(DATASET, split, "labels")

    images = {
        os.path.splitext(f)[0]
        for f in os.listdir(image_folder)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    }

    labels = {
        os.path.splitext(f)[0]
        for f in os.listdir(label_folder)
        if f.endswith(".txt")
    }

    print(f"\n----- {split.upper()} -----")
    print("Images :", len(images))
    print("Labels :", len(labels))

    missing_labels = images - labels
    missing_images = labels - images

    print("Missing labels :", len(missing_labels))
    print("Missing images :", len(missing_images))