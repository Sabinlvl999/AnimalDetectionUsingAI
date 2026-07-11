import os
import shutil
import random

WILDLIFE10 = r"C:\Users\Lenovo\OneDrive\Desktop\wildlife object detection dataset\animals"
NEW_DATASET = r"C:\Users\Lenovo\ai_project\dataset_v2"

CLASS_MAP_10 = {
    "Bear": 5,
    "Deer": 23,
    "Duck": 13,
    "Fox": 19,
    "Parrot": 55,
    "Rabbit": 30,
    "Raccoon": 45,
    "Red panda": 49,
    "Squirrel": 14,
    "Tiger": 4
}

TRAIN = 0.8
VALID = 0.1
TEST = 0.1

print("Merging Wildlife 10 Dataset...\n")

total_images = 0

for animal, class_id in CLASS_MAP_10.items():

    animal_folder = os.path.join(WILDLIFE10, animal)
    label_folder = os.path.join(animal_folder, "labels")

    if not os.path.exists(animal_folder):
        print(f"Folder not found: {animal_folder}")
        continue

    images = [
        f for f in os.listdir(animal_folder)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    random.shuffle(images)

    total = len(images)

    train_end = int(total * TRAIN)
    valid_end = int(total * (TRAIN + VALID))

    print(f"{animal}: {total} images")

    for i, image in enumerate(images):

        txt = os.path.splitext(image)[0] + ".txt"

        if i < train_end:
            split = "train"
        elif i < valid_end:
            split = "valid"
        else:
            split = "test"

        # Rename to avoid duplicate filenames
        new_image = "wild10_" + animal.replace(" ", "_") + "_" + image
        new_label = "wild10_" + animal.replace(" ", "_") + "_" + txt

        # Label path
        label_src = os.path.join(label_folder, txt)

        if not os.path.exists(label_src):
            print(f"Missing label: {txt}")
            continue

        # Copy image only after confirming the label exists
        shutil.copy2(
            os.path.join(animal_folder, image),
            os.path.join(
                NEW_DATASET,
                split,
                "images",
                new_image
            )
        )

        with open(label_src, "r") as f:
            lines = f.readlines()

        new_lines = []

        for line in lines:

            parts = line.strip().split()

            if len(parts) != 5:
                continue

            # Replace class id
            parts[0] = str(class_id)

            new_lines.append(" ".join(parts))

        with open(
            os.path.join(
                NEW_DATASET,
                split,
                "labels",
                new_label
            ),
            "w"
        ) as f:
            f.write("\n".join(new_lines))

        total_images += 1

print("\n===================================")
print("Merge Completed Successfully!")
print(f"Total Images Added: {total_images}")
print("===================================")