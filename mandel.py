import numpy as np
import pathlib
import pygame
import time
import math
import gmpy2
import sys
from PIL import Image
from PIL.PngImagePlugin import PngInfo

pygame.init()
image = pygame.display.set_mode((1200, 800))
data = pygame.Surface([1200, 800])
CLEAR = pygame.Surface([1200, 800])
CLEAR.fill((255, 255, 255))

# shrug, color filtering is slow and table lookup is fast
# yes this is hardcoded from a propriocentric library
_colors = [[0.96726, 0.21404, 0.10285],[0.96657, 0.21983, 0.0919],[0.96633, 0.22834, 0.081637],[0.96652, 0.23917, 0.071996],[0.9671, 0.25198, 0.063086],[0.96804, 0.26633, 0.054632],[0.96927, 0.28187, 0.046867],[0.97077, 0.29827, 0.039573],[0.97247, 0.31531, 0.032902],[0.97433, 0.33274, 0.027416],[0.9763, 0.35036, 0.022767],[0.97835, 0.36807, 0.018802],[0.98044, 0.38577, 0.015391],[0.98254, 0.40339, 0.012442],[0.98463, 0.42085, 0.009625],[0.98667, 0.43815, 0.007288],[0.98867, 0.45524, 0.005171],[0.99061, 0.47213, 0.003222],[0.99248, 0.4888, 0.001403],[0.99427, 0.50528, 0],[0.99598, 0.52156, 0],[0.99761, 0.53767, 0],[0.99914, 0.55359, 0],[1, 0.56934, 0],[1, 0.58494, 0],[1, 0.60037, 0],[1, 0.61565, 0],[1, 0.63077, 0],[1, 0.64572, 0],[1, 0.66048, 0],[1, 0.67504, 0],[1, 0.68935, 0],[1, 0.70336, 0],[1, 0.71701, 0],[1, 0.73023, 0],[1, 0.74293, 0],[0.99701, 0.75501, 0],[0.99313, 0.76637, 0],[0.98833, 0.77691, 0],[0.98256, 0.78651, 0],[0.97574, 0.79507, 0],[0.96785, 0.80251, 0],[0.95886, 0.80875, 0],[0.94877, 0.81373, 0],[0.93761, 0.81743, 0],[0.92543, 0.81985, 0],[0.91229, 0.821, 0],[0.89826, 0.82095, 0],[0.88344, 0.81974, 0],[0.86793, 0.8175, 0],[0.8518, 0.8143, 0],[0.83517, 0.81025, 0],[0.81812, 0.80549, 0],[0.80073, 0.8001, 0],[0.78306, 0.7942, 0],[0.76518, 0.78786, 0],[0.74713, 0.7812, 0],[0.72895, 0.77426, 0],[0.71067, 0.76712, 0],[0.69231, 0.75982, 0],[0.67387, 0.7524, 0],[0.65537, 0.74489, 0],[0.63682, 0.73731, 0],[0.61821, 0.72968, 0],[0.59952, 0.722, 0],[0.58077, 0.7143, 8.8e-05],[0.56197, 0.7066, 0.001364],[0.54309, 0.69889, 0.002744],[0.52413, 0.69121, 0.004275],[0.50511, 0.68355, 0.006019],[0.48603, 0.67593, 0.008055],[0.46689, 0.66839, 0.010459],[0.4477, 0.66094, 0.013625],[0.42851, 0.65363, 0.017232],[0.40933, 0.6465, 0.021673],[0.39021, 0.63962, 0.027147],[0.37122, 0.63303, 0.033854],[0.35244, 0.62683, 0.042288],[0.33395, 0.62109, 0.05131],[0.31583, 0.61589, 0.06103],[0.29817, 0.61133, 0.071492],[0.28114, 0.60749, 0.082491],[0.26486, 0.60444, 0.094141],[0.24945, 0.60226, 0.10646],[0.23509, 0.60102, 0.11935],[0.22182, 0.60075, 0.13293],[0.20988, 0.60148, 0.14712],[0.19934, 0.60321, 0.16196],[0.19034, 0.60592, 0.17737],[0.18291, 0.60959, 0.19335],[0.17711, 0.61414, 0.20988],[0.17287, 0.61953, 0.22692],[0.17015, 0.62567, 0.24439],[0.16879, 0.63248, 0.2623],[0.16861, 0.63987, 0.28053],[0.16945, 0.64776, 0.2991],[0.17103, 0.65608, 0.31789],[0.17321, 0.66474, 0.3369],[0.17578, 0.67369, 0.35607],[0.17862, 0.68287, 0.37537],[0.18147, 0.69224, 0.39479],[0.18433, 0.70173, 0.4143],[0.18705, 0.71136, 0.43387],[0.18954, 0.72106, 0.45351],[0.19176, 0.73084, 0.4732],[0.19369, 0.74067, 0.49294],[0.19522, 0.75056, 0.51274],[0.19644, 0.76048, 0.53259],[0.1972, 0.77042, 0.55248],[0.19751, 0.78036, 0.5724],[0.19739, 0.7903, 0.59236],[0.19681, 0.80022, 0.61235],[0.19573, 0.81009, 0.63237],[0.19423, 0.81989, 0.65241],[0.1922, 0.82959, 0.67244],[0.18974, 0.83913, 0.69245],[0.18683, 0.84847, 0.71238],[0.1835, 0.85752, 0.73222],[0.1798, 0.86622, 0.75189],[0.17577, 0.87446, 0.77133],[0.17154, 0.88215, 0.79046],[0.1672, 0.88917, 0.8092],[0.16285, 0.89541, 0.82742],[0.15866, 0.90075, 0.84505],[0.15479, 0.90508, 0.86196],[0.15145, 0.9083, 0.87804],[0.1488, 0.91033, 0.89319],[0.147, 0.9111, 0.90734],[0.14614, 0.91058, 0.9204],[0.14627, 0.90875, 0.93232],[0.1474, 0.90562, 0.94309],[0.14944, 0.90123, 0.9527],[0.15222, 0.89566, 0.96117],[0.15567, 0.88898, 0.96855],[0.15952, 0.8813, 0.97492],[0.16369, 0.87272, 0.98035],[0.16789, 0.86336, 0.98494],[0.17206, 0.85333, 0.9888],[0.17603, 0.84276, 0.99201],[0.17975, 0.83174, 0.99468],[0.18308, 0.82034, 0.99691],[0.18603, 0.80867, 0.99878],[0.18848, 0.79679, 1],[0.19041, 0.78475, 1],[0.19184, 0.7726, 1],[0.19274, 0.76037, 1],[0.1931, 0.74809, 1],[0.1929, 0.73578, 1],[0.19214, 0.72346, 1],[0.19086, 0.71113, 1],[0.18909, 0.6988, 1],[0.18679, 0.68652, 1],[0.18401, 0.67427, 1],[0.18079, 0.66207, 1],[0.17723, 0.64994, 1],[0.17333, 0.63789, 1],[0.16932, 0.62596, 1],[0.16523, 0.61417, 1],[0.16146, 0.60259, 1],[0.15814, 0.59124, 1],[0.1557, 0.58022, 1],[0.1545, 0.56956, 1],[0.15501, 0.55939, 1],[0.15757, 0.54976, 1],[0.16255, 0.54079, 1],[0.17005, 0.53257, 1],[0.18013, 0.52519, 1],[0.19269, 0.51875, 1],[0.20747, 0.51331, 1],[0.22414, 0.50895, 1],[0.24245, 0.50571, 1],[0.26202, 0.50364, 1],[0.28258, 0.50272, 1],[0.30381, 0.50294, 1],[0.32553, 0.50429, 1],[0.34755, 0.50666, 1],[0.36963, 0.51003, 1],[0.39169, 0.51429, 1],[0.41358, 0.51935, 1],[0.43525, 0.52511, 1],[0.45659, 0.53148, 1],[0.4776, 0.53838, 1],[0.49823, 0.5457, 1],[0.51845, 0.55337, 1],[0.53827, 0.56134, 1],[0.5577, 0.56954, 1],[0.57675, 0.57793, 1],[0.59542, 0.58647, 1],[0.61374, 0.59512, 1],[0.63175, 0.60388, 1],[0.64945, 0.61271, 1],[0.66687, 0.6216, 1],[0.68404, 0.63055, 1],[0.70098, 0.6395, 1],[0.7177, 0.64845, 1],[0.73421, 0.65739, 1],[0.75055, 0.66627, 1],[0.76671, 0.67509, 1],[0.78273, 0.68379, 1],[0.7986, 0.69233, 1],[0.81433, 0.70062, 1],[0.8299, 0.70861, 1],[0.8453, 0.7162, 1],[0.86052, 0.72328, 1],[0.8755, 0.72977, 1],[0.89021, 0.73553, 0.99966],[0.90458, 0.74046, 0.99387],[0.91855, 0.74442, 0.987],[0.93205, 0.74732, 0.97894],[0.94498, 0.74904, 0.96964],[0.95728, 0.74952, 0.95905],[0.96886, 0.74869, 0.94717],[0.97965, 0.74653, 0.93399],[0.9896, 0.74302, 0.91958],[0.99865, 0.73818, 0.90399],[1, 0.73207, 0.88731],[1, 0.72474, 0.86966],[1, 0.7163, 0.85114],[1, 0.70684, 0.83189],[1, 0.69646, 0.81201],[1, 0.68529, 0.79164],[1, 0.67343, 0.77088],[1, 0.66099, 0.74982],[1, 0.64806, 0.72855],[1, 0.63473, 0.70715],[1, 0.62107, 0.68567],[1, 0.60713, 0.66415],[1, 0.59297, 0.64264],[1, 0.5786, 0.62116],[1, 0.56409, 0.59973],[1, 0.54941, 0.57836],[1, 0.53459, 0.55708],[1, 0.51964, 0.53586],[1, 0.50455, 0.51475],[1, 0.48929, 0.49372],[1, 0.47391, 0.4728],[1, 0.45838, 0.452],[1, 0.4427, 0.4313],[1, 0.42686, 0.41072],[1, 0.41086, 0.39028],[1, 0.39472, 0.37],[1, 0.37845, 0.34992],[1, 0.36209, 0.33004],[1, 0.34568, 0.31042],[1, 0.32933, 0.29109],[0.99872, 0.31308, 0.2721],[0.99487, 0.29714, 0.25356],[0.99105, 0.28163, 0.23549],[0.98733, 0.26683, 0.21793],[0.98375, 0.25301, 0.20097],[0.98037, 0.24049, 0.18472],[0.97725, 0.22969, 0.16917],[0.97445, 0.22104, 0.15432],[0.97202, 0.21483, 0.14028],[0.96999, 0.21152, 0.127],[0.9684, 0.21123, 0.11451]]
'''
for i in range(1, 255):
    COLORS = np.append(COLORS, [[255, i, 0]], axis=0)
for i in range(255):
    COLORS = np.append(COLORS, [[255 - i, 255, 0]], axis=0)
for i in range(255):
    COLORS = np.append(COLORS, [[0, 255, i]], axis=0)
for i in range(255):
    COLORS = np.append(COLORS, [[0, 255 - i, 255]], axis=0)
for i in range(255):
    COLORS = np.append(COLORS, [[i, 0, 255]], axis=0)
for i in range(255):
    COLORS = np.append(COLORS, [[255, 0, 255 - i]], axis=0)
COLORS = np.append(COLORS, [[0, 0, 0]], axis=0)
'''
_colors.append([0, 0, 0])
COLORS = np.array(_colors)
COLORS = np.floor(COLORS * 255).astype(np.uint8)
COLOR_SIZE = len(COLORS) - 1
# The lookup has 257(?) elements

