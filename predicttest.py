import tensorflow as tf
from tensorflow import keras
import cv2 as cv
import numpy as np
from CropBorders import cropBordes
import matplotlib.pyplot as plt
from enum import IntEnum

SUM_ID = 5
CORRECTION_ID = 5

img_height = 256
img_width = 512

class Setting(IntEnum):
    answer = 0
    accuracy = 1
    score = 2


characters = [str(a) for a in range(10)] + ["-"]

char_to_num = keras.layers.StringLookup(
    vocabulary=list(characters), mask_token=None
)

# Mapping integers back to original characters
num_to_char = keras.layers.StringLookup(
    vocabulary=char_to_num.get_vocabulary(), mask_token=None, invert=True
)

model = model = keras.models.load_model('Trained models\\116000 samples - Reverse Binrise, Random padding, Random zoon and rotate, resize to smaller image 2\Pred_moodel_2025-06-07_20-48.keras')

def resize_img(img):

    # ------------------------ Padding system ------------------------
    # img = tf.image.resize(img, (100, 250))
    # # Extract image height and width
    # image_shape = tf.shape(img)
    # height = image_shape[0]
    # width = image_shape[1]

    # # Calculate The Offset
    # max_offset_height = img_height - height
    # max_offset_width = img_width - width

    # # Make a Background image
    # background = tf.ones([img_height, img_width, 1], dtype=tf.float32)

    # # aks dar markaze background gharar dade shavad
    # offset_height = max_offset_height // 2
    # offset_width = max_offset_width // 2

    # img = tf.image.pad_to_bounding_box(
    #     img,
    #     offset_height,
    #     offset_width,
    #     img_height,
    #     img_width
    # )
    # img = tf.where(img == 0, background, img)

    # ------------------------ Resize system ------------------------
    img = tf.image.resize(img, (128, 256))

    # img = tf.where(img > 0.65, 1, 0)
    return img

def decode_batch_predictions(pred):
    input_len = np.ones(pred.shape[0]) * pred.shape[1]
    # Use greedy search. For complex tasks, you can use beam search
    max_length = 7
    results = keras.backend.ctc_decode(pred, input_length=input_len, greedy=True)[0][0][:, :max_length]
    # Iterate over the results and get back the text
    output_text = []
    for res in results:
        res = tf.strings.reduce_join(num_to_char(res)).numpy().decode("utf-8")
        output_text.append(res)
    return output_text

def str_to_float(string: str):

    string = string.replace('[UNK]', '')

    if string[0] == '-':
        string = string[1:]

    if string[-1] == '-':
        string = string[:-1]

    string = string.replace('-', '.')

    # Return None if no number is recognized
    if string == '':
        return 0

    return float(string)


def Predict(img):
    '''img is a gray scale image.
    this func read the number in image and return a float'''
    img = tf.convert_to_tensor(img)
    img = tf.image.convert_image_dtype(img, tf.float32)
    img = img[..., tf.newaxis]

    image_shape = tf.shape(img)
    height = image_shape[0]
    width = image_shape[1]

    # 5. Calculate max and min offsets
    center_offset_height = (img_height - height)//2
    center_offset_width = (img_width - width)//2

    # Apply center offset
    offset_height = center_offset_height
    offset_width = center_offset_width

    img = tf.image.pad_to_bounding_box(
        img,
        offset_height,
        offset_width,
        img_height,
        img_width
    )
    img = resize_img(img)

    # plt.imshow(img.numpy(), plt.gray())
    # plt.show()

    # Transpose the image because we want the time dimension to correspond to the width of the image.
    img = tf.transpose(img, perm=[1, 0, 2])
    img = img[tf.newaxis, ...]

    string = decode_batch_predictions(model.predict(img))[0]

    return str_to_float(string)


def sum_points(path: str):
    img = cv.imread(path, cv.IMREAD_GRAYSCALE)
    image_ids_dict = cropBordes(img)

    # In sum point mode, id = 1 aruco is used
    if set(image_ids_dict.keys()) == {SUM_ID}:
        results = []
        imgs = image_ids_dict[SUM_ID]
        for image in imgs:
            # Remove salt and peper from image as possible
            image = cv.medianBlur(image, 3)
            _, image = cv.threshold(image, 0, 255, cv.THRESH_BINARY_INV+cv.THRESH_OTSU)

            kernel = np.ones((3,3))
            image = cv.dilate(image, kernel)

            # plt.imshow(image)
            # plt.show()

            result = Predict(image)
            results.append(result)
        return results

    else:
        raise ValueError("Wrong id is used.")



def correction(path: str, settings: list):
    img = cv.imread(path, cv.IMREAD_GRAYSCALE)
    image_ids_dict = cropBordes(img)

    # In Correction mode, id = 5 aruco is used
    if set(image_ids_dict.keys()) == {CORRECTION_ID}:
        results = []
        imgs = image_ids_dict[CORRECTION_ID]

        # If recognized borders are not as many as input questions
        # if len(imgs) != len(settings):
        #     return ValueError(f"Number of questions is not equal to recognized borders. {len(settings)} != {len(imgs)}")

        score:float = 0
        for i in range (len(settings)):
            image = imgs[i]
            setting = settings[i]    # ( answer, accuracy, score )

            # Remove noise from image as possible
            image = cv.medianBlur(image, 3)
            # _, image = cv.threshold(image, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)
            # plt.imshow(image, plt.gray())
            # plt.show()

            result = Predict(image)

            results.append({"answer": result, "score": setting[Setting.score]})

            # Check if answer is not correct
            if abs(result - setting[Setting.answer]) > setting[Setting.accuracy]:
                results[-1]["score"] = 0

            score += results[-1]["score"]

        return results, score

    else:
        raise ValueError("Wrong id is used.")

img_path = "examples\\5.jpg"
print(sum_points(img_path))


