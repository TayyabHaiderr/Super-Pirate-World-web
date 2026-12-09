from settings import *


def draw_text(surface, font, text, color, pos, anchor = 'midtop', shadow = None):
	'''pixel-crisp text (no anti-aliasing), optionally with a drop shadow'''
	if shadow:
		shadow_surf = font.render(text, False, shadow)
		surface.blit(shadow_surf, shadow_surf.get_rect(**{anchor: pos}).move(4, 4))
	text_surf = font.render(text, False, color)
	rect = text_surf.get_rect(**{anchor: pos})
	surface.blit(text_surf, rect)
	return rect


class Menu:
	'''a list of options you move through with W/S or the arrow keys and pick with Enter / Space'''
	def __init__(self, options, font_size = 56):
		self.display_surface = pygame.display.get_surface()
		self.options = options  # list of (action, label); label can be a function so it can change (e.g. fullscreen on/off)
		self.index = 0
		self.rects = []  # clickable area of each option, filled in every time the menu is drawn
		self.font = pygame.font.Font(FONT_PATH, font_size)

	def label(self, option):
		label = option[1]
		return label() if callable(label) else label

	def option_at(self, pos):
		for i, rect in enumerate(self.rects):
			if rect.collidepoint(pos):
				return i
		return None

	def handle_event(self, event):
		# mouse: moving over an option highlights it, left click picks it
		if event.type == pygame.MOUSEMOTION:
			i = self.option_at(event.pos)
			if i is not None:
				self.index = i
			return None
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			i = self.option_at(event.pos)
			if i is not None:
				self.index = i
				return self.options[i][0]
			return None

		if event.type != pygame.KEYDOWN:
			return None
		if event.key in (pygame.K_UP, pygame.K_w):
			self.index = (self.index - 1) % len(self.options)
		elif event.key in (pygame.K_DOWN, pygame.K_s):
			self.index = (self.index + 1) % len(self.options)
		elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
			return self.options[self.index][0]
		return None

	def draw(self, center_x, top, spacing = 80, on_dark = False):
		self.rects = []
		for i, option in enumerate(self.options):
			text = self.label(option)
			y = top + i * spacing
			self.rects.append(self.font.render(text, False, COLORS['dark']).get_rect(center = (center_x, y)).inflate(120, 40))
			if i == self.index:
				text_surf = self.font.render(text, False, COLORS['cream'])
				pill = text_surf.get_rect(center = (center_x, y)).inflate(80, 22)
				pygame.draw.rect(self.display_surface, COLORS['dark'], pill, border_radius = 12)
				self.display_surface.blit(text_surf, text_surf.get_rect(center = (center_x, y)))
			else:
				text_surf = self.font.render(text, False, COLORS['cream'] if on_dark else COLORS['dark'])
				self.display_surface.blit(text_surf, text_surf.get_rect(center = (center_x, y)))


def draw_panel(surface, rect):
	pygame.draw.rect(surface, COLORS['dark'], rect.inflate(16, 16), border_radius = 22)
	pygame.draw.rect(surface, COLORS['sand'], rect, border_radius = 18)


class MainMenu:
	def __init__(self, large_cloud):
		self.display_surface = pygame.display.get_surface()
		self.large_cloud = large_cloud
		self.cloud_x = 0
		self.title_font = pygame.font.Font(FONT_PATH, 120)
		self.small_font = pygame.font.Font(FONT_PATH, 30)
		self.subtitle = ''
		self.menu = Menu([
			('start', 'Start Game'),
			('guide', 'Guide'),
			('controls', 'Controls'),
			('sound', None),  # labels for Sound and Fullscreen are filled in by Game so they can show On / Off
			('fullscreen', None),
			('quit', 'Quit'),
		], font_size = 48)
		self.horizon = 270

	def handle_event(self, event):
		return self.menu.handle_event(event)

	def draw_backdrop(self, dt):
		surface = self.display_surface
		surface.fill(COLORS['sand'])
		pygame.draw.rect(surface, COLORS['sea'], (0, self.horizon, WINDOW_WIDTH, WINDOW_HEIGHT - self.horizon))
		pygame.draw.line(surface, COLORS['cream'], (0, self.horizon), (WINDOW_WIDTH, self.horizon), 4)

		# the same slowly drifting cloud as in the levels
		cloud_w, cloud_h = self.large_cloud.get_size()
		self.cloud_x -= 50 * dt
		if self.cloud_x <= -cloud_w:
			self.cloud_x = 0
		for i in range(int(WINDOW_WIDTH / cloud_w) + 2):
			surface.blit(self.large_cloud, (self.cloud_x + cloud_w * i, self.horizon - cloud_h))

	def draw(self, dt):
		self.draw_backdrop(dt)
		draw_text(self.display_surface, self.title_font, 'SUPER PIRATE WORLD', COLORS['dark'],
			(WINDOW_WIDTH / 2, 70), shadow = COLORS['sea'])
		if self.subtitle:
			draw_text(self.display_surface, self.small_font, self.subtitle, COLORS['dark'],
				(WINDOW_WIDTH / 2, 205))
		self.menu.draw(WINDOW_WIDTH / 2, 322, spacing = 58)
		draw_text(self.display_surface, self.small_font, 'W / S or Up / Down to choose     Enter to select',
			COLORS['dark'], (WINDOW_WIDTH / 2, WINDOW_HEIGHT - 20), anchor = 'midbottom')


