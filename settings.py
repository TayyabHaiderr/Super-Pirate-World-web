import pygame, sys, os
from os.path import join

# True when running in the browser (pygbag). FORCE_WEB=1 lets you preview that mode on your PC.
IS_WEB = sys.platform == 'emscripten' or os.environ.get('FORCE_WEB') == '1'
from pygame.math import Vector2 as vector

WINDOW_WIDTH, WINDOW_HEIGHT = 1280, 720
TILE_SIZE = 64
ANIMATION_SPEED = 6

# layers 
Z_LAYERS = {
	'bg': 0,
	'clouds': 1,
	'bg tiles': 2,
	'path': 3,
	'bg details': 4,
	'main': 5,
	'water': 6,
	'fg': 7
}


# font + colours (taken from the game's own art / UI)
FONT_PATH = join('graphics', 'ui', 'runescape_uf.ttf')
COLORS = {
	'dark': '#33323d',
	'cream': '#f5f1de',
	'sand': '#ddc6a1',
	'sea': '#92a9ce',
	'grey': '#8a8a96',
}

# keys: arrow keys and WASD both work
def key_left(keys):  return keys[pygame.K_LEFT] or keys[pygame.K_a]
def key_right(keys): return keys[pygame.K_RIGHT] or keys[pygame.K_d]
def key_up(keys):    return keys[pygame.K_UP] or keys[pygame.K_w]
def key_down(keys):  return keys[pygame.K_DOWN] or keys[pygame.K_s]

# The game's levels are numbered 0-5 internally ("stages"). These settings control how they appear and open.
#
# Level number shown on the map for each stage. Stage 4 (4.tmx) is shown as Level 4 and
# stage 3 (3.tmx) as Level 5, so the playable levels run 1, 2, 3, 4 with no gap.
DISPLAY_NUMBER = {0: 1, 1: 2, 2: 3, 4: 4, 3: 5, 5: 6}

# Stages that can't be played yet (shown as COMING SOON). Stage 3 (now Level 5) and stage 5 (Level 6)
# both repeat the map of the first level / each other.
LOCKED_LEVELS = {3, 5}

# After beating a stage, the map opens up to this point (see the paths in overworld.tmx):
# Level 1 -> 2 -> 3 -> 4 (stage 4, reached through the stage 3 spot on the map) -> Level 6's spot.
UNLOCK_AFTER = {0: 1, 1: 2, 2: 4, 3: 5, 4: 5, 5: 5}

# sound volumes (used by the Sound On / Off menu item to switch back)
MUSIC_VOLUME = 0.5
SOUND_VOLUMES = {'coin': 0.4, 'attack': 1.0, 'jump': 1.0, 'damage': 0.5, 'pearl': 1.0}
