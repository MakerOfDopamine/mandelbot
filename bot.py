import numpy as np
import gmpy2
import math
from PIL import Image
from PIL.PngImagePlugin import PngInfo
import random
import time
from scipy import ndimage
from mandel_support import mandelbrot, populate_data, populate_data_sized, COLORS, est_external_distance, prep_for_image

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
    score = np.zeros((pixels.shape[0] - 2, pixels.shape[1] - 2))
    smoothed_score = np.zeros((pixels.shape[0] - 2, pixels.shape[1] - 2))
    CRISP = 0.05

    score[np.abs(pixels[:-2, :-2] - pixels[1:-1, 1:-1]) / np.fmax(pixels[:-2, :-2], pixels[1:-1, 1:-1]) > CRISP] += 1
    score[np.abs(pixels[1:-1, :-2] - pixels[1:-1, 1:-1]) / np.fmax(pixels[1:-1, :-2], pixels[1:-1, 1:-1]) > CRISP] += 1
    score[np.abs(pixels[2:, :-2] - pixels[1:-1, 1:-1]) / np.fmax(pixels[2:, :-2], pixels[1:-1, 1:-1]) > CRISP] += 1

    score[np.abs(pixels[:-2, 1:-1] - pixels[1:-1, 1:-1]) / np.fmax(pixels[:-2, 1:-1], pixels[1:-1, 1:-1]) > CRISP] += 1
    score[np.abs(pixels[2:, 1:-1] - pixels[1:-1, 1:-1]) / np.fmax(pixels[2:, 1:-1], pixels[1:-1, 1:-1]) > CRISP] += 1

    score[np.abs(pixels[:-2, 2:] - pixels[1:-1, 1:-1]) / np.fmax(pixels[:-2, 2:], pixels[1:-1, 1:-1]) > CRISP] += 1
    score[np.abs(pixels[1:-1, 2:] - pixels[1:-1, 1:-1]) / np.fmax(pixels[1:-1, 2:], pixels[1:-1, 1:-1]) > CRISP] += 1
    score[np.abs(pixels[2:, 2:] - pixels[1:-1, 1:-1]) / np.fmax(pixels[2:, 2:], pixels[1:-1, 1:-1]) > CRISP] += 1

    smoothed_score = np.where(
        (score[:-2, :-2] + score[1:-1, :-2] + score[2:, :-2] + score[:-2, 1:-1] + score[2:, 1:-1] + score[:-2, 2:] + score[1:-1, 2:] + score[2:, 2:]) > 18,
        score[1:-1, 1:-1],
        0
    )
    smoothed_score /= 8
    return smoothed_score

def segregate_regions(pixels):
    # Split into 4x4 for scoring
    assert pixels.shape[0] % 4 == 0, "bunny yourself"
    assert pixels.shape[1] % 4 == 0, "bunny yourself"

    horf = pixels.shape[0] // 4
    verf = pixels.shape[1] // 4

    mp = pixels.max()

    a = [
        pixels[:horf, :verf], pixels[horf:2*horf, :verf], pixels[2*horf:3*horf, :verf], pixels[3*horf:, :verf], 
        pixels[:horf, verf:2*verf], pixels[horf:2*horf, verf:2*verf], pixels[2*horf:3*horf, verf:2*verf], pixels[3*horf:, verf:2*verf], 
        pixels[:horf, 2*verf:3*verf], pixels[horf:2*horf, 2*verf:3*verf], pixels[2*horf:3*horf, 2*verf:3*verf], pixels[3*horf:, 2*verf:3*verf], 
        pixels[:horf, 3*verf:], pixels[horf:2*horf, 3*verf:], pixels[2*horf:3*horf, 3*verf:], pixels[3*horf:, 3*verf:]
    ]

    b = map(score_interesting_regions, a)
    '''
    for j, i in enumerate(b):
        data = np.zeros(i.shape + (3,))
        data[..., 0] = i
        img = Image.fromarray((data * 255).astype(np.uint8).swapaxes(0, 1))
        img.save(f"sample{j}.png")
    '''
    '''
    for i, j in zip(a, b):
        col = (np.log10(10 + i) / 2 - 0.5) % 1
        j *= (np.max(col) - np.min(col))
    '''
    b = map(sum, map(sum, b))
    '''
    b = list(map(lambda x: 1 / (np.exp(25 * (x - 0.5) ** 2)), map(lambda x: x / (398 * 298), b)))
    for c in range(len(b)):
        if not (mp in a[c]):
            b[c] = 0
    '''
    return list(b)

def image_data(pixels, its):
    # Histogram data
    data_histogram = np.zeros((20,))
    for i in range(19):
        data_histogram[i] = np.sum(np.where(pixels < round(its * 0.05 * i), 1, 0))
    data_histogram[19] = np.sum(np.where(pixels >= round(its * 0.95), 1, 0))

    return (data_histogram)

