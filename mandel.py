import numpy as np
import pathlib
import pygame
import time
import math
import gmpy2
from PIL import Image
from PIL.PngImagePlugin import PngInfo

pygame.init()
image = pygame.display.set_mode((1200, 800))
data = pygame.Surface([1200, 800])
CLEAR = pygame.Surface([1200, 800])
CLEAR.fill((255, 255, 255))

# shrug, color filtering is slow and table lookup is fast
COLORS = np.array([[255, 0, 0]], dtype=np.uint8)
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
# The lookup has 1531 elements

TIME_RENDERS = True
LOADING_TEXT = "Rendering..."
LOADING_TEXT_PERTURBED = "Rendering using Perturbation..."
# pygame why you no render text
loading_font = pygame.font.Font(None, 24)
loading = loading_font.render(LOADING_TEXT, True, (0, 0, 0))
loading_pt = loading_font.render(LOADING_TEXT_PERTURBED, True, (0, 0, 0))
LOADING_BG = pygame.Rect(0, 0, 100, 20)
LOADING_BG_PT = pygame.Rect(0, 0, 260, 20)

data_mask = np.zeros((2, 1200, 800))
for i in range(1200):
    data_mask[0, i, :] = (i - 600) / 400
for i in range(800):
    data_mask[1, :, i] = (i - 400) / 400

# make export folder
whereami = pathlib.Path(__file__).resolve()
image_outputs = whereami.parent/"renders"
image_outputs.mkdir(exist_ok=True)

def sci(x):
    if x < 1000: return x
    return f"{round(x / (10 ** gmpy2.floor(gmpy2.log10(x))), 6)}e{round(gmpy2.floor(gmpy2.log10(x)))}"

def populate_data(rcenter = -0.5, icenter = 0, scale = 1):
    data = np.zeros((2, 1200, 800))
    data[0].fill(rcenter)
    data[1].fill(icenter)
    np.add(data, data_mask * scale, out=data)
    return data

def mandelbrot(data, iters = 50):
    c = data
    final_count = np.zeros(c.shape[1:])
    final_count.fill(iters)
    z = np.zeros(c.shape)

    for i in range(iters):
        z2 = z * z
        mag2 = z2[0, :, :] + z2[1, :, :]
        nesc = mag2 < 4
        esc = np.logical_not(nesc)

        np.multiply(z[0, :, :], z[1, :, :], out=z[1, :, :], where=nesc)
        np.multiply(2.0, z[1, :, :], out=z[1, :, :], where=nesc)
        np.subtract(z2[0, :, :], z2[1, :, :], out=z[0, :, :], where=nesc)

        np.add(z, c, out=z, where=nesc)
        np.fmin(final_count, i, out=final_count, where=esc)

        yield final_count

def mandel_highprec(rc, ic, zoom, iters = 50):
    # SLOW
    ctx = gmpy2.get_context()
    ctx.precision = max(53, math.ceil(16 - math.log2(zoom)))
    #c = np.array(data)
    ref_cr = rc
    ref_ci = ic

    zr = gmpy2.mpfr('0')
    zi = gmpy2.mpfr('0')
    ref_orbit = [(gmpy2.mpfr('0'), gmpy2.mpfr('0'))]
    INFINITY = gmpy2.mpfr('179769313486231590772930519078902473361797697894230657273430081157732675805500963132708477322407536021120113879871393357658789768814416622492847430639474124377767893424865485276302219601246094119453082952085005768838150682342462881473913110540827237163350510684586298239947245938479716304835356329624224137215')
    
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
        nescaped = mag < 4

        np.fmin(escape_iters, i, out=escape_iters, where=np.logical_not(nescaped))

        m += 1

        # rebasing check for pixels that get too close
        rebase = np.logical_or(m == K, mag < mag_eps)

        epsilons_r = np.where(rebase, posr, epsilons_r)
        epsilons_i = np.where(rebase, posi, epsilons_i)
        m = np.where(rebase, 0, m)

        yield escape_iters

def update(a, b, c, d):
    global mandel, updated, glob_iter, TIME_RENDERS, data
    t = time.perf_counter()
    perturb = False
    if c > 1e-10:
        mandel = mandelbrot(populate_data(float(a), float(b), float(c)), d)
    else:
        print("rendering using perturbation")
        mandel = mandel_highprec(a, b, c, d)
        perturb = True
    pixels = None
    since_last_update = time.time()
    for _ in range(d):
        pixels = next(mandel)
        if (time.time() - since_last_update > 0.05):
            pygame.surfarray.blit_array(data, COLORS[np.floor(pixels / d * 1530).astype(np.uint16)])
            image.blit(data)
            if perturb:
                pygame.draw.rect(image, (255, 255, 255), LOADING_BG_PT)
                image.blit(loading_pt, loading_pt.get_rect(center=(130, 10)))
            else:
                pygame.draw.rect(image, (255, 255, 255), LOADING_BG)
                image.blit(loading, loading.get_rect(center=(50, 10)))
            pygame.display.update()
            since_last_update = time.time()

    img = Image.fromarray(np.swapaxes(COLORS[np.floor(pixels / d * 1530).astype(np.uint16)].astype(np.uint8), 0, 1))
    img_info = PngInfo()
    img_info.add_text("real", str(a))
    img_info.add_text("imag", str(b))
    img_info.add_text("zoom", str(c))
    img_info.add_text("iter", str(d))

    img.save(f"renders/{sci(math.ceil(1/c))}|{d}.png", pnginfo=img_info)
    print("rendering took", round(time.perf_counter() - t, 3), "seconds")
    image.blit(data)
    pygame.display.update()
    updated = True

