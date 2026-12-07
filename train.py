import pathlib
import os
import numpy as np
import time
import random
import sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from PIL import Image

target_dir = pathlib.Path(os.path.abspath(os.path.curdir))/"ratings"
files = os.listdir(target_dir)
vals = []

ct = 0
for x in files:
    if x.split(".")[-1] != "png": continue
    attributes = {}
    with Image.open(target_dir/x) as im:
        im.load()
        for att in im.text:
            if att[:6] == "_stats":
                attributes[att[7:]] = im.text[att]
        vals.append((ct, attributes))
    ct += 1

rows = []
with open(target_dir/"data.txt") as f:
    for i in f.readlines():
        rows.append(list(map(int, i.strip().split(","))))
rows = np.array(rows)

data_raw = np.zeros((ct, 9))
for i, j in enumerate(vals):
    for ii, jj in enumerate(j[1]):
        data_raw[i, ii] = j[1][jj]

data_raw_mean = data_raw.mean(axis=0)
data_raw_std = data_raw.std(axis=0)

print(data_raw_mean, data_raw_std)

data_raw = np.nan_to_num((data_raw - data_raw_mean) / data_raw_std)

data = data_raw[rows[:, 0]] - data_raw[rows[:, 1]]
labels = rows[:, 2]

# interior, amt_regions, largest_region_size, amt_90p, edges, var, conc_var, palette_range, entropy
# 9 variables
model = LogisticRegression()

feature_cols = ["interior", "amt_regions", "largest_region_size", "amt_90p", "edges", "var", "conc_var", "palette_range", "entropy"]
X_train, X_test, y_train, y_test = train_test_split(data, labels, test_size=0.2)
model.fit(X_train, y_train)
print(model.score(X_test, y_test))
print(model.coef_)