'''
z = score_interesting_regions(np.load("./saves/1796134919934.npy"))
data = np.zeros(z.shape + (3,))
data[..., 0] = z
img = Image.fromarray((data * 255).astype(np.uint8).swapaxes(0, 1))
img.save("sample.png")

for trial_count in range(50):
    centerx = -0.5
    centery = 0
    zoom = 1
    its = 50
    pixels = np.load("./saves/1796134919934.npy")
    print(trial_count)
    for zoomc in range(10): 
        z = score_interesting_regions(pixels)
        data = np.zeros(z.shape + (3,))
        data[..., 0] = z
        img = Image.fromarray((data * 255).astype(np.uint8).swapaxes(0, 1))
        img.save(f"out{zoomc}.png")

        a = segregate_regions(pixels)
        sum_vals = sum(a)
        #print(a)
        picked = np.random.choice(16, p=a/sum_vals)
        #print("Picked", picked)

        px = picked % 4
        py = picked // 4

        centerx += 1.5 * (px - 1.5) / 2 * zoom
        centery += (py - 1.5) / 2 * zoom
        #print(centerx, centery)
        zoom /= 4
        its = math.ceil(its * 1.2)

        mandel = mandelbrot(populate_data(centerx, centery, zoom), its)
        for _ in range(its - 1): next(mandel)
        pixels = next(mandel)
        im = Image.fromarray(np.swapaxes(COLORS[np.floor((np.where(pixels != its, (np.log10(10 + pixels) / 2 - 0.5) % 1, 1) * 256)).astype(np.uint16)].astype(np.uint8), 0, 1))
        im.save(f"orendered{zoomc}.png")
        with open("data_list.txt", "a") as f:
            f.write(str(list(map(int, list(image_data(pixels, its))))))
            f.write("\n")

    with open("data_list.txt", "a") as f(:
        #f.write(str(list(map(int, list(image_data(pixels, its))))))
        f.write("--------\n")
'''

# Plan:
# Generate a bunch of images with their data
# Score these images
# Train network on scores
def generate_image():
    rng = gmpy2.random_state(round(time.time()))
    zr = gmpy2.mpfr_random(rng) * 2.5 - 1.5
    zi = gmpy2.mpfr_random(rng) * 2 - 1
    d = est_external_distance(zr, zi)
    while d == 0 or d > 0.01:
        zr = gmpy2.mpfr_random(rng) * 2.5 - 1.5
        zi = gmpy2.mpfr_random(rng) * 2 - 1
        d = est_external_distance(zr, zi)
    images = []
    for zoom in list(map(lambda x: 1 / (4 ** x), range(10))):
        print("Computing zoom", zoom)
        proc = mandelbrot(populate_data(zr, zi, zoom), 12800)
        its = 0
        max_its = 100 # 100 iterations as a baseline (?)
        ppx = np.zeros((1200, 800))
        while max_its < 12801:
            for _ in range(its, max_its):
                pixels = next(proc)
                its += 1
            if (np.mean((ppx != pixels).astype(np.float32)) < 0.02):
                break
            ppx = pixels.copy()
            max_its *= 2

        images.append(
            Image.fromarray(prep_for_image(pixels, 12800))
        )  
    return images

def _generate_valid_sp(st):
    zr = random.random() * 2.5 - 1.5
    zi = random.random() * 2 - 1
    zoom = st
    dist = est_external_distance(zr, zi)
    while dist > zoom or dist == 0:
        zr = random.random() * 2.5 - 1.5
        zi = random.random() * 2 - 1
        zoom = st
        dist = est_external_distance(zr, zi)
        
    proc = mandelbrot(populate_data_sized(zr, zi, zoom, 300, 200), 99999999)
    its = 0
    max_its = 100
    ppx = np.zeros((300, 200))

    #print(zr, zi, zoom, max_its)
    while max_its < 5001:
        for _ in range(its, max_its):
            pixels = next(proc)
            its += 1
        if (np.mean((ppx != pixels).astype(np.float32)) < 0.0005) and np.mean(pixels) != 99999999:
            max_its -= 50
            break
        ppx = pixels.copy()
        max_its += 50
    
    black_areas = (pixels == 99999999).astype(np.float64).mean()
    pixels = np.where(pixels == 99999999, its * 2, pixels)
    pixels = np.log(pixels)

    boxed_mean = (pixels[:-2, :] + pixels[1:-1, :] + pixels[2:, :]) / 3
    boxed_mean = (boxed_mean[:, :-2] + boxed_mean[:, 1:-1] + boxed_mean[:, 2:]) / 3

    pixels_sq = pixels ** 2
    boxed_mean_sq = (pixels_sq[:-2, :] + pixels_sq[1:-1, :] + pixels_sq[2:, :]) / 3
    boxed_mean_sq = (boxed_mean_sq[:, :-2] + boxed_mean_sq[:, 1:-1] + boxed_mean_sq[:, 2:]) / 3

    var = (boxed_mean_sq - boxed_mean ** 2).mean()
    VAR_TOO_SMALL = var < 0.02
    VAR_TOO_BIG = var > 0.25
    NOT_ENOUGH_BLACK = black_areas < 0.005
    TOO_MUCH_BLACK = black_areas > 0.65
    if VAR_TOO_SMALL or VAR_TOO_BIG or NOT_ENOUGH_BLACK or TOO_MUCH_BLACK:
        return _generate_valid_sp(st)
    
    return zr, zi, zoom

