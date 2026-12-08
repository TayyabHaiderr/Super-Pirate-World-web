from settings import * 
from sprites import Sprite, AnimatedSprite, Node, Icon, PathSprite
from groups import WorldSprites
from random import randint

class Overworld:
	def __init__(self, tmx_map, data, overworld_frames, switch_stage):
		self.display_surface = pygame.display.get_surface()
		self.data = data 
		self.switch_stage = switch_stage

		# groups 
		self.all_sprites = WorldSprites(data)
		self.node_sprites = pygame.sprite.Group()

		self.setup(tmx_map, overworld_frames)

		self.current_node = [node for node in self.node_sprites if node.level == 0][0]

		# fonts for the level labels
		self.label_font = pygame.font.Font(FONT_PATH, 32)
		self.small_font = pygame.font.Font(FONT_PATH, 24)

		self.path_frames = overworld_frames['path']
		self.create_path_sprites()

	def setup(self, tmx_map, overworld_frames):
		# tiles 
		for layer in ['main', 'top']:
			for x, y, surf in tmx_map.get_layer_by_name(layer).tiles():
				Sprite((x * TILE_SIZE,y * TILE_SIZE), surf, self.all_sprites, Z_LAYERS['bg tiles'])

		# water 
		for col in range(tmx_map.width):
			for row in range(tmx_map.height):
				AnimatedSprite((col * TILE_SIZE,row * TILE_SIZE), overworld_frames['water'], self.all_sprites, Z_LAYERS['bg'])

		# objects 
		for obj in tmx_map.get_layer_by_name('Objects'):
			if obj.name == 'palm':
				AnimatedSprite((obj.x, obj.y), overworld_frames['palms'], self.all_sprites, Z_LAYERS['main'], randint(4,6))
			else:
				z = Z_LAYERS['bg details' if obj.name == 'grass' else 'bg tiles']
				Sprite((obj.x, obj.y), obj.image, self.all_sprites, z)

		# paths
		self.paths = {}
		for obj in tmx_map.get_layer_by_name('Paths'):
			pos = [(int(p.x + TILE_SIZE / 2),int( p.y + TILE_SIZE / 2)) for p in obj.points]
			start = obj.properties['start'] 
			end  = obj.properties['end'] 
			self.paths[end] = {'pos': pos, 'start': start}

		# nodes & player 
		for obj in tmx_map.get_layer_by_name('Nodes'):

			# player
			if obj.name == 'Node' and obj.properties['stage'] == self.data.current_level:
				self.icon = Icon((obj.x + TILE_SIZE / 2, obj.y + TILE_SIZE / 2), self.all_sprites, overworld_frames['icon'])

			# nodes 
			if obj.name == 'Node':
				available_paths = {k:v for k,v in obj.properties.items() if k in ('left', 'right', 'up', 'down')}
				Node(
					pos = (obj.x, obj.y), 
					surf = overworld_frames['path']['node'], 
					groups = (self.all_sprites, self.node_sprites),
					level = obj.properties['stage'],
					data = self.data,
					paths = available_paths)

	def create_path_sprites(self):

		# get tiles from path 
		nodes = {node.level: vector(node.grid_pos) for node in self.node_sprites}
		path_tiles = {}

		for path_id, data in self.paths.items():
			path = data['pos']
			start_node, end_node = nodes[data['start']], nodes[path_id]
			path_tiles[path_id] = [start_node]

			for index, points in enumerate(path):
				if index < len(path) - 1:
					start, end = vector(points), vector(path[index + 1])
					path_dir = (end - start) / TILE_SIZE
					start_tile = vector(int(start[0]/ TILE_SIZE), int(start[1]/ TILE_SIZE))

					if path_dir.y:
						dir_y = 1 if path_dir.y > 0 else -1
						for y in range(dir_y, int(path_dir.y) + dir_y, dir_y):
							path_tiles[path_id].append(start_tile + vector(0,y))

					if path_dir.x:
						dir_x = 1 if path_dir.x > 0 else -1
						for x in range(dir_x, int(path_dir.x) + dir_x, dir_x):
							path_tiles[path_id].append(start_tile + vector(x,0))

			path_tiles[path_id].append(end_node)

		# create sprites 
		for key, path in path_tiles.items():
			for index, tile in enumerate(path):
				if index > 0 and index < len(path) - 1:
					prev_tile = path[index - 1] - tile
					next_tile = path[index + 1] - tile

					if prev_tile.x == next_tile.x:
						surf = self.path_frames['vertical']
					elif prev_tile.y == next_tile.y:
						surf = self.path_frames['horizontal']
					else:
						if prev_tile.x == -1 and next_tile.y == -1 or prev_tile.y == -1 and next_tile.x == -1:
							surf = self.path_frames['tl']
						elif prev_tile.x == 1 and next_tile.y == 1 or prev_tile.y == 1 and next_tile.x == 1:
							surf = self.path_frames['br']
						elif prev_tile.x == -1 and next_tile.y == 1 or prev_tile.y == 1 and next_tile.x == -1:
							surf = self.path_frames['bl']
						elif prev_tile.x == 1 and next_tile.y == -1 or prev_tile.y == -1 and next_tile.x == 1:
							surf = self.path_frames['tr']
						else:
							surf = self.path_frames['horizontal']

					PathSprite(
						pos = (tile.x * TILE_SIZE, tile.y * TILE_SIZE), 
						surf = surf, 
						groups = self.all_sprites, 
						level = key)

	def input(self):
		keys = pygame.key.get_pressed()
		if self.current_node and not self.icon.path:
			if key_down(keys) and self.current_node.can_move('down'):
				self.move('down')
			if key_left(keys) and self.current_node.can_move('left'):
				self.move('left')
			if key_right(keys) and self.current_node.can_move('right'):
				self.move('right')
			if key_up(keys) and self.current_node.can_move('up'):
				self.move('up')

	def handle_event(self, event):
		# Enter starts the level (event based, so a held Enter from a menu can't trigger it)
		if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
			if self.current_node and not self.icon.path and self.current_node.level not in LOCKED_LEVELS:
				self.data.current_level = self.current_node.level
				self.switch_stage('level')

	def move(self, direction):
		path_key = int(self.current_node.paths[direction][0])
		path_reverse = True if self.current_node.paths[direction][-1] == 'r' else False
		path = self.paths[path_key]['pos'][:] if not path_reverse else self.paths[path_key]['pos'][::-1]
		self.icon.start_move(path)

	def get_current_node(self):
		nodes = pygame.sprite.spritecollide(self.icon, self.node_sprites, False)
		if nodes:
			self.current_node = nodes[0]

	def draw_labels(self):
		offset = self.all_sprites.offset
		for node in self.node_sprites:
			locked = node.level > self.data.unlocked_level
			is_current = node is self.current_node

			coming_soon = node.level in LOCKED_LEVELS
			lines = [(f'LEVEL {DISPLAY_NUMBER[node.level]}', self.label_font)]
			if coming_soon:
				lines.append(('COMING SOON', self.small_font))
			elif locked:
				lines.append(('LOCKED', self.small_font))
			elif is_current:
				lines.append(('Press ENTER', self.small_font))

			if coming_soon:
				bg_color, text_color = COLORS['dark'], COLORS['sand']
			elif is_current and not locked:
				bg_color, text_color = COLORS['cream'], COLORS['dark']
			elif locked:
				bg_color, text_color = COLORS['dark'], COLORS['grey']
			else:
				bg_color, text_color = COLORS['dark'], COLORS['cream']

			surfs = [font.render(text, False, text_color) for text, font in lines]
			width = max(surf.get_width() for surf in surfs) + 28
			height = sum(surf.get_height() for surf in surfs) + 14

			pill = pygame.Surface((width, height), pygame.SRCALPHA)
			pygame.draw.rect(pill, bg_color, pill.get_rect(), border_radius = 10)
			y = 7
			for surf in surfs:
				pill.blit(surf, surf.get_rect(midtop = (width / 2, y)))
				y += surf.get_height()

			pill_rect = pill.get_rect(midtop = (node.rect.centerx + offset.x, node.rect.bottom + offset.y + 6))
			self.display_surface.blit(pill, pill_rect)

		# small hint at the bottom of the screen
		hint = self.small_font.render('ESC - Pause     F11 - Fullscreen', False, COLORS['cream'])
		shadow = self.small_font.render('ESC - Pause     F11 - Fullscreen', False, COLORS['dark'])
		hint_rect = hint.get_rect(midbottom = (WINDOW_WIDTH / 2, WINDOW_HEIGHT - 12))
		self.display_surface.blit(shadow, hint_rect.move(2, 2))
		self.display_surface.blit(hint, hint_rect)

	def run(self, dt):
		self.input()
		self.get_current_node()
		self.all_sprites.update(dt)
		self.all_sprites.draw(self.icon.rect.center)
		self.draw_labels()