TIME_RENDERS = True
LOADING_TEXT = "Rendering..."
LOADING_TEXT_PERTURBED = "Rendering using Perturbation..."
# pygame why you no render text
loading_font = pygame.font.Font(None, 24)
loading = loading_font.render(LOADING_TEXT, True, (0, 0, 0))
loading_pt = loading_font.render(LOADING_TEXT_PERTURBED, True, (0, 0, 0))
LOADING_BG = pygame.Rect(0, 0, 100, 20)
LOADING_BG_PT = pygame.Rect(0, 0, 260, 20)
LOADING_BARS = []
LOADING_BARS_PT = []
for i in range(100):
    LOADING_BARS.append(pygame.Rect(0, 20, i+1, 5))
for i in range(260):
    LOADING_BARS_PT.append(pygame.Rect(0, 20, i+1, 5))

data_mask = np.zeros((2, 1200, 800))
for i in range(1200):
    data_mask[0, i, :] = (i - 600) / 400
for i in range(800):
    data_mask[1, :, i] = (i - 400) / 400

# make export folder
whereami = pathlib.Path(sys.executable if getattr(sys, "frozen", None) else __file__).resolve()
image_outputs = whereami.parent/"renders"
savef_outputs = whereami.parent/"saves"
image_outputs.mkdir(exist_ok=True)
savef_outputs.mkdir(exist_ok=True)

