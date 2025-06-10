import cv2 as cv
import os
import sys
from binrise_samples import binriseAll
import matplotlib.pyplot as plt

dist_dir = "./raw numbers dataset2"

def find_class(x, columns):
    for i in range(12):
        if columns[i]<x<columns[i+1]:
            return i

for i in range(11):
    os.makedirs(dist_dir+f"/{i}", exist_ok=True)

def split(img_path, numbers):

    mainimg = cv.imread("./raw images/"+img_path[:-7]+".jpg", cv.IMREAD_GRAYSCALE)

    img = cv.imread(os.path.join("./bin Images",img_path), cv.IMREAD_GRAYSCALE)
    _, img = cv.threshold(img, 127, 255, cv.THRESH_BINARY_INV)

    output = cv.connectedComponentsWithStats(img)
    #output[0] = num_labels
    #output[1] = label_matrix
    #output[2] = stats_matrix
    #output[3] = centroid_matrix

    num_labels = output[0]
    stats = output[2]

    columns = [324, 582, 835, 1087, 1348, 1604, 1859, 2114, 2373, 2625, 2877, 3133]

    # each cell : 240*170
    # sample.h < 170
    # sample.w < 240


    for i in range(num_labels):

        x, y, w, h, area = stats[i]

        if not ((10 < h < 170) and (15 < w < 240)): #عرض و طول بیشتر از 30 پیکسل باشند تا نویز های پاک نشده استخراج نشوند
            continue

        output_img = mainimg[y:y+h,x:x+w]

        # plt.imshow(output_img, cmap="grey")
        # plt.show()

        output_img = cv.GaussianBlur(output_img, (5,5), 5)
        _, output_img = cv.threshold(output_img, 0, 255, cv.THRESH_BINARY_INV+cv.THRESH_OTSU)

        # plt.imshow(output_img, cmap="grey")
        # plt.show()

        label = find_class(x, columns) #خیلی ساده بر اساس مختصات عنصر تشحیص داده شده و مختصات ستون ها تشخیص میدهد متلعق به کدام کلاس هست عنصر
        cv.imwrite(dist_dir+f"/{label}/{numbers[label]}.jpg", output_img)
        numbers[label] += 1

binriseAll() #making binary images ...
files = os.listdir("./bin Images")
numbers = [0]*11
for file in files:
    split(file, numbers)

# import matplotlib.pyplot as plt
# import numpy as np
# import cv2 as cv

# def random_rgb_colors(num_colors):
#     return np.random.randint(0, 256, size=(num_colors, 3), dtype=np.uint8)

# img = cv.imread("editedImage2.jpg", cv.IMREAD_GRAYSCALE)
# _, img = cv.threshold(img, 0, 255, cv.THRESH_BINARY_INV+cv.THRESH_OTSU)
# num_labels, labels = cv.connectedComponents(img)

# # Map component labels to random RGB colors
# colors = random_rgb_colors(num_labels)
# label_colors = colors[labels]
# labeled_img = label_colors.astype(np.uint8)

# # set background label to black
# labeled_img[labels == 0] = [0, 0, 0]

# plt.figure(figsize=[10, 8])
# plt.subplot(121)
# plt.imshow(img, cmap='gray')
# plt.title("Original")

# plt.subplot(122)
# plt.imshow(labeled_img)
# plt.title("Labeled Image")

# plt.show()