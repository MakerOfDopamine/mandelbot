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

def hex(z):
    return [hex(i) for i in z]

def unlimb(z, unsigned = False):
    assert len(z.shape) == 1, "a multidimensional array is being passed to unlimb"
    ctx = gmpy2.get_context()
    ctx.precision = max(53, z.size * 32)
    x = gmpy2.mpfr('0')

    a = gmpy2.mpfr('1')
    d = gmpy2.mpfr('4294967296')
    p = gmpy2.mpfr('2147483648')
    x += a * z[0]
    a /= d
    for i in range(1, z.size):
        x += a * (z[i] + (0 if unsigned else p))
        a /= d
    
    return x

def limbing(n, z = None):
    if abs(n) > 2147483640: raise ValueError("too big")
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
    size = data.shape[-1]#math.ceil(max(96, 48 - math.log2(zoom)) / 32)
    c = data
    final_count = np.zeros(c.shape[1:-1])
    final_count.fill(iters)
    z = np.zeros(c.shape)

    scratch = np.zeros(c.shape, dtype=np.uint64)
    z_med = np.zeros(c.shape, dtype=np.uint64)
    mag = np.zeros(c.shape[1:], dtype=np.int32)
    carry = np.zeros(c.shape, dtype=np.int64)
    z2i = np.zeros(c.shape, dtype=np.uint64)
    z2 = np.zeros(c.shape, dtype=np.int32)
    nesc = np.zeros(c.shape[1:-1], dtype=np.bool)
    nesc.fill(1)
    #z_med[0, 500, 300, 1] = 0x40000000
    for i in range(iters):
        # Convert balanced representation into unsigned representation
        #z_med[:, :, :, 1:] = z[:, :, :, 1:]
        #z_med[:, :, :, 1:] += 0x80000000
        print(z_med[0, 500, 300, :])
        z2i.fill(0)

        for l in range(1, size):
            # Yes the least significant bits are just truncated. deal with it
            scratch.fill(0)
            #print(unlimb(z_med[0, 500, 300, :]))
            #print(z_med[:, 500, 300, l:l+1])
            np.multiply(z_med[:, :, :, :(size - l)], z_med[:, :, :, l:l+1], out=scratch[:, :, :, l:])#, where=nesc[None, :, :, None])
            #print(scratch[:, 500, 300, :])

            z2i[:, :, :, :] += scratch
            carry = z2i // (1 << 32)
            z2i %= (1 << 32)
            z2i[:, :, :, :-1] += carry[:, :, :, 1:]
    
        z2 = z2i.astype(np.int32)
        #z2[:, :, :, 1:] -= 0x7fffffff
        #z2[:, :, :, 1:] -= 1

        print(unlimb(z2[0, 500, 300], True))
            #print(z2[0, 500, 300, :])
            
        # carrying
        #carry = scratch // (1 << 32)
        #z2 += (scratch % (1 << 32))
        #z2[:, :, :, :-1] += carry[:, :, :, 1:]

        mag = z2[0, :, :, :] + z2[1, :, :, :]
        nesc = mag[:, :, 0] < 4

        # oughhhhh
        # multiply imaginary part        
        
        
        # Squaring: 
        z_med[:, :, :, :] = z2[:, :, :, :]

ctx = gmpy2.get_context()
ctx.precision = 150
print(unlimb(np.array([0, 0x40000000, 0])))
print(mandel_highprec_fixp(populate_data(mpfr(0), mpfr(0), mpfr(1)), 1, 2))
'''
a = (populate_data(mpfr(0), mpfr(0), mpfr(1))[:, 500, 400])
print(unlimb(a[0]), unlimb(a[1]))
b = (populate_data(mpfr(0.5), mpfr(0), mpfr(1))[:, 600, 400])
print(unlimb(b[0]), unlimb(b[1]))
c = (populate_data(mpfr(0), mpfr(0), mpfr(0.25))[:, 500, 400])
print(unlimb(c[0]), unlimb(c[1]))
'''
#print(mandel_highprec_fixp(populate_data(0, 0, 1), 1e-30))