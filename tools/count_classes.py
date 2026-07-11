import os
from collections import Counter

DATASET = r"C:\Users\Lenovo\ai_project\dataset_v2"

counter = Counter()

for split in ["train", "valid", "test"]:

    label_folder = os.path.join(DATASET, split, "labels")

    for file in os.listdir(label_folder):

        if not file.endswith(".txt"):
            continue

        with open(os.path.join(label_folder, file)) as f:

            for line in f:

                if line.strip():

                    cls = int(line.split()[0])

                    counter[cls] += 1

print("Class counts:\n")

for cls in sorted(counter):
    print(f"{cls:2d} : {counter[cls]}")