class PauseMenu:
	def __init__(self):
		self.display_surface = pygame.display.get_surface()
		self.title_font = pygame.font.Font(FONT_PATH, 90)
		self.small_font = pygame.font.Font(FONT_PATH, 30)
		self.veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
		self.veil.fill((51, 50, 61, 170))
		self.menu = Menu([
			('resume', 'Resume'),
			('guide', 'Guide'),
			('controls', 'Controls'),
			('sound', None),
			('fullscreen', None),
			('menu', 'Quit to Menu'),
		], font_size = 48)

	def handle_event(self, event):
		return self.menu.handle_event(event)

	def draw(self, snapshot):
		self.display_surface.blit(snapshot, (0, 0))
		self.display_surface.blit(self.veil, (0, 0))
		panel = pygame.Rect(0, 0, 620, 640)
		panel.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
		draw_panel(self.display_surface, panel)
		draw_text(self.display_surface, self.title_font, 'PAUSED', COLORS['dark'],
			(panel.centerx, panel.top + 30), shadow = COLORS['sea'])
		self.menu.draw(panel.centerx, panel.top + 195, spacing = 66)
		draw_text(self.display_surface, self.small_font, 'Esc - Resume', COLORS['dark'],
			(panel.centerx, panel.bottom - 22), anchor = 'midbottom')


class ControlsScreen:
	SECTIONS = [
		('IN A LEVEL', [
			('Move', 'Left / Right  or  A / D'),
			('Jump', 'Space / W / Up'),
			('Attack', 'X'),
			('Drop through platforms', 'Down  or  S'),
		]),
		('ON THE MAP', [
			('Move between levels', 'Arrow keys  or  W A S D'),
			('Play the level', 'Enter'),
		]),
		('ANYTIME', [
			('Pause', 'Esc'),
			('Fullscreen', 'F  or  F11'),
		]),
	]

	def __init__(self):
		self.display_surface = pygame.display.get_surface()
		self.title_font = pygame.font.Font(FONT_PATH, 80)
		self.header_font = pygame.font.Font(FONT_PATH, 36)
		self.font = pygame.font.Font(FONT_PATH, 32)
		self.small_font = pygame.font.Font(FONT_PATH, 28)

	def handle_event(self, event):
		'''returns True when the player wants to go back (key or left click)'''
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			return True
		return event.type == pygame.KEYDOWN and event.key in (
			pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_BACKSPACE)

	def draw(self):
		surface = self.display_surface
		panel = pygame.Rect(0, 0, 1040, 640)
		panel.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
		draw_panel(surface, panel)
		draw_text(surface, self.title_font, 'CONTROLS', COLORS['dark'], (panel.centerx, panel.top + 14),
			shadow = COLORS['sea'])

		y = panel.top + 110
		left, right = panel.left + 50, panel.right - 50
		for header, rows in self.SECTIONS:
			header_rect = draw_text(surface, self.header_font, header, COLORS['dark'], (left, y), anchor = 'topleft')
			pygame.draw.line(surface, COLORS['dark'], (left, header_rect.bottom + 2), (right, header_rect.bottom + 2), 3)
			y += 46
			for action, keys in rows:
				draw_text(surface, self.font, action, COLORS['dark'], (left + 20, y), anchor = 'topleft')
				key_surf = self.font.render(keys, False, COLORS['cream'])
				key_rect = key_surf.get_rect(topright = (right, y))
				pygame.draw.rect(surface, COLORS['dark'], key_rect.inflate(24, 4), border_radius = 8)
				surface.blit(key_surf, key_rect)
				y += 38
			y += 12

		draw_text(surface, self.small_font, 'Esc / Enter / Click - Back', COLORS['dark'],
			(panel.centerx, panel.bottom - 14), anchor = 'midbottom')