def generate_images_2(cap, start = None):
    zr_default = gmpy2.mpfr(-0.5)
    zi_default = gmpy2.mpfr(0)
    zoom_default = 2
    zr = zr_default
    zi = zi_default
    zoom = zoom_default
    max_its = 100 # 100 iterations as a baseline (?)
    images = []
    tower = [(zr, zi, 1)]
    chances = [30]
    pp = []
    itc = []

    SIZE_HORIZONTAL = 300
    SIZE_VERTICAL = 200
    
    if start is not None:
        zr_default, zi_default, zoom_default = _generate_valid_sp(start)

    #try:
    while zoom > cap:
        if pp:
            a = 0
            probs = pp[-1]
            next_point = np.random.choice(SIZE_HORIZONTAL * SIZE_VERTICAL, p=(probs / sum(probs)))
            next_r = next_point // SIZE_VERTICAL
            next_i = next_point % SIZE_VERTICAL

            zoom = tower[-1][2]
            zr = tower[-1][0] + (next_r - (SIZE_HORIZONTAL / 2)) / (SIZE_VERTICAL / 2) * zoom
            zi = tower[-1][1] + (next_i - (SIZE_VERTICAL / 2)) / (SIZE_VERTICAL / 2) * zoom
            zoom /= 2
            dist = est_external_distance(zr, zi)
            #distor = est_external_distance(tower[-1][0], tower[-1][1])
            too_long = False
            while dist == 0:# or (distor > 0 and dist > distor * 8):
                a += 1
                next_point = np.random.choice(SIZE_HORIZONTAL * SIZE_VERTICAL, p=(probs / sum(probs)))
                next_r = next_point // SIZE_VERTICAL
                next_i = next_point % SIZE_VERTICAL

                zoom = tower[-1][2]
                zr = tower[-1][0] + (next_r - (SIZE_HORIZONTAL / 2)) / (SIZE_VERTICAL / 2) * zoom
                zi = tower[-1][1] + (next_i - (SIZE_VERTICAL / 2)) / (SIZE_VERTICAL / 2) * zoom
                zoom /= 2
                dist = est_external_distance(zr, zi)
                if a > round(SIZE_HORIZONTAL * SIZE_VERTICAL * 0.1):
                    too_long = True
                    break

            if too_long:
                print("could not find point close enough")
                chances[-1] -= 1
                while chances[-1] == 0:
                    tower.pop()
                    pp.pop()
                    chances.pop()
                    images.pop()
                    itc.pop()
                    chances[-1] -= 1
                print(chances)
                continue
        else:
            zr = zr_default
            zi = zi_default
            zoom = zoom_default

        proc = mandelbrot(populate_data_sized(zr, zi, zoom, SIZE_HORIZONTAL, SIZE_VERTICAL), 99999999)
        its = 0
        max_its = 100 if not itc else itc[-1]
        ppx = np.zeros((SIZE_HORIZONTAL, SIZE_VERTICAL))

        print(zr, zi, zoom, max_its)
        while max_its < 25601:
            for _ in range(its, max_its):
                pixels = next(proc)
                its += 1
            if (np.mean((ppx != pixels).astype(np.float32)) < 0.0005):
                max_its -= 50
                break
            ppx = pixels.copy()
            max_its += 50

        if max_its > 25600:
            print("Reached iteration count! exiting")

        # replace placeholder with weighted values
        img_info = PngInfo()
        img_info.add_text("real", str(zr))
        img_info.add_text("imag", str(zi))
        img_info.add_text("zoom", str(zoom))
        img_info.add_text("iter", str(its))
        
        im = Image.fromarray(prep_for_image(pixels, 99999999))
        
        black_areas = (pixels == 99999999).astype(np.float64).mean()
        pixels_raw = pixels.copy()
        pixels = np.where(pixels == 99999999, its * 2, pixels)
        probs = np.where((pixels == its * 2).reshape(-1), 1, pixels.reshape(-1) ** 2)
        pixels = np.log(pixels)

        # compute image homogeneity (if the image has basically no detail we zoom out and try again)
        boxed_mean = (pixels[:-2, :] + pixels[1:-1, :] + pixels[2:, :]) / 3
        boxed_mean = (boxed_mean[:, :-2] + boxed_mean[:, 1:-1] + boxed_mean[:, 2:]) / 3

        pixels_sq = pixels ** 2
        boxed_mean_sq = (pixels_sq[:-2, :] + pixels_sq[1:-1, :] + pixels_sq[2:, :]) / 3
        boxed_mean_sq = (boxed_mean_sq[:, :-2] + boxed_mean_sq[:, 1:-1] + boxed_mean_sq[:, 2:]) / 3

        var = (boxed_mean_sq - boxed_mean ** 2).mean()
        varsd = (boxed_mean_sq - boxed_mean ** 2).std()

        img_info.add_text("_stats_interior", str(black_areas))
        regions_mask = pixels_raw == 99999999
        regions = ndimage.label(regions_mask)
        region_counts = np.bincount(regions[0].flatten())[1:]
        region_counts.sort()
        region_totals = 0 if len(region_counts == 0) else region_counts.sum()
        
        run_total = 0
        for p90 in range(len(region_counts)):
            run_total += region_counts[p90]
            if run_total >= region_totals * 0.9:
                break
        
        # my fucking head hurts
        img_info.add_text("_stats_amt_regions", str(len(region_counts)))
        img_info.add_text("_stats_largest_region_size", str(0 if len(region_counts) == 0 else region_counts.max()))
        img_info.add_text("_stats_amt_90p", str(p90 + 1))
        img_info.add_text("_stats_edges", str(score_interesting_regions(pixels_raw).mean()))
        
        img_info.add_text("_stats_var", str(var))
        img_info.add_text("_stats_conc_var", str(varsd / var))
        
        _stats_org = np.where(pixels == its * 2, its, pixels)
        img_info.add_text("_stats_palette_range", str(_stats_org.max() - _stats_org.min()))
        
        # compute image entropy
        hist = np.histogram(_stats_org[np.logical_not(regions_mask)].flatten(), 20)[0]
        hist2 = hist / hist.sum()
        ent = 0
        for i in hist2:
            if i > 0:
                ent -= i * np.log(i)
        ent = ent / np.log(20)
        
        img_info.add_text("_stats_entropy", str(ent))
        
        # choose next point
        VAR_TOO_SMALL = var < 0.02
        #VAR_TOO_BIG = var > 0.25
        NOT_ENOUGH_BLACK = black_areas < 0.005
        TOO_MUCH_BLACK = black_areas > 0.75
        if VAR_TOO_SMALL or NOT_ENOUGH_BLACK or TOO_MUCH_BLACK:# VAR_TOO_SMALL or VAR_TOO_BIG or NOT_ENOUGH_BLACK or TOO_MUCH_BLACK:
            if VAR_TOO_SMALL: print("var too small ", end="")
            #if VAR_TOO_BIG: print("var too big ", end="")
            if NOT_ENOUGH_BLACK: print("not enough black ", end="")
            if TOO_MUCH_BLACK: print("too much black ", end="")
            # Not a good view; reject
            chances[-1] -= 1
            while chances[-1] == 0:
                tower.pop()
                pp.pop()
                chances.pop()
                images.pop()
                itc.pop()
                if len(chances) == 0:
                    return []
                chances[-1] -= 1
            print(chances)
        else:
            tower.append((zr, zi, zoom))
            pp.append(probs)
            chances.append(3)
            itc.append(max_its)

            images.append((im, img_info))
    #except KeyboardInterrupt: return images
    return images

def main():
    rng = gmpy2.random_state(round(time.time()))
    trial_count = 0
    while trial_count < 10:
        zr = gmpy2.mpfr_random(rng) * 2.5 - 1.5
        zi = gmpy2.mpfr_random(rng) * 2 - 1

        d = est_external_distance(zr, zi)
        if 0 < d and d < 0.0000001:
            print(zr, zi)
            trial_count += 1
            zoom = 1 / 10000000

            total_iters = 1000
            
            mandel = mandelbrot(populate_data(zr, zi, zoom), total_iters)
            pprev = np.zeros((1200, 800))
            p = next(mandel)
            nochange = -total_iters
            for itc in range(total_iters - 1): 
                pprev, p = p.copy(), next(mandel)
                if np.logical_not(np.any(pprev != p)):
                    nochange += 1
                    if nochange > (itc * 0.33):
                        break
                else:
                    nochange = 0
            im = Image.fromarray(prep_for_image(p, total_iters))
            im.save(f"random{trial_count}.png")

c = 0
while c < 200:
    for i, j in generate_images_2(1e-6, 1e-4):
        i.save(f"test{c}.png", pnginfo=j)
        c += 1
if __name__ == "__main__":
    1#main()