def sci(x):
    if x < 1000: return x
    return f"{round(x / (10 ** gmpy2.floor(gmpy2.log10(x))), 6)}e{round(gmpy2.floor(gmpy2.log10(x)))}"

def populate_data(rcenter = -0.5, icenter = 0, scale = 1):
    data = np.zeros((2, 1200, 800))
    data[0].fill(rcenter)
    data[1].fill(icenter)
    np.add(data, data_mask * scale, out=data)
    return data

def mandelbrot(data, iters = 50, offset_mask = None):
    c = data
    final_count = np.zeros(c.shape[1:])
    final_count.fill(iters)
    z = np.zeros(c.shape)   
    if offset_mask is None: offset_mask = np.zeros(c.shape[1:], dtype=np.bool)

    for i in range(iters):
        z2 = z * z
        mag2 = z2[0, :, :] + z2[1, :, :]
        nesc = np.logical_or(mag2 < 4, offset_mask)
        esc = np.logical_not(nesc)

        np.multiply(z[0, :, :], z[1, :, :], out=z[1, :, :], where=nesc)
        np.multiply(2.0, z[1, :, :], out=z[1, :, :], where=nesc)
        np.subtract(z2[0, :, :], z2[1, :, :], out=z[0, :, :], where=nesc)

        np.add(z, c, out=z, where=nesc)
        np.fmin(final_count, i, out=final_count, where=esc)

        yield final_count

