import discord
import dotenv
import pathlib
import os
import random
import time
import asyncio
import numpy as np
from PIL import Image
from mandel_support import mandelbrot, populate_data, prep_for_image
from bot import generate_images_2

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
        return image.parent/f"_rendered_{image.name}"
        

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
        bigger_image_path = await asyncio.to_thread(get_big_image, image_path)
    is_interacting[interaction.user.id] = False
    await interaction.followup.send("meow mrrp", file=discord.File(bigger_image_path))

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