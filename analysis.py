import numpy as np
import matplotlib.pyplot as plt

instances = np.zeros((50, 10, 20))
a = 0
b = 0
for z in open("data_list.txt").readlines():
    if z.strip() == "--------":
        a += 1
        b = 0
    else:
        instances[a, b, :] = np.array(list(map(int, z[1:-2].split(", "))))
        b += 1

avg_rollouts = instances.sum(axis=0) / 50
