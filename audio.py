"""Sound for the game.

On a PC the normal pygame mixer is used.

In a browser the pygame mixer shares one thread with the game, so whenever a frame takes a bit long the sound
stutters or repeats. So in a browser the sounds are played by the page's own audio system instead
(tools/audio_guard.html), which runs separately from the game. If the page doesn't have it, the normal
pygame mixer is used there too.
"""
import pygame
from os.path import join
from settings import IS_WEB


def _find_page_audio():
	if not IS_WEB:
		return None
	try:
		import platform
		window = platform.window
		if window.pirateAudioInit() == 'ok':
			return window
	except Exception:
		pass
	return None


page = _find_page_audio()


def release_mixer():
	"""call after pygame.init(): when the page plays the sound, the game's own mixer isn't needed and would only use up time"""
	if page is not None:
		try:
			pygame.mixer.quit()
		except Exception:
			pass


class PageSound:
	"""stands in for pygame.mixer.Sound: same play() / set_volume(), but the page plays it"""
	def __init__(self, name):
		self.name = name
		self.volume = 1.0

	def set_volume(self, volume):
		self.volume = volume

	def get_volume(self):
		return self.volume

	def play(self, loops = 0):
		if self.volume > 0:
			try:
				page.pirateSfx(self.name, self.volume)
			except Exception:
				pass


class PageMusic(PageSound):
	def set_volume(self, volume):
		self.volume = volume
		try:
			page.pirateMusicVolume(volume)
		except Exception:
			pass

	def play(self, loops = 0):
		try:
			page.pirateMusicPlay()
		except Exception:
			pass


def load_sound(name):
	if page is not None:
		return PageSound(name)
	return pygame.mixer.Sound(join('audio', f'{name}.ogg'))


def load_music(name):
	if page is not None:
		return PageMusic(name)
	return pygame.mixer.Sound(join('audio', f'{name}.ogg'))


def pause_audio():
	if page is not None:
		try:
			page.pirateAudioPause(True)
		except Exception:
			pass
	else:
		pygame.mixer.pause()


def resume_audio():
	if page is not None:
		try:
			page.pirateAudioPause(False)
		except Exception:
			pass
	else:
		pygame.mixer.unpause()
