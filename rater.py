import pygame
import pathlib
import os
import numpy as np
import time
import random
from PIL import Image

target_dir = pathlib.Path(os.path.abspath(os.path.curdir))/"ratings"
files = os.listdir(target_dir)
images_to_trial = []

for x in files:
    if x.split(".")[-1] != "png": continue
    with Image.open(target_dir/x) as im:
        im.load() 

        images_to_trial.append(np.reshape(im.get_flattened_data(), (800, 1200, 3)).swapaxes(0, 1))

pygame.init()
image = pygame.display.set_mode((1920, 1080))
data = pygame.Surface([600, 400])

images_smalled = []

# Prepare data
for i in images_to_trial:
    images_smalled.append(i[::2, ::2, :])
    #images_smalled.append(i.reshape((600, 2, 400, 2, 3)).mean(axis=(1, 3)))

window_running = True
chosen, chosen2 = 0, 0
while chosen == chosen2:
    chosen = random.randrange(0, len(images_smalled))
    chosen2 = random.randrange(0, len(images_smalled))
itc = 0
while window_running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            window_running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            clickx = event.pos[0]
            clicky = event.pos[1]

            clicked_image = False
            if (400 < clicky < 800):
                if (240 < clickx < 840):
                    # Clicked #1
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},{chosen2},0\n")
                elif (1080 < clickx < 1680):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},{chosen2},1\n")

            if clicked_image:
                chosen = random.randrange(0, len(images_smalled))
                chosen2 = random.randrange(0, len(images_smalled))
                while chosen == chosen2:
                    chosen = random.randrange(0, len(images_smalled))
                    chosen2 = random.randrange(0, len(images_smalled))

    pygame.surfarray.blit_array(data, images_smalled[chosen])
    image.blit(data, (240, 400))
    pygame.surfarray.blit_array(data, images_smalled[chosen2])
    image.blit(data, (1080, 400))
    pygame.display.update()

    time.sleep(0.1)