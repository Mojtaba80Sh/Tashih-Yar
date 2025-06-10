import cv2
import os

aruco_dict= cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_ARUCO_ORIGINAL)
params = cv2.aruco.DetectorParameters()
aruco_detector = cv2.aruco.ArucoDetector(aruco_dict,params)

def findArucos(img):
    #detect markers
    corners, ids, _ = aruco_detector.detectMarkers(img)

    # Make a dictionary like {id: [corners]}
    corners_ids_dict = {}
    for i in range(len(corners)):
        key = ids[i][0]
        if key not in corners_ids_dict.keys():
            corners_ids_dict[key] = []
        corners_ids_dict[key].append(corners[i])

    return corners_ids_dict

# img = cv2.imread("./Untitled.png")
# corners, ids, _ = aruco_detector.detectMarkers(img)
# outimage = img.copy()

# #drawing detections on image
# outimage = cv2.aruco.drawDetectedMarkers(outimage, corners=corners, ids = ids)
# cv2.imwrite("TestFindAruco.jpg", outimage)
