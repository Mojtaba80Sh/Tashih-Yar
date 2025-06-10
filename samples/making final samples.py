import numpy as np
import cv2 as cv
from random import randint
import os
import shutil

def concat_imgs(img1:np, img2:np, whiteSpace:int|None = None):

    if img1 is None:
        return img2

    if img2 is None:
        return img1

    max_height = max(img1.shape[0], img2.shape[0])
    total_width = img1.shape[1] + img2.shape[1]

    if whiteSpace:
        total_width += whiteSpace

    #making a base img with enough height and width
    canvas = np.zeros((max_height, total_width), dtype=np.uint8)

    canvas[:img1.shape[0], :img1.shape[1]] = img1
    if whiteSpace:
        canvas[:img2.shape[0], img1.shape[1]+whiteSpace:] = img2
    else:
        canvas[:img2.shape[0], img1.shape[1]:] = img2

    return canvas

def makingRandomSample(length_of_sample):
    finalSample = None
    sampleName = ""
    for j in range(length_of_sample):
        randDigit = randint(0,10)
        if randDigit != 10:
            sampleName += str(randDigit)
        else:
            sampleName += '-'  # '/' is not allowed to be in file name
        randIndex = randint(0, numberOfrawSamples-1)
        rawSamplePath = os.path.join(raw_numbers_path,str(randDigit),str(randIndex)+".jpg")
        rawSample = cv.imread(rawSamplePath, cv.IMREAD_GRAYSCALE)
        finalSample = concat_imgs(finalSample, rawSample, whiteSpace=2)
    return finalSample, sampleName

raw_numbers_path = "raw numbers dataset"
dest_path = "./final samples"

folders = os.listdir(raw_numbers_path)
numberOfrawSamples = 10000 #just a big number to be sure is bigger than number of each sample
for folder in folders:
    folder_path = os.path.join(raw_numbers_path, folder)
    num_samples = len(os.listdir(folder_path))
    if numberOfrawSamples > num_samples: #finding minimun number of samples for each character
        numberOfrawSamples = num_samples

    files = os.listdir(folder_path)
    num = 0
    if folder == '10':
        folder = '-'
    for file in files: #adding raw data to finalsamples
        file_path = os.path.join(folder_path, file)
        _string = "_"*num
        shutil.copyfile(file_path, f"./{dest_path}/{folder}{_string}.jpg")
        num += 1



                       #[0, 1,   2,     3,     4,     5      6,     7] length
numberOfWantedSamples = [0, 0, 15000, 20000, 20000, 20000, 20000, 20000] #number of samples for each length
# numberOfWantedSamples = [0, 0, 0, 100, 0, 0, 0, 0] #number of samples for each length
finalSamples = os.listdir(dest_path)

for lengthOfSample in range(len(numberOfWantedSamples)):

    for j in range(numberOfWantedSamples[lengthOfSample]):

        finalSample, sampleName = makingRandomSample(lengthOfSample)

        while (sampleName+'.jpg') in finalSamples:  #if sample is already saved with another random shape change the name.
            sampleName += '_'

        finalSamplePath = os.path.join(dest_path,f"{sampleName}.jpg")
        cv.imwrite(finalSamplePath, finalSample)
        finalSamples.append(sampleName+'.jpg')