import numpy as np
import pathlib
import pygame
import time
import math
import gmpy2
import sys
from PIL import Image
from PIL.PngImagePlugin import PngInfo
from mandel_support import *

pygame.init()
image = pygame.display.set_mode((1200, 800))
data = pygame.Surface([1200, 800])
CLEAR = pygame.Surface([1200, 800])
CLEAR.fill((255, 255, 255))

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

def update(a, b, c, d, offset_mask = None, complement = None):
    global mandel, updated, glob_iter, data, TIME_RENDERS, RENDER_ABSOLUTE, LATEST_RENDER, image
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
#settings = (-0.49929687500000003, -0.000546875, 1/16)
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