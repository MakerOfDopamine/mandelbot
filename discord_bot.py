import discord
import dotenv
import pathlib
import os
import random
import time
import asyncio
import numpy as np
from scipy import ndimage
from PIL import Image
from mandel_support import mandelbrot, populate_data, prep_for_image
from bot import generate_images_2, score_interesting_regions

intents = discord.Intents.default()

client = discord.Client(intents=intents)
cmd_tree = discord.app_commands.CommandTree(client)

def update_files():
    global files, available_files
    files = os.listdir(target_dir)
    available_files = []

    for x in files:
        if x.split(".")[-1] == "png":
            available_files.append(x)

def score_image(pixels: np.ndarray, its):
    # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    # !!! Pretrained weights here                     !!! 
    # !!! Replace these numbers if you train your own !!!
    # !!! Equal to the three arrays printed in order  !!!
    # !!! from train.py                               !!!
    # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    mean = [3.04580435e-01, 2.58408696e+02, 4.17769565e+02, 9.65217391e-01, 3.83040342e-01, 8.97819612e-02, 1.81181294e+00, 3.98269243e+00, 8.68224435e-01] 
    std  = [1.91785093e-01, 2.45665853e+02, 2.37020161e+03, 1.83228761e-01, 1.78138356e-01, 3.45663664e-02, 9.03341863e-01, 1.08368651e+00, 1.74237694e-01]
    wgt  = [0.10964112, -0.3002612, 0.07431628, -0.10565592, -0.05728887, 0.28038842, 0.29838771, 0.01599429, 0.17608191]
    black_areas = (pixels == 99999999).astype(np.float64).mean()
    pixels_raw = pixels.copy()
    pixels = np.where(pixels == 99999999, its * 2, pixels)
    pixels = np.log(pixels)

    boxed_mean = (pixels[:-2, :] + pixels[1:-1, :] + pixels[2:, :]) / 3
    boxed_mean = (boxed_mean[:, :-2] + boxed_mean[:, 1:-1] + boxed_mean[:, 2:]) / 3

    pixels_sq = pixels ** 2
    boxed_mean_sq = (pixels_sq[:-2, :] + pixels_sq[1:-1, :] + pixels_sq[2:, :]) / 3
    boxed_mean_sq = (boxed_mean_sq[:, :-2] + boxed_mean_sq[:, 1:-1] + boxed_mean_sq[:, 2:]) / 3

    var = (boxed_mean_sq - boxed_mean ** 2).mean()
    varsd = (boxed_mean_sq - boxed_mean ** 2).std()

    regions_mask = pixels_raw == 99999999
    regions = ndimage.label(regions_mask)
    region_counts = np.bincount(regions[0].flatten())[1:]
    region_counts.sort()
    region_totals = 0 if len(region_counts == 0) else region_counts.sum()
    
    run_total = 0
    p90 = 0
    for p90 in range(len(region_counts)):
        run_total += region_counts[p90]
        if run_total >= region_totals * 0.9:
            break
    
    _stats_interior = (black_areas - mean[0]) / std[0]
    _stats_amt_regions = (len(region_counts) - mean[1]) / std[1]
    _stats_largest_region_size = 0 if len(region_counts) == 0 else region_counts.max()
    _stats_amt_90p = p90 + 1
    _stats_edges = (score_interesting_regions(pixels_raw).mean() - mean[4]) / std[4]
    _stats_var = (var - mean[5]) / std[5]
    _stats_conc_var = (varsd / var - mean[6]) / std[6]
    _stats_org = np.where(pixels == its * 2, its, pixels)
    _stats_palette_range = (_stats_org.max() - _stats_org.min() - mean[7]) / std[7]
    hist = np.histogram(_stats_org[np.logical_not(regions_mask)].flatten(), 20)[0]
    hist2 = hist / hist.sum()
    ent = 0
    for i in hist2:
        if i > 0:
            ent -= i * np.log(i)
    ent = (ent / np.log(20) - mean[8]) / std[8]
    return np.dot(wgt, [_stats_interior, _stats_amt_regions, _stats_largest_region_size, _stats_amt_90p, _stats_edges, _stats_var, _stats_conc_var, _stats_palette_range, ent])

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')
    await cmd_tree.sync()

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    
    #if message.author.name == "thebigpsi":
    #    await message.channel.send('Hello!')

def get_big_image(image):
    t = time.perf_counter()
    with Image.open(image) as img_to_load:
        img_to_load.load()
        imagedata = mandelbrot(populate_data(float(img_to_load.text["real"]), float(img_to_load.text["imag"]), float(img_to_load.text["zoom"])), int(img_to_load.text["iter"]))
        print("Needs to iterate", img_to_load.text["iter"], "times")
        for i in range(int(img_to_load.text["iter"])):
            print(i, end="\r")
            pixels = next(imagedata)
        img = Image.fromarray(prep_for_image(pixels, int(img_to_load.text["iter"])))
        print("Finished rendering")
        print(time.perf_counter() - t)
        img.save(image.parent/f"_rendered_{image.name}")
        return image.parent/f"_rendered_{image.name}", score_image(pixels, int(img_to_load.text["iter"]))
        

@cmd_tree.command(name="get_image", description="get a random image")
async def test_function(interaction: discord.Interaction):
    global is_interacting
    if interaction.user.id in is_interacting:
        if is_interacting[interaction.user.id]:
            await interaction.response.send_message("You are already sending a command!")
            return
    is_interacting[interaction.user.id] = True
    image_path = target_dir/random.choice(available_files)
    try:
        with Image.open(image_path.parent/f"_rendered_{image_path.name}") as img_to_load:
            print("Cached")
            bigger_image_path = image_path.parent/f"_rendered_{image_path.name}"
    except FileNotFoundError:
        print("Not cached, rendering")
        with Image.open(image_path) as img_to_load:
            img_to_load.load()
            iterations_needed = int(img_to_load.text["iter"])
        await interaction.response.send_message(f"Rendering... ({iterations_needed} iterations needed, ~{round(iterations_needed / 90)}s)")
        bigger_image_path, image_score = await asyncio.to_thread(get_big_image, image_path)
    is_interacting[interaction.user.id] = False
    await interaction.followup.send(f"Image score: {round(image_score, 4)}", file=discord.File(bigger_image_path))

@cmd_tree.command(name="new_random", description="generate a new random series of images and save them to my hard drive (don't abuse this please)")
async def test_function_2(interaction: discord.Interaction):
    global is_interacting
    if interaction.user.id in is_interacting:
        if is_interacting[interaction.user.id]:
            await interaction.response.send_message("You are already sending a command!")
            return
    is_interacting[interaction.user.id] = True
    await interaction.response.defer()
    new_images = await asyncio.to_thread(generate_images_2, 1e-7, 1e-3)
    for i, j in new_images:
        i.save(target_dir/f"{abs(hash(j))}.png", pnginfo=j)
    is_interacting[interaction.user.id] = False
    await interaction.followup.send(f"Added {len(new_images)} new images")

# catalogue available images
target_dir = pathlib.Path(os.path.abspath(os.path.curdir))/"ratings"
files = os.listdir(target_dir)
available_files = []

update_files()
is_interacting = {}
client.run(dotenv.dotenv_values(".env")["DISCORD_TOKEN"])