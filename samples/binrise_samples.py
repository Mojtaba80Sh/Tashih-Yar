import cv2 as cv
import numpy as np
import os


def binrise(img_path):

    img = cv.imread(img_path, cv.IMREAD_GRAYSCALE)

    img = cv.GaussianBlur(img, (101,101), 5)
    _, img = cv.threshold(img, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU)

    # kernel = np.ones((7,7), np.uint8)
    # img = cv.erode(img, kernel, iterations = 1)

    return img

def binriseAll():
    path = "./raw images"
    files = os.listdir(path)
    for file in files:
        if not file.endswith("jpg"):
            continue
        else:
            bin_img = binrise(os.path.join(path,file))
            cv.imwrite("./bin Images/"+file[:-4]+"bin"+".jpg", bin_img)

binriseAll()

# img_path = "./26.jpg"
# outimage = binrise(img_path)
# cv.imwrite("binriseTest.jpg", outimage)