def mandel_highprec(rc, ic, zoom, iters = 50, offset_mask = None):
    # SLOW
    ctx = gmpy2.get_context()
    ctx.precision = max(53, math.ceil(16 - math.log2(zoom)))
    ref_cr = rc
    ref_ci = ic

    zr = gmpy2.mpfr('0')
    zi = gmpy2.mpfr('0')
    ref_orbit = [(gmpy2.mpfr('0'), gmpy2.mpfr('0'))]
    if offset_mask is None: offset_mask = np.zeros(c.shape[1:], dtype=np.bool)

    K = 0
    for i in range(iters):
        zr2 = zr * zr
        zi2 = zi * zi

        if (zr2 + zi2) > 4:
            # rebasing change
            K = i
            break

        zi = 2 * zr * zi + ref_ci
        zr = zr2 - zi2 + ref_cr

        ref_orbit.append((zr, zi))

    ref_orbit = np.array(ref_orbit, dtype=np.float64)
    epsilons_r = np.zeros((1200, 800))
    epsilons_i = np.zeros((1200, 800))
    deltas_r = np.array(data_mask[0, :, :])
    deltas_i = np.array(data_mask[1, :, :])

    epsilons_r[:] = 0
    epsilons_i[:] = 0

    deltas_r *= zoom
    deltas_i *= zoom

    #print(ref_orbit, deltas_r[500, 300], deltas_i[500, 300])
    posr = np.zeros((1200, 800))
    posi = np.zeros((1200, 800))
    escape_iters = np.zeros((1200, 800))
    escape_iters.fill(iters)
    nescaped = np.zeros((1200, 800), dtype=np.bool)
    nescaped.fill(1)
    posr2 = np.zeros((1200, 800))

    # fake iterations
    m = np.zeros((1200, 800), dtype=np.uint32)
    for i in range(iters):
        er2 = epsilons_r * epsilons_r
        ei2 = epsilons_i * epsilons_i
        eri = epsilons_r * epsilons_i

        ref_rr = ref_orbit[:, 0][m] * epsilons_r
        ref_ri = ref_orbit[:, 0][m] * epsilons_i
        ref_ir = ref_orbit[:, 1][m] * epsilons_r
        ref_ii = ref_orbit[:, 1][m] * epsilons_i

        epsilons_r.fill(0)
        epsilons_i.fill(0)

        np.subtract(ref_rr, ref_ii, out=epsilons_r, where=nescaped)
        np.multiply(epsilons_r, 2.0, out=epsilons_r, where=nescaped)
        np.add(epsilons_r, er2, out=epsilons_r, where=nescaped)
        np.subtract(epsilons_r, ei2, out=epsilons_r, where=nescaped)
        np.add(epsilons_r, deltas_r, out=epsilons_r, where=nescaped)

        np.add(ref_ri, ref_ir, out=epsilons_i, where=nescaped)
        np.add(epsilons_i, eri, out=epsilons_i, where=nescaped)
        np.multiply(epsilons_i, 2.0, out=epsilons_i, where=nescaped)
        np.add(epsilons_i, deltas_i, out=epsilons_i, where=nescaped)

        '''
        epsilons_r, epsilons_i = (
            2.0 * (ref_orbit[i][0] * epsilons_r - ref_orbit[i][1] * epsilons_i) + er2 - ei2 + deltas_r, 
            2.0 * (epsilons_r * ref_orbit[i][1] + epsilons_i * ref_orbit[i][0] + epsilons_r * epsilons_i) + deltas_i
        )
        '''

        np.add(epsilons_r, ref_orbit[:, 0][m+1], out=posr, where=nescaped)
        np.add(epsilons_i, ref_orbit[:, 1][m+1], out=posi, where=nescaped)      

        posr2 = posr * posr
        posi2 = posi * posi

        mag = posr2 + posi2
        mag_eps = er2 + ei2
        nescaped = np.logical_or(mag < 4, offset_mask)

        np.fmin(escape_iters, i, out=escape_iters, where=np.logical_not(nescaped))

        m += 1

        # rebasing check for pixels that get too close
        rebase = np.logical_or(m == K, mag < mag_eps)

        epsilons_r = np.where(rebase, posr, epsilons_r)
        epsilons_i = np.where(rebase, posi, epsilons_i)
        m = np.where(rebase, 0, m)

        yield escape_iters