def fit_icon(surf, size = 64):
	'''scale a sprite to fit a square box; small sprites are enlarged in whole steps so the pixels stay crisp'''
	bounds = surf.get_bounding_rect()  # trim empty transparent padding
	if bounds.width and bounds.height:
		surf = surf.subsurface(bounds)
	w, h = surf.get_size()
	scale = min(size / w, size / h)
	if scale >= 1:
		scale = max(1, int(scale))
	return pygame.transform.scale(surf, (max(1, round(w * scale)), max(1, round(h * scale))))


def wrap_text(text, font, max_width):
	lines, line = [], ''
	for word in text.split(' '):
		test = f'{line} {word}'.strip()
		if font.size(test)[0] <= max_width:
			line = test
		else:
			lines.append(line)
			line = word
	lines.append(line)
	return lines


class GuideScreen:
	'''a few pages explaining every pickup, enemy and hazard, using the game's own sprites'''
	def __init__(self, level_frames, ui_frames):
		self.display_surface = pygame.display.get_surface()
		self.title_font = pygame.font.Font(FONT_PATH, 64)
		self.header_font = pygame.font.Font(FONT_PATH, 38)
		self.name_font = pygame.font.Font(FONT_PATH, 30)
		self.text_font = pygame.font.Font(FONT_PATH, 26)
		self.button_font = pygame.font.Font(FONT_PATH, 30)
		self.page = 0
		self.hover = None
		self.buttons = {}

		items = level_frames['items']
		flag = level_frames['flag'][0]
		icons = {
			'silver': items['silver'][0], 'gold': items['gold'][0], 'diamond': items['diamond'][0],
			'skull': items['skull'][0], 'potion': items['potion'][0],
			'tooth': level_frames['tooth'][0], 'shell': level_frames['shell']['idle'][0], 'pearl': level_frames['pearl'],
			'player': level_frames['player']['attack'][0], 'wall': level_frames['player']['wall'][0],
			'saw': level_frames['saw'][0], 'spikes': level_frames['floor_spike'][0], 'ball': level_frames['spike'],
			'water': self.make_water_icon(level_frames), 'flag': flag.subsurface((0, 0, flag.get_width(), 60)),
			'heart': ui_frames['heart'][0], 'helicopter': level_frames['helicopter'][0],
			'palm': level_frames['palms']['palm_small'][0],
		}
		self.icons = {name: fit_icon(surf) for name, surf in icons.items()}
		self.icons['heart'] = pygame.transform.scale(ui_frames['heart'][0], (48, 42))

		# (icon, name, description)
		self.pages = [
			('COINS AND TREASURE', [
				('silver', 'Silver coin', 'Worth 1 coin.'),
				('gold', 'Gold coin', 'Worth 5 coins.'),
				('diamond', 'Diamond', 'Worth 20 coins.'),
				('skull', 'Gold skull', 'The big prize: worth 50 coins.'),
				('potion', 'Red potion', 'Gives you 1 extra heart straight away.'),
			], 'Every 100 coins you collect turns into 1 extra heart.'),
			('ENEMIES', [
				('tooth', 'Tooth', 'Patrols back and forth along the ground. Touching it costs a heart.'),
				('shell', 'Shell', 'Fires a pearl every few seconds when you are in front of it and close by.'),
				('pearl', 'Pearl', 'Flies in a straight line and costs a heart if it hits you. It breaks on walls.'),
				('player', 'Your attack (X)', 'Turns a Tooth around and bounces a pearl back. It does not destroy them.'),
			], 'A hit costs 1 heart. Then you are safe for a moment.'),
			('HAZARDS', [
				('saw', 'Saw', 'Slides back and forth along its chain. Time your jump past it.'),
				('spikes', 'Floor spikes', 'Sharp spikes on floors and ceilings. Touching them costs a heart.'),
				('ball', 'Spiked ball', 'Swings on a chain like a pendulum. Costs a heart.'),
				('water', 'Bottom of the level', 'Falling out of the level costs a heart and sends you back to the map.'),
			], 'Lose all 5 hearts and the game is over.'),
			('THE LEVEL', [
				('flag', 'Flag', 'Reach it to finish the level and unlock the next one.'),
				('heart', 'Hearts', 'You start with 5. Potions and coins give you more.'),
				('helicopter', 'Moving platforms', 'Stand on them to ride. Press Down or S to drop through.'),
				('palm', 'Palm trees', 'You can stand on palm leaves too. Press Down or S to drop through.'),
				('wall', 'Wall jump', 'Slide down a wall. Then press jump to leap off it.'),
			], 'Levels open in order: finish one to unlock the next.'),
		]

	@staticmethod
	def make_water_icon(level_frames):
		# the game's water: wavy top frame sitting on the water body
		icon = pygame.Surface((64, 64), pygame.SRCALPHA)
		icon.blit(level_frames['water_body'], (0, 24))
		icon.blit(level_frames['water_top'][0], (0, 0))
		return icon

	def open(self):
		self.page = 0

	def go(self, step):
		self.page = max(0, min(len(self.pages) - 1, self.page + step))

	def button_at(self, pos):
		for name, rect in self.buttons.items():
			if rect.collidepoint(pos):
				if name == 'prev' and self.page == 0: continue
				if name == 'next' and self.page == len(self.pages) - 1: continue
				return name
		return None

	def press(self, name):
		if name == 'prev': self.go(-1)
		elif name == 'next': self.go(1)
		elif name == 'back': return 'back'
		return None

	def handle_event(self, event):
		'''returns 'back' when the player leaves the guide'''
		if event.type == pygame.MOUSEMOTION:
			self.hover = self.button_at(event.pos)
		elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			return self.press(self.button_at(event.pos))
		elif event.type == pygame.KEYDOWN:
			if event.key in (pygame.K_LEFT, pygame.K_a):
				self.go(-1)
			elif event.key in (pygame.K_RIGHT, pygame.K_d):
				self.go(1)
			elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
				if self.page == len(self.pages) - 1:
					return 'back'
				self.go(1)
			elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
				return 'back'
		return None

	def draw(self):
		surface = self.display_surface
		panel = pygame.Rect(0, 0, 1040, 640)
		panel.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
		draw_panel(surface, panel)

		draw_text(surface, self.title_font, 'GUIDE', COLORS['dark'], (panel.centerx, panel.top + 8), shadow = COLORS['sea'])
		draw_text(surface, self.button_font, f'{self.page + 1} / {len(self.pages)}', COLORS['dark'],
			(panel.right - 50, panel.top + 30), anchor = 'topright')

		header, rows, footnote = self.pages[self.page]
		left, right = panel.left + 50, panel.right - 50
		header_rect = draw_text(surface, self.header_font, header, COLORS['dark'], (left, panel.top + 76), anchor = 'topleft')
		pygame.draw.line(surface, COLORS['dark'], (left, header_rect.bottom + 2), (right, header_rect.bottom + 2), 3)

		row_h = 78
		y = panel.top + 134
		desc_x = panel.left + 400
		for icon_name, name, description in rows:
			icon = self.icons[icon_name]
			icon_box = pygame.Rect(left, y, 64, 64)
			surface.blit(icon, icon.get_rect(center = icon_box.center))
			draw_text(surface, self.name_font, name, COLORS['dark'], (left + 84, y + 32), anchor = 'midleft')
			lines = wrap_text(description, self.text_font, right - desc_x)
			line_h = self.text_font.get_linesize()
			text_y = y + 32 - len(lines) * line_h / 2
			for line in lines:
				draw_text(surface, self.text_font, line, COLORS['dark'], (desc_x, text_y), anchor = 'topleft')
				text_y += line_h
			y += row_h

		draw_text(surface, self.text_font, footnote, COLORS['dark'], (panel.centerx, panel.bottom - 82), anchor = 'midbottom')

		# clickable buttons
		self.buttons = {}
		for name, label, center_x in (('prev', '< Prev', panel.left + 190), ('back', 'Back', panel.centerx), ('next', 'Next >', panel.right - 190)):
			disabled = (name == 'prev' and self.page == 0) or (name == 'next' and self.page == len(self.pages) - 1)
			rect = pygame.Rect(0, 0, 190, 46)
			rect.center = (center_x, panel.bottom - 40)
			self.buttons[name] = rect
			hovered = self.hover == name and not disabled
			fill = COLORS['dark'] if not disabled else COLORS['sand']
			pygame.draw.rect(surface, fill, rect, border_radius = 10)
			if disabled:
				pygame.draw.rect(surface, COLORS['grey'], rect, width = 3, border_radius = 10)
			text_color = COLORS['grey'] if disabled else (COLORS['sand'] if hovered else COLORS['cream'])
			draw_text(surface, self.button_font, label, text_color, rect.center, anchor = 'center')
