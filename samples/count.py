import os
import cv2 as cv

files = os.listdir("./final samples")
max_h = 0
max_w = 0

for file in files:
    img = cv.imread("./final samples/"+file)
    if img.shape[0] > max_h:
        max_h = img.shape[0]

    if img.shape[1] > max_w:
        max_w = img.shape[1]

print("Max height: ", max_h)
print("Max width: ", max_w)