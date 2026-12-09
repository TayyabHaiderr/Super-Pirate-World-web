from settings import * 
from level import Level
from pytmx.util_pygame import load_pygame
from os.path import join
from support import * 
from data import Data
from debug import debug
from ui import UI
from overworld import Overworld
from menus import MainMenu, PauseMenu, ControlsScreen, GuideScreen
from audio import load_sound, load_music, pause_audio, resume_audio, release_mixer

class Game:
	def __init__(self):
		pygame.init()
		release_mixer()  # in a browser the page plays the sound, see audio.py
		self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), 0 if IS_WEB else pygame.SCALED | pygame.RESIZABLE)
		pygame.display.set_caption('Super Pirate World')
		self.clock = pygame.time.Clock()
		self.import_assets()

		self.ui = UI(self.font, self.ui_frames)
		self.data = Data(self.ui)
		self.tmx_maps = {
			0: load_pygame(join('data', 'levels', 'omni.tmx')),
			1: load_pygame(join('data', 'levels', '1.tmx')),
			2: load_pygame(join('data', 'levels', '2.tmx')),
			3: load_pygame(join('data', 'levels', '3.tmx')),
			4: load_pygame(join('data', 'levels', '4.tmx')),
			5: load_pygame(join('data', 'levels', '5.tmx')),
			}
		self.tmx_overworld = load_pygame(join('data', 'overworld', 'overworld.tmx'))
		self.current_stage = Overworld(self.tmx_overworld, self.data, self.overworld_frames, self.switch_stage)
		self.bg_music.play(-1)

		# menus / game state: 'menu', 'playing', 'paused', 'controls', 'guide'
		self.state = 'menu'
		self.controls_return = 'menu'
		self.fullscreen = False
		self.muted = False
		self.pause_snapshot = None
		self.main_menu = MainMenu(self.level_frames['cloud_large'])
		self.pause_menu = PauseMenu()
		self.controls_screen = ControlsScreen()
		self.guide_screen = GuideScreen(self.level_frames, self.ui_frames)
		self.guide_return = 'menu'
		fullscreen_label = lambda: 'Fullscreen' if IS_WEB else f"Fullscreen: {'On' if self.fullscreen else 'Off'}"
		sound_label = lambda: f"Sound: {'Off' if self.muted else 'On'}"
		labels = {'fullscreen': fullscreen_label, 'sound': sound_label}
		for menu in (self.main_menu.menu, self.pause_menu.menu):
			menu.options = [(a, labels.get(a, l)) for a, l in menu.options]
			if IS_WEB:  # nothing to quit in a browser tab
				menu.options = [o for o in menu.options if o[0] != 'quit']

	def switch_stage(self, target, unlock = 0):
		if target == 'level' and self.data.current_level in LOCKED_LEVELS:
			return  # coming soon: can't be played yet
		if target == 'level':
			self.current_stage = Level(self.tmx_maps[self.data.current_level], self.level_frames, self.audio_files, self.data, self.switch_stage)
			self.apply_mute()  # the level sets some volumes itself, so apply Sound Off again
		else: # overworld 
			if unlock > 0:
				# beating a level opens the next one in order (replays never lock anything again)
				self.data.unlocked_level = max(self.data.unlocked_level, UNLOCK_AFTER[self.data.current_level])
			else:
				self.data.health -= 1
			self.current_stage = Overworld(self.tmx_overworld, self.data, self.overworld_frames, self.switch_stage)

	def import_assets(self):
		self.level_frames = {
			'flag': import_folder('graphics', 'level', 'flag'),
			'saw': import_folder('graphics', 'enemies', 'saw', 'animation'),
			'floor_spike': import_folder('graphics','enemies', 'floor_spikes'),
			'palms': import_sub_folders('graphics', 'level', 'palms'),
			'candle': import_folder('graphics','level', 'candle'),
			'window': import_folder('graphics','level', 'window'),
			'big_chain': import_folder('graphics','level', 'big_chains'),
			'small_chain': import_folder('graphics','level', 'small_chains'),
			'candle_light': import_folder('graphics','level', 'candle light'),
			'player': import_sub_folders('graphics','player'),
			'saw': import_folder('graphics', 'enemies', 'saw', 'animation'),
			'saw_chain': import_image( 'graphics', 'enemies', 'saw', 'saw_chain'),
			'helicopter': import_folder('graphics', 'level', 'helicopter'),
			'boat': import_folder( 'graphics', 'objects', 'boat'),
			'spike': import_image( 'graphics', 'enemies', 'spike_ball', 'Spiked Ball'),
			'spike_chain': import_image( 'graphics', 'enemies', 'spike_ball', 'spiked_chain'),
			'tooth': import_folder('graphics','enemies', 'tooth', 'run'),
			'shell': import_sub_folders('graphics','enemies', 'shell'),
			'pearl': import_image( 'graphics', 'enemies', 'bullets', 'pearl'),
			'items': import_sub_folders('graphics', 'items'),
			'particle': import_folder('graphics', 'effects', 'particle'),
			'water_top': import_folder('graphics', 'level', 'water', 'top'),
			'water_body': import_image('graphics', 'level', 'water', 'body'),
			'bg_tiles': import_folder_dict('graphics', 'level', 'bg', 'tiles'),
			'cloud_small': import_folder('graphics','level', 'clouds', 'small'),
			'cloud_large': import_image('graphics','level', 'clouds', 'large_cloud'),
		}
		self.font = pygame.font.Font(join('graphics', 'ui', 'runescape_uf.ttf'), 40)
		self.ui_frames = {
			'heart': import_folder('graphics', 'ui', 'heart'), 
			'coin':import_image('graphics', 'ui', 'coin')
		}
		self.overworld_frames = {
			'palms': import_folder('graphics', 'overworld', 'palm'),
			'water': import_folder('graphics', 'overworld', 'water'),
			'path': import_folder_dict('graphics', 'overworld', 'path'),
			'icon': import_sub_folders('graphics', 'overworld', 'icon'),
		}

		self.audio_files = {name: load_sound(name) for name in ('coin', 'attack', 'jump', 'damage', 'pearl')}
		self.bg_music = load_music('starlight_city')
		self.bg_music.set_volume(MUSIC_VOLUME)

	def apply_mute(self):
		for name, sound in self.audio_files.items():
			sound.set_volume(0 if self.muted else SOUND_VOLUMES.get(name, 1.0))
		self.bg_music.set_volume(0 if self.muted else MUSIC_VOLUME)

	def toggle_mute(self):
		self.muted = not self.muted
		self.apply_mute()

	def toggle_fullscreen(self):
		if IS_WEB:
			# in a browser the page itself goes fullscreen (browsers only allow that from a real click or key press)
			try:
				import platform
				platform.window.pirateToggleFullscreen()
				return
			except Exception:
				pass  # page helper not there: fall back to the normal pygame way below
		try:
			pygame.display.toggle_fullscreen()
			self.fullscreen = not self.fullscreen
		except pygame.error:
			pass  # this system can't switch modes, keep playing windowed

	def quit_game(self):
		pygame.quit()
		sys.exit()

	def start_game(self):
		self.data = Data(self.ui)  # fresh hearts / coins / unlocks
		self.current_stage = Overworld(self.tmx_overworld, self.data, self.overworld_frames, self.switch_stage)
		self.main_menu.subtitle = ''
		self.state = 'playing'

	def game_over(self):
		self.main_menu.subtitle = 'Game Over - out of hearts. Try again!'
		self.main_menu.menu.index = 0
		self.state = 'menu'

	def pause(self):
		self.pause_snapshot = self.display_surface.copy()
		self.pause_menu.menu.index = 0
		pause_audio()
		self.state = 'paused'

	def resume(self):
		resume_audio()
		self.state = 'playing'

	def open_controls(self, came_from):
		self.controls_return = came_from
		self.state = 'controls'

	def open_guide(self, came_from):
		self.guide_return = came_from
		self.guide_screen.open()
		self.state = 'guide'

	def handle_event(self, event):
		if event.type == pygame.QUIT:
			self.quit_game()
		if event.type == pygame.KEYDOWN and event.key in (pygame.K_F11, pygame.K_f):
			if not IS_WEB:  # in a browser the page handles the F key itself, and F11 is the browser's own
				self.toggle_fullscreen()
			return

		if self.state == 'menu':
			action = self.main_menu.handle_event(event)
			if action == 'start': self.start_game()
			elif action == 'guide': self.open_guide('menu')
			elif action == 'controls': self.open_controls('menu')
			elif action == 'sound': self.toggle_mute()
			elif action == 'fullscreen': self.toggle_fullscreen()
			elif action == 'quit': self.quit_game()

		elif self.state == 'controls':
			if self.controls_screen.handle_event(event):
				self.state = self.controls_return

		elif self.state == 'guide':
			if self.guide_screen.handle_event(event) == 'back':
				self.state = self.guide_return

		elif self.state == 'paused':
			if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
				self.resume()
				return
			action = self.pause_menu.handle_event(event)
			if action == 'resume': self.resume()
			elif action == 'guide': self.open_guide('paused')
			elif action == 'controls': self.open_controls('paused')
			elif action == 'sound': self.toggle_mute()
			elif action == 'fullscreen': self.toggle_fullscreen()
			elif action == 'menu':
				resume_audio()
				self.main_menu.menu.index = 0
				self.state = 'menu'

		elif self.state == 'playing':
			if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
				self.pause()
			elif hasattr(self.current_stage, 'handle_event'):
				self.current_stage.handle_event(event)

	def update_frame(self):
		dt = self.clock.tick(0 if (self.state == 'playing' and not IS_WEB) else 60) / 1000
		dt = min(dt, 0.05)  # after a long pause (hidden tab, dialog, loading) don't let the game jump ahead
		for event in pygame.event.get():
			self.handle_event(event)

		if self.state == 'menu':
			self.main_menu.draw(dt)
		elif self.state == 'controls':
			if self.controls_return == 'menu':
				self.main_menu.draw_backdrop(dt)
			else:
				self.pause_menu.draw(self.pause_snapshot)
			self.controls_screen.draw()
		elif self.state == 'guide':
			if self.guide_return == 'menu':
				self.main_menu.draw_backdrop(dt)
			else:
				self.pause_menu.draw(self.pause_snapshot)
			self.guide_screen.draw()
		elif self.state == 'paused':
			self.pause_menu.draw(self.pause_snapshot)
		elif self.state == 'playing':
			if self.data.health <= 0:
				self.game_over()
			else:
				self.current_stage.run(dt)
				self.ui.update(dt)

		pygame.display.update()

	def run(self):
		while True:
			self.update_frame()
