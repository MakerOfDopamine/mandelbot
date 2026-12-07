# mandelbot
 A bot that finds interesting Mandelbrot areas!

# Currently Available
~~I currently have a basic renderer doing the basic iteration of z <- z^2 + c on each pixel before drawing them to the screen.~~
I thought that I should probably write this throughout the devlogs so it doesn't get flagged for AI gen again. From the last modification I have restricted the coloring from generating a hue above 0.9 so that the edge colors stay at violet and don't loop back to red.
EDIT: okay well I forgot that I was supposed to write this gradually. So here I go, writing this at the end again:
- The renderer works. It uses the regular z <- z^2 + c iteration up to a zoom about 10 billion times, then uses perturbation methods plus Zhuoran's rebasing method to restrict epsilons to within the floating point limit.
- The program will create a `renders/` folder within wherever it is, in which it will put all its saved photos from your renders.
- You can now LOAD from photos taken by this program to rewind to wherever it was when it took the photo! (Note that this relies on image metadata and thus does not work for arbitrary photos on the internet.)
- There is a bot! The test server is available at `https COLON SLASH SLASH discord DOT gg / h BE a M 3569 m` (Remove all spaces and replace COLON with : and SLASH with /)
- You can optionally host your own version of it, at `discord_bot.py`. To host it, you need to download the repo, install all the dependencies, then create an empty directory called `ratings/`. Then, add your discord token in the top level file `.env` in the form `DISCORD_TOKEN=your_token_here`. 
- There was a brief attempt at quantifying the quality of an image so that it could , but it was abandoned.

# AI use
AI was used to explain concepts, as always, usually when I've bashed my head into my code enough to make any further non-progress feel like Not Growth.

# Dependencies
- numpy
- pygame-ce (NOTE THAT THIS BOT WILL NOT WORK WITH STANDARD PYGAME!)
- gmpy2
- pillow
- scipy
- scikit-learn (If you want to train the bot on your data; Highly incomplete)
- discord.py (If you want to host the bot)
- dotenv (If you want to host the bot)

# How to run
- Download `./mandelbot` from Releases.
- Run it. `chmod 777 ./mandelbot` if permission errors occur.
- The program can behave unpredictably if you do things while it is currently rendering (shown by the render symbol on the top left). Ideally, please refrain from panning or zooming while it is still rendering.

# Using the tool
- Click and drag on the screen to draw a bounding box to zoom in. (This is clipped to aspect ratio)
- RIGHT click and drag on the screen to pan. (It is intended that panning redraws your screen! Some form of caching is planned)
- Press ESC to cancel a drawn box.
- Press -/= to decrease/increase iterations by 0.8x/1.2x.
- Press ALT+above to decrease/increase iterations by 0.5x/2x.
- Press SHIFT+R to reset to origin.
- Press P to switch between log-periodic ABSOLUTE coloring (colors do not shift between iteration changes, and cycle back to the start when exhausted) and RELATIVE coloring (the default; colors by (iterations) / (iteration cap) so that the furthest areas that escaped are always pink)

# Using the bot
- /add_random instructs the server to GENERATE new random images by zooming in at a random point.
- /get_image instructs the server to ENHANCE an already generated "seed image" to produce a high quality render.

# The bot in action
![The bot in action!](image.png)