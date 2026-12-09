import asyncio, os, sys, traceback

# desktop only: run from this folder so the graphics / audio / data folders are found from anywhere
if sys.platform != 'emscripten':
	os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pygame

ON_WEB = sys.platform == 'emscripten' or os.environ.get('FORCE_WEB') == '1'
BG, FG = (51, 50, 61), (245, 241, 222)
WEB_AUDIO_BUFFER = 4096  # try 2048 for less delay on sound effects, or 8192 if it still crackles


def show_text(lines, size = 30, color = FG):
	'''draw a few lines of text on the window (used for the loading message and for errors)'''
	screen = pygame.display.get_surface()
	if screen is None:
		return
	font = pygame.font.Font(None, size)
	screen.fill(BG)
	y = 20
	for line in lines:
		screen.blit(font.render(line, True, color), (20, y))
		y += size + 4
	pygame.display.flip()


def wrap(text, width = 110):
	lines = []
	for raw in text.splitlines():
		while len(raw) > width:
			lines.append(raw[:width])
			raw = '    ' + raw[width:]
		lines.append(raw)
	return lines


def hide_loader():
	'''web only: remove the themed loading screen that the page shows while the game loads'''
	if sys.platform != 'emscripten':
		return
	try:
		import platform
		platform.window.pirateReady()
	except Exception:
		try:
			platform.window.eval('window.pirateReady && window.pirateReady()')
		except Exception:
			pass  # the page also removes it by itself after a few minutes


async def show_error(error_text):
	'''keep the error on screen so it can be read (or screenshotted) instead of a blank page'''
	hide_loader()
	print(error_text)
	show_text(['Something went wrong - please screenshot this and send it:', ''] + wrap(error_text)[-20:], 24, (255, 170, 170))
	while True:
		await asyncio.sleep(1)


async def main():
	if ON_WEB:
		pygame.mixer.pre_init(44100, -16, 2, WEB_AUDIO_BUFFER)  # a bigger buffer means fewer crackles in a browser
		pygame.init()
		pygame.display.set_mode((1280, 720))
		show_text(['Loading Super Pirate World...', '', 'The first load can take a little while.'], 48)
		await asyncio.sleep(0)  # lets the browser paint the loading message before the heavy loading starts

	try:
		from game import Game
		game = Game()
		game.update_frame()  # draw the menu once, then reveal it
		hide_loader()
	except Exception:
		if not pygame.get_init():
			pygame.init()
		if pygame.display.get_surface() is None:
			pygame.display.set_mode((1280, 720))
		await show_error(traceback.format_exc())
		return

	while True:
		try:
			game.update_frame()
		except Exception:
			await show_error(traceback.format_exc())
			return
		await asyncio.sleep(0)  # lets the browser draw the frame; harmless on desktop

asyncio.run(main())