def update(a, b, c, d, offset_mask = None, complement = None):
    global mandel, updated, glob_iter, data, TIME_RENDERS, RENDER_ABSOLUTE, LATEST_RENDER
    t = time.perf_counter()
    perturb = False
    if c > 1e-10:
        mandel = mandelbrot(populate_data(float(a), float(b), float(c)), d, offset_mask)
    else:
        print("rendering using perturbation")
        mandel = mandel_highprec(a, b, c, d, offset_mask)
        perturb = True
    pixels = None
    since_last_update = time.time()
    for ii in range(d):
        pixels = next(mandel)
        if offset_mask is not None: 
            pixels = np.where(offset_mask, complement, pixels)
        if (time.time() - since_last_update > 0.05):
            if RENDER_ABSOLUTE:
                pygame.surfarray.blit_array(data, COLORS[np.floor((np.where(pixels != d, (np.log10(10 + pixels) / 2 - 0.5) % 1, 1) * COLOR_SIZE)).astype(np.uint16)])
            else:
                pygame.surfarray.blit_array(data, COLORS[np.floor(pixels / d * COLOR_SIZE).astype(np.uint16)])
            image.blit(data)
            if perturb:
                pygame.draw.rect(image, (255, 255, 255), LOADING_BG_PT)
                image.blit(loading_pt, loading_pt.get_rect(center=(130, 10)))
                pygame.draw.rect(image, (96, 96, 96), LOADING_BARS_PT[math.floor(ii / d * 260)])
            else:
                pygame.draw.rect(image, (255, 255, 255), LOADING_BG)
                image.blit(loading, loading.get_rect(center=(50, 10)))
                pygame.draw.rect(image, (96, 96, 96), LOADING_BARS_PT[math.floor(ii / d * 100)])
            pygame.display.update()
            since_last_update = time.time()

    if RENDER_ABSOLUTE:
        img = Image.fromarray(np.swapaxes(COLORS[np.floor((np.where(pixels != d, (np.log10(10 + pixels) / 2 - 0.5) % 1, 1) * COLOR_SIZE)).astype(np.uint16)].astype(np.uint8), 0, 1))
    else:
        img = Image.fromarray(np.swapaxes(COLORS[np.floor(pixels / d * COLOR_SIZE).astype(np.uint16)].astype(np.uint8), 0, 1))
    img_info = PngInfo()
    img_info.add_text("real", str(a))
    img_info.add_text("imag", str(b))
    img_info.add_text("zoom", str(c))
    img_info.add_text("iter", str(d))

    img.save(f"{whereami.parent}/renders/{sci(math.ceil(1/c))}|{d}-iters.png", pnginfo=img_info)
    print("rendering took", round(time.perf_counter() - t, 3), "seconds")
    image.blit(data)
    pygame.display.update()
    updated = True
    LATEST_RENDER = pixels

