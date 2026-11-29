import numpy as np
import colorsys
import pygame
import time
import math
import gmpy2
from gmpy2 import mpfr
from PIL import Image

# TESTING FILE!
# Things in this file may be broken at any given time!

data_mask = np.zeros((2, 1200, 800))
for i in range(1200):
    data_mask[0, i, :] = (i - 600) / 400
for i in range(800):
    data_mask[1, :, i] = (i - 400) / 400

def limbing(n, z = None):
    if n > 4294967290: raise ValueError("too big")
    p = n.precision
    limbs_needed = z if z else ((p + 1) // 32) + 1

    limbed = np.zeros((limbs_needed), dtype=np.int32)
    limbed[0] = (n - n % 1)
    n %= 1
    n *= (1 << 32)
    for i in range(1, limbs_needed):
        limbed[i] = (n - n % 1) - 0x80000000
        n %= 1
        n *= (1 << 32)

    return limbed

def populate_data(rcenter = -0.5, icenter = 0, scale = 1):
    #size = math.ceil(max(96, 48 - math.log2(scale)) / 32)
    size = limbing(mpfr(rcenter)).size
    #data = np.zeros((2, 1200, 800, limbing(mpfr(rcenter)).size))

    data = np.zeros((2, 1200, 800, size), dtype=np.int32)
    data.fill(-0x80000000)
    aux = np.zeros((2, 1200, 800), dtype=gmpy2.mpfr)
    aux[0].fill(rcenter)
    aux[1].fill(icenter)
    np.add(aux, data_mask * scale, out=aux)

    data[:, :, :, 0] = (aux - aux % 1).astype(np.int32)
    np.mod(aux, 1, out=aux)
    np.multiply(aux, (1 << 32), out=aux)
    for i in range(1, size):
        data[:, :, :, i] += (aux - aux % 1).astype(np.uint32)
        np.mod(aux, 1, out=aux)
        np.multiply(aux, (1 << 32), out=aux)

    return data

def mandel_highprec_fixp(data, zoom, iters = 50):
    # Experiment on custom data types
    size = math.ceil(max(96, 48 - math.log2(zoom)) / 32)
    c = np.array(data, dtype=np.uint32)

ctx = gmpy2.get_context()
ctx.precision = 150
print(populate_data(mpfr(0), mpfr(0), mpfr(1))[:, 500, 400])
print(populate_data(mpfr(0.5), mpfr(0), mpfr(1))[:, 600, 400])
print(populate_data(mpfr(0), mpfr(0), mpfr(0.25))[:, 500, 400])
#print(mandel_highprec_fixp(populate_data(0, 0, 1), 1e-30))