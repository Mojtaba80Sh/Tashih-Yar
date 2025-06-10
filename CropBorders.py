from Aruco import findArucos
import os
import cv2 as cv
import numpy as np

def cropBordes(img):
    # Returns 4 corners of arucos and their id
    corners_ids_dict = findArucos(img)

    # Create a dict with ids as keys refer to empty list.
    image_ids_dict = {key:[] for key in corners_ids_dict.keys()}

    # Let's fill the image_ids_dict!
    for key, corners in corners_ids_dict.items():

        # We only need one exact corner which is last one.
        # corners shape is ( num of arucos, 1, 4, 2 )
        arucos_corner = []
        for aruco_corners in corners:
            arucos_corner.append(aruco_corners[0][0])

        # arucos_corner shape is ( num of arucos, 2 )
        # Sort arucos_corner by height
        arucos_corner = np.array(arucos_corner)
        arucos_corner = arucos_corner[arucos_corner[:, 1].argsort()]

        # Each border has 2 aurco, so if their number is not even one of them is missed
        if len(arucos_corner)%2 != 0:
            raise ValueError("borders are not reconized well.")

        # Number of borders ( each border has 2 aruco )
        leng = int(len(arucos_corner)/2)

        # Crop borders from image
        out_imgs = []
        for i in range(leng):
            topRight = np.asarray(arucos_corner[i*2], dtype=np.int32)
            downleft = np.asarray(arucos_corner[i*2+1], dtype=np.int32)

            croped_border = img[topRight[1]:downleft[1], topRight[0]:downleft[0]]

            out_imgs.append(croped_border)

        image_ids_dict[key] += out_imgs

    return image_ids_dict

# file_name = '1'
# image_path = f"./examples/{file_name}.jpg"
# img = cv.imread(image_path)
# borders_dict = cropBordes(img)
# for id, borders in borders_dict.items():
#     for i, border in enumerate(borders):
#         # cv.imshow(str(id),border)
#         # cv.waitKey()
#         # cv.destroyAllWindows()
#         os.makedirs(f"examples/{file_name}", exist_ok=True)
#         cv.imwrite(f"examples/{file_name}/{i}.jpg", border)

