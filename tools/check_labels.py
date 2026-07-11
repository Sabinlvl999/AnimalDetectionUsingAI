from collections import Counter
import glob

c = Counter()

for f in glob.glob(r"C:\Users\Lenovo\ai_project\dataset_v2\**\labels\*.txt", recursive=True):
    with open(f) as file:
        for line in file:
            c[int(line.split()[0])] += 1

print(c)