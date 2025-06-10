import cv2
aruco_dict= cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_ARUCO_ORIGINAL)

params = cv2.aruco.DetectorParameters()

#create aruco
marker_size = 50 #mm
for i in range(6):
    marker_image = cv2.aruco.generateImageMarker(aruco_dict, i, marker_size)
    cv2.imwrite(f"marker_{i}.png", marker_image)