print("start draw")
# the expected things are reversed, imag moves x axis and real moves y axis
updated = True
window_running = True
is_selecting = False
is_dragging = False
selected_position = []
rect_other_corner = []

'''
#update(-0.5, 0, 1, 10)
hp_results = mandel_highprec(populate_data(-0.6900787253882812, -0.37099518724882813, 2.8848828124999998e-08), 2.8848828124999998e-08, 300)
pygame.surfarray.blit_array(data, COLORS[np.floor(hp_results / 300 * 1530).astype(np.uint16)])
image.blit(data)
pygame.display.update()
time.sleep(1000)
'''

settings = (gmpy2.mpfr('-0.5'), gmpy2.mpfr('0'), 1)
glob_iter = 50
#settings = (-0.7521430412769032, -0.0366108311920537, 4.273488720703124e-07)
#glob_iter = 308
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

            if event.key == pygame.K_MINUS:
                mul = 0.8
                if event.mod & pygame.KMOD_ALT:
                    mul = 0.5
                glob_iter = math.ceil(glob_iter * mul)
                print("removing iterations, now", glob_iter)
                update(*settings, glob_iter)

            if event.key == pygame.K_ESCAPE:
                is_selecting = False
                is_dragging = False
                image.blit(data)
            
            if event.key == pygame.K_r and event.mod & pygame.KMOD_SHIFT:
                print("reset parameters")
                settings = (-0.5, 0, 1)
                glob_iter = 50
                update(*settings, glob_iter)

        if is_selecting and event.type == pygame.MOUSEMOTION:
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

        if is_dragging and event.type == pygame.MOUSEMOTION:
            rect_other_corner = event.pos

        if is_selecting and event.type == pygame.MOUSEBUTTONUP:
            top_left = (min(event.pos[0], selected_position[0]), min(event.pos[1], selected_position[1]))
            bottom_right = (max(event.pos[0], selected_position[0]), max(event.pos[1], selected_position[1]))

            if (abs(top_left[0] - bottom_right[0]) < 5): pass
            elif (not is_selecting): pass
            else:
                center = ((top_left[0] + bottom_right[0]) / 2, (top_left[1] + bottom_right[1]) / 2)
                center_coords = ((center[0] - 600) * settings[2] / 400, (center[1] - 400) * settings[2] / 400)

                settings = (settings[0] + center_coords[0], settings[1] + center_coords[1], settings[2] * (bottom_right[1] - top_left[1]) / 800)
                #print(top_left, bottom_right, center_coords, settings)
                #print("updating")
                is_selecting = False
                update(*settings, glob_iter)
                #print("finished")
                selected_position = (0, 0)

        if is_dragging and event.type == pygame.MOUSEBUTTONUP:
            offset = (rect_other_corner[0] - selected_position[0], rect_other_corner[1] - selected_position[1])
            settings = (settings[0] - (offset[0] / 400) * settings[2], settings[1] - (offset[1] / 400) * settings[2], settings[2])
            is_dragging = False
            update(*settings, glob_iter)
            selected_position = (0, 0)

    if not window_running: break

    if updated:
        print("last updated at", *settings, "with max iter", glob_iter)
        #pygame.surfarray.blit_array(data, np.swapaxes(mandel, 0, 1))
        updated = False
    
    if is_selecting:
        select_box = pygame.Rect(
            min(selected_position[0], rect_other_corner[0]), 
            min(selected_position[1], rect_other_corner[1]), 
            max(selected_position[0], rect_other_corner[0]) - min(selected_position[0], rect_other_corner[0]),
            max(selected_position[1], rect_other_corner[1]) - min(selected_position[1], rect_other_corner[1]),
        )

        image.blit(data)
        pygame.draw.rect(image, (120, 120, 120, 255), select_box, 1)

    if is_dragging:
        image.blit(CLEAR)
        image.blit(data, (rect_other_corner[0] - selected_position[0], rect_other_corner[1] - selected_position[1]))

    pygame.display.update()
    time.sleep(0.05)