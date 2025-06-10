import shutil
import os

num = 0
files = os.listdir("final samples")
for file in files:
    if file.split("_")[0] == "10":
        os.remove(os.path.join("final samples", file))
        num += 1

print(num)