def load_from_image():
    global settings, glob_iter, ctx
    import tkinter as tk
    from tkinter import filedialog as fd
    base = tk.Tk()
    base.withdraw()
    f = fd.askopenfilename()

    if not f: return

    import_img = Image.open(f)
    ctx.precision = max(53, 16 + math.ceil((-math.log10(float(import_img.text['zoom']))) / math.log10(2)))
    settings = (gmpy2.mpfr(import_img.text['real']), gmpy2.mpfr(import_img.text['imag']), float(import_img.text['zoom']))
    glob_iter = int(import_img.text['iter'])

def point_report(x, y):
    global mousepos, posx, posy, settings, glob_iter, LATEST_RENDER
    print("Point at", mousepos, f": ({posx} + {posy}j)")
    print("Zoomed at", sci(1/settings[2]), "x")
    if LATEST_RENDER[mousepos[0]][mousepos[1]] != glob_iter:
        print("This point took", LATEST_RENDER[mousepos[0]][mousepos[1]], "iterations to escape")
    else:
        print("This point appears to be in the set at this iteration")

def save_position_file():
    global LATEST_RENDER
    np.save(f"{whereami.parent}/saves/{math.ceil(time.time() * 1000)}", LATEST_RENDER)

print("start draw")
# the expected things are reversed, imag moves x axis and real moves y axis
updated = True
window_running = True
is_selecting = False
is_dragging = False
RENDER_ABSOLUTE = False
LATEST_RENDER = None
selected_position = []
rect_other_corner = []
mousepos = (0, 0)
posx = None
posy = None

'''
#update(-0.5, 0, 1, 10)
hp_results = mandel_highprec(populate_data(-0.6900787253882812, -0.37099518724882813, 2.8848828124999998e-08), 2.8848828124999998e-08, 300)
pygame.surfarray.blit_array(data, COLORS[np.floor(hp_results / 300 * COLOR_SIZE).astype(np.uint16)])
image.blit(data)
pygame.display.update()
time.sleep(1000)
'''

