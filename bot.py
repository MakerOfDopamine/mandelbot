import numpy as np
import gmpy2
import math
from PIL import Image

ctx = gmpy2.get_context()
centerx = gmpy2.mpfr('0')
centery = gmpy2.mpfr('0')
zoom = 1
maxit = 50

def load_image(path):
    global centerx, centery, zoom, maxit
    try:
        import_img = Image.open(path)
    except:
        raise FileNotFoundError(f"file not found {path}")

    import_img = Image.open(path)
    ctx.precision = max(53, 16 + math.ceil((-math.log10(float(import_img.text['zoom']))) / math.log10(2)))
    centerx, centery, zoom = gmpy2.mpfr(import_img.text['real']), gmpy2.mpfr(import_img.text['imag']), float(import_img.text['zoom'])
    maxit = int(import_img.text['iter'])

def score_interesting_regions(pixels):
    score = np.zeros((1198, 798))

    score[pixels[:-2, :-2] != pixels[1:-1, 1:-1]] += 1
    score[pixels[1:-1, :-2] != pixels[1:-1, 1:-1]] += 1
    score[pixels[2:, :-2] != pixels[1:-1, 1:-1]] += 1

    score[pixels[:-2, 1:-1] != pixels[1:-1, 1:-1]] += 1
    score[pixels[2:, 1:-1] != pixels[1:-1, 1:-1]] += 1

    score[pixels[:-2, 2:] != pixels[1:-1, 1:-1]] += 1
    score[pixels[1:-1, 2:] != pixels[1:-1, 1:-1]] += 1
    score[pixels[2:, 2:] != pixels[1:-1, 1:-1]] += 1

    score /= 8
    return score

z = (score_interesting_regions(np.load("./saves/1796134919934.npy")))
z *= 255
data = np.zeros(z.shape + (3,))
data[..., 0] = z
img = Image.fromarray(data.astype(np.uint8).swapaxes(0, 1))
img.save("sample.png")