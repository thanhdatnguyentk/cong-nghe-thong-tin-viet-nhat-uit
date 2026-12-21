import glob
import os
import numpy as np
import cv2

IMG_SIZE = 227

def load_dataset(path):
    X_list = []
    y_list = []
    classes = ['NORMAL', 'PNEUMONIA']
    exts = ('*.jpeg', '*.jpg', '*.png')
    for idx, c in enumerate(classes):
        for ext in exts:
            pattern = os.path.join(path, c, ext)
            files = glob.glob(pattern)
            for f in files:
                img = cv2.imread(f)
                if img is None:
                    continue
                img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
                X_list.append(img)
                y_list.append(idx)

    X = np.array(X_list)
    y = np.array(y_list)
    assert(X.size > 0), 'Cannot read file'
    return (X, y)

X_train, y_train = load_dataset(r"chest_xray\train")
X_test, y_test = load_dataset(r"chest_xray\test")
X_dev, y_dev = load_dataset(r"chest_xray\val")    

print("Train set: X={}, y={}".format(X_train.shape, y_train.shape))
print("Test set: X={}, y={}".format(X_test.shape, y_test.shape))
print("Dev set: X={}, y={}".format(X_dev.shape, y_dev.shape))