ctx = gmpy2.get_context()
settings = (gmpy2.mpfr('-0.5'), gmpy2.mpfr('0'), 1)
glob_iter = 50
#settings = (-0.7521430412769032, -0.0366108311920537, 4.273488720703124e-07)
#glob_iter = 308
def main():
    global updated, window_running, is_selecting, is_dragging, RENDER_ABSOLUTE, LATEST_RENDER, selected_position, rect_other_corner, mousepos, posx, posy, ctx, settings, glob_iter
    update(*settings, glob_iter)
    while window_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                window_running = False

            if event.type == pygame.MOUSEBUTTONDOWN and not updated:
                if event.button == 1 and not (is_selecting or is_dragging):
                    is_selecting = True
                elif event.button == 3 and not (is_selecting or is_dragging):
                    print("drag")
                    is_dragging = True
                selected_position = event.pos
                rect_other_corner = selected_position

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_EQUALS:
                    mul = 1.25
                    if event.mod & pygame.KMOD_ALT:
                        mul = 2.0
                    glob_iter = math.floor(glob_iter * mul)
                    print("adding iterations, now", glob_iter)
                    update(*settings, glob_iter)
                    point_report(posx, posy)

                if event.key == pygame.K_MINUS:
                    mul = 0.8
                    if event.mod & pygame.KMOD_ALT:
                        mul = 0.5
                    glob_iter = math.ceil(glob_iter * mul)
                    print("removing iterations, now", glob_iter)
                    update(*settings, glob_iter)
                    point_report(posx, posy)

                if event.key == pygame.K_ESCAPE:
                    is_selecting = False
                    is_dragging = False
                    image.blit(data)
                
                if event.key == pygame.K_r and event.mod & pygame.KMOD_SHIFT:
                    print("reset parameters")
                    settings = (-0.5, 0, 1)
                    glob_iter = 50
                    update(*settings, glob_iter)
                
                if event.key == pygame.K_p:
                    print("toggle rendering mode")
                    RENDER_ABSOLUTE = not RENDER_ABSOLUTE
                    print("now", "absolute" if RENDER_ABSOLUTE else "relative")
                    #update(*settings, glob_iter)
                    if RENDER_ABSOLUTE:
                        pygame.surfarray.blit_array(data, COLORS[np.floor((np.where(LATEST_RENDER != glob_iter, (np.log10(10 + LATEST_RENDER) / 2 - 0.5) % 1, 1) * COLOR_SIZE)).astype(np.uint16)])
                    else:
                        pygame.surfarray.blit_array(data, COLORS[np.floor(LATEST_RENDER / glob_iter * COLOR_SIZE).astype(np.uint16)])
                    image.blit(data)
                    pygame.display.update()

                if event.key == pygame.K_l:
                    print("load image")
                    load_from_image()
                    update(*settings, glob_iter)
                
                if event.key == pygame.K_o:
                    posx = settings[0] + (mousepos[0] - 600) * settings[2] / 400
                    posy = settings[1] + (mousepos[1] - 400) * settings[2] / 400
                    point_report(posx, posy)

                if event.key == pygame.K_s and event.mod & pygame.KMOD_CTRL:
                    save_position_file()
                    print("saved position file")

            if event.type == pygame.MOUSEMOTION:
                if is_selecting:
                    LR = event.pos[0] < selected_position[0]
                    UD = event.pos[1] < selected_position[1]
                    # fancy math shit when i just brute force it:
                    if LR: # left
                        if UD: # up
                            rect_scaling = min((selected_position[0] - event.pos[0]) / 1.5, (selected_position[1] - event.pos[1]))
                            rect_other_corner = (selected_position[0] - 1.5 * rect_scaling, selected_position[1] - rect_scaling)
                        else: # down
                            rect_scaling = min((selected_position[0] - event.pos[0]) / 1.5, (event.pos[1] - selected_position[1]))
                            rect_other_corner = (selected_position[0] - 1.5 * rect_scaling, selected_position[1] + rect_scaling)
                    else: # right
                        if UD: # up
                            rect_scaling = min((event.pos[0] - selected_position[0]) / 1.5, (selected_position[1] - event.pos[1]))
                            rect_other_corner = (selected_position[0] + 1.5 * rect_scaling, selected_position[1] - rect_scaling)
                        else: # down
                            rect_scaling = min((event.pos[0] - selected_position[0]) / 1.5, (event.pos[1] - selected_position[1]))
                            rect_other_corner = (selected_position[0] + 1.5 * rect_scaling, selected_position[1] + rect_scaling)

                elif is_dragging:
                    rect_other_corner = event.pos
                
                mousepos = event.pos

            if is_selecting and event.type == pygame.MOUSEBUTTONUP:
                posx, posy = (None, None)
                top_left = (min(event.pos[0], selected_position[0]), min(event.pos[1], selected_position[1]))
                bottom_right = (max(event.pos[0], selected_position[0]), max(event.pos[1], selected_position[1]))

                if (abs(top_left[0] - bottom_right[0]) < 5): pass
                elif (not is_selecting): pass
                else:
                    ctx.precision = max(53, 16 + math.ceil((-math.log10(settings[2] * (bottom_right[1] - top_left[1]) / 800)) / math.log10(2)))
                    center = ((top_left[0] + bottom_right[0]) / 2, (top_left[1] + bottom_right[1]) / 2)
                    center_coords = ((center[0] - 600) * settings[2] / 400, (center[1] - 400) * settings[2] / 400)

                    settings = (settings[0] + center_coords[0], settings[1] + center_coords[1], settings[2] * (bottom_right[1] - top_left[1]) / 800)
                    is_selecting = False
                    
                    update(*settings, glob_iter)
                    selected_position = (0, 0)

            if is_dragging and event.type == pygame.MOUSEBUTTONUP:
                posx, posy = (None, None)
                offset = (rect_other_corner[0] - selected_position[0], rect_other_corner[1] - selected_position[1])
                settings = (settings[0] - (offset[0] / 400) * settings[2], settings[1] - (offset[1] / 400) * settings[2], settings[2])
                is_dragging = False

                offset_mask = np.zeros((1200, 800), dtype=np.bool)
                complement = np.zeros((1200, 800))
                if offset[0] > 0:
                    if offset[1] > 0:
                        #print(offset)
                        offset_mask[offset[0]:, offset[1]:] = 1
                        complement[offset[0]:, offset[1]:] = LATEST_RENDER[:-offset[0], :-offset[1]]
                    else:
                        offset_mask[offset[0]:, :offset[1]] = 1
                        complement[offset[0]:, :offset[1]] = LATEST_RENDER[:-offset[0], -offset[1]:]
                else:
                    if offset[1] > 0:
                        offset_mask[:offset[0], offset[1]:] = 1
                        complement[:offset[0], offset[1]:] = LATEST_RENDER[-offset[0]:, :-offset[1]]
                    else:
                        offset_mask[:offset[0], :offset[1]] = 1
                        complement[:offset[0], :offset[1]] = LATEST_RENDER[-offset[0]:, -offset[1]:]
                #offset_mask = np.logical_not(offset_mask)
                
                update(*settings, glob_iter, offset_mask, complement)
                selected_position = (0, 0)

        if not window_running: break

        if updated:
            print("last updated at", *settings, "with max iter", glob_iter)
            updated = False
        
        if is_selecting:
            select_box = pygame.Rect(
                min(selected_position[0], rect_other_corner[0]), 
                min(selected_position[1], rect_other_corner[1]), 
                max(selected_position[0], rect_other_corner[0]) - min(selected_position[0], rect_other_corner[0]),
                max(selected_position[1], rect_other_corner[1]) - min(selected_position[1], rect_other_corner[1]),
            )

            image.blit(data)
            pygame.draw.rect(image, (100, 100, 100, 255), select_box, 1)

        if is_dragging:
            image.blit(CLEAR)
            image.blit(data, (rect_other_corner[0] - selected_position[0], rect_other_corner[1] - selected_position[1]))

        pygame.display.update()
        time.sleep(0.05)

if __name__ == "__main__":
    main()