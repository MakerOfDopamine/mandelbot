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

        images_to_trial.append(np.reshape(im.get_flattened_data(), (200, 300, 3)).swapaxes(0, 1))

pygame.init()
image = pygame.display.set_mode((1920, 1080))
data = pygame.Surface([300, 200])

window_running = True
chosen = random.randrange(0, len(images_to_trial))
chosen2 = random.randrange(0, len(images_to_trial))
while chosen == chosen2:
    chosen = random.randrange(0, len(images_to_trial))
    chosen2 = random.randrange(0, len(images_to_trial))
itc = 0
background_rect = pygame.Rect(0, 0, 1920, 1080)
'''
opt_0_rect = pygame.Rect(245, 600, 90, 80)
opt_1_rect = pygame.Rect(580, 600, 90, 80)
opt_2_rect = pygame.Rect(915, 600, 90, 80)
opt_3_rect = pygame.Rect(1250, 600, 90, 80)
opt_4_rect = pygame.Rect(1585, 600, 90, 80)
'''

rated = 0
while window_running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            window_running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            clickx = event.pos[0]
            clicky = event.pos[1]

            clicked_image = False
            if (400 < clicky < 600):
                if (440 < clickx < 740):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},{chosen2},0\n")
                elif (1180 < clickx < 1480):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},{chosen2},1\n")
                '''
                if (245 < clickx < 335):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},0\n")
                elif (580 < clickx < 670):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},1\n")
                elif (915 < clickx < 1005):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},2\n")
                elif (1250 < clickx < 1340):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},3\n")
                elif (1585 < clickx < 1675):
                    clicked_image = True
                    with open(target_dir/"data.txt", "a") as f:
                        f.write(f"{chosen},4\n")
                '''

            if clicked_image:
                rated += 1
                print("rated", rated)
                chosen = random.randrange(0, len(images_to_trial))
                chosen2 = random.randrange(0, len(images_to_trial))
                while chosen == chosen2:
                    chosen = random.randrange(0, len(images_to_trial))
                    chosen2 = random.randrange(0, len(images_to_trial))

    pygame.draw.rect(image, (255, 255, 255), background_rect)
    pygame.surfarray.blit_array(data, images_to_trial[chosen])
    image.blit(data, (440, 400))
    pygame.surfarray.blit_array(data, images_to_trial[chosen2])
    image.blit(data, (1180, 400))
    pygame.display.update()

    time.sleep(0.1)