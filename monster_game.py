#!/usr/bin/env python3
"""
Dungeon Explorer with Monsters
Features: Monsters that roam rooms and chase players
"""

import pygame
import sys
import random
import os
import json
import argparse
import pickle
import datetime
from dungeon_generator import DungeonGenerator, Monster, Room

# Try to import py_aseprite, fall back to None if not available
try:
    import aseprite
    ASEPRITE_AVAILABLE = True
except ImportError:
    ASEPRITE_AVAILABLE = False
    aseprite = None


class LevelData:
    """Stores data for a specific dungeon level"""
    def __init__(self, level_number, dungeon_map, monsters, collectibles, 
                 player_start_pos=None, visited_cells=None, last_seen=None):
        self.level_number = level_number
        self.dungeon_map = dungeon_map
        self.monsters = monsters
        self.collectibles = collectibles
        self.player_start_pos = player_start_pos
        self.visited_cells = visited_cells if visited_cells is not None else set()
        self.last_seen = last_seen if last_seen is not None else {}


class LevelManager:
    """Manages multiple dungeon levels and level transitions"""
    def __init__(self, map_width, map_height):
        self.map_width = map_width
        self.map_height = map_height
        self.levels = {}  # Dictionary of level_number -> LevelData
        self.current_level = 1
        
    def get_current_level_data(self):
        """Get the current level data, generating it if necessary"""
        if self.current_level not in self.levels:
            self._generate_level(self.current_level)
        return self.levels[self.current_level]
    
    def _generate_level(self, level_number):
        """Generate a new level"""
        print(f"Generating level {level_number}...")
        
        # Create a new dungeon generator for this level
        dungeon_generator = DungeonGenerator(self.map_width, self.map_height)
        
        # First level only has down stairs, other levels have both
        has_up_stairs = level_number > 1
        
        # Generate the level
        dungeon_generator.generate_dungeon(
            level=level_number, 
            has_up_stairs=has_up_stairs
        )
        
        # Get player starting position for this level
        if level_number == 1:
            # For first level, get a random floor position
            player_x, player_y = dungeon_generator.get_random_floor_position()
        else:
            # For other levels, player starts at up stairs
            player_x, player_y = None, None
            for y in range(self.map_height):
                for x in range(self.map_width):
                    if dungeon_generator.dungeon_map[y, x] == dungeon_generator.STAIRS_UP:
                        player_x, player_y = x, y
                        break
                if player_x is not None:
                    break
            
            # Fallback to random position if no stairs found
            if player_x is None or player_y is None:
                player_x, player_y = dungeon_generator.get_random_floor_position()
        
        # Spawn monsters (excluding player's starting room)
        monsters = dungeon_generator.spawn_monsters(
            monster_density=0.3, 
            player_pos=(player_x, player_y)
        )
        
        # Generate collectibles
        collectibles = []
        num_treasures = random.randint(4, 8)
        num_potions = random.randint(2, 4)
        
        # Place treasures
        for _ in range(num_treasures):
            for attempt in range(30):
                x, y = dungeon_generator.get_random_floor_position()
                # Check if position is clear
                position_clear = True
                for monster in monsters:
                    if monster.x == x and monster.y == y:
                        position_clear = False
                        break
                if position_clear:
                    collectibles.append(Collectible(x, y, "treasure"))
                    break
        
        # Place health potions
        for _ in range(num_potions):
            for attempt in range(30):
                x, y = dungeon_generator.get_random_floor_position()
                # Check if position is clear
                position_clear = True
                for monster in monsters:
                    if monster.x == x and monster.y == y:
                        position_clear = False
                        break
                for collectible in collectibles:
                    if collectible.x == x and collectible.y == y:
                        position_clear = False
                        break
                if position_clear:
                    collectibles.append(Collectible(x, y, "health_potion"))
                    break
        
        # Store the level with player starting position
        self.levels[level_number] = LevelData(
            level_number, 
            dungeon_generator, 
            monsters, 
            collectibles,
            player_start_pos=(player_x, player_y)
        )
        
    def change_level(self, direction, player_pos):
        """Change to a different level. Returns new player position or None if invalid"""
        current_data = self.get_current_level_data()
        
        # Check if player is on stairs
        tile_value = current_data.dungeon_map.dungeon_map[player_pos[1], player_pos[0]]
        
        if direction == "down" and tile_value == current_data.dungeon_map.STAIRS_DOWN:
            # Save current level state
            current_data.visited_cells = getattr(current_data, 'visited_cells', set())
            current_data.last_seen = getattr(current_data, 'last_seen', {})
            
            # Move to next level
            self.current_level += 1
            new_data = self.get_current_level_data()
            
            # Find up stairs position to place player
            for y in range(self.map_height):
                for x in range(self.map_width):
                    if new_data.dungeon_map.dungeon_map[y, x] == new_data.dungeon_map.STAIRS_UP:
                        return (x, y)
            
            # Fallback to random floor position if no up stairs found
            return new_data.dungeon_map.get_random_floor_position()
            
        elif direction == "up" and tile_value == current_data.dungeon_map.STAIRS_UP:
            if self.current_level > 1:
                # Save current level state
                current_data.visited_cells = getattr(current_data, 'visited_cells', set())
                current_data.last_seen = getattr(current_data, 'last_seen', {})
                
                # Move to previous level
                self.current_level -= 1
                new_data = self.get_current_level_data()
                
                # Find down stairs position to place player
                for y in range(self.map_height):
                    for x in range(self.map_width):
                        if new_data.dungeon_map.dungeon_map[y, x] == new_data.dungeon_map.STAIRS_DOWN:
                            return (x, y)
                
                # Fallback to random floor position
                return new_data.dungeon_map.get_random_floor_position()
        
        return None  # Invalid level change


class Collectible:
    """Represents collectible items in the dungeon"""
    def __init__(self, x, y, item_type="treasure"):
        self.x = x
        self.y = y
        self.item_type = item_type
        self.collected = False


class EnhancedPlayer:
    """Enhanced player with inventory, stats, and combat abilities"""
    
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.prev_x = x
        self.prev_y = y
        self.treasures_collected = 0
        self.steps_taken = 0
        self.health = 1000
        self.max_health = 1000
        self.attack_mode = False
        self.attack_cooldown = 0
    
    def move(self, dx: int, dy: int, dungeon_map, monsters=None):
        """Move player if the destination is walkable and not occupied by a monster"""
        new_x = self.x + dx
        new_y = self.y + dy
        
        # Check if there's a monster in the target position for attack
        if monsters:
            for monster in monsters:
                if not monster.is_dead and monster.x == new_x and monster.y == new_y:
                    # There's a monster here - this becomes an attack instead of movement
                    return self._perform_attack(dx, dy, monsters)
        
        if dungeon_map.is_walkable(new_x, new_y):
            self.prev_x = self.x
            self.prev_y = self.y
            self.x = new_x
            self.y = new_y
            self.steps_taken += 1
            return True
        return False
    
    def take_damage(self, damage: int):
        """Take damage from monsters"""
        self.health = max(0, self.health - damage)
    
    def heal(self, amount: int) -> int:
        """Heal the player and return actual amount healed"""
        old_health = self.health
        self.health = min(self.max_health, self.health + amount)
        actual_healed = self.health - old_health
        return actual_healed
    
    def is_alive(self) -> bool:
        """Check if player is still alive"""
        return self.health > 0
    
    def can_attack(self) -> bool:
        """Check if player can attack (not on cooldown)"""
        return self.attack_cooldown <= 0
    
    def get_adjacent_monsters(self, monsters) -> list:
        """Get list of adjacent monsters with their directions"""
        adjacent = []
        for monster in monsters:
            if monster.is_dead:
                continue
            
            dx = monster.x - self.x
            dy = monster.y - self.y
            
            # Check if monster is adjacent (within 1 cell, not overlapping)
            if abs(dx) <= 1 and abs(dy) <= 1 and (abs(dx) + abs(dy)) > 0:
                # Normalize direction for clarity
                dir_x = 1 if dx > 0 else (-1 if dx < 0 else 0)
                dir_y = 1 if dy > 0 else (-1 if dy < 0 else 0)
                adjacent.append((monster, dir_x, dir_y))
        
        return adjacent

    def start_attack_mode(self):
        """Enter attack mode - next direction input will be an attack"""
        if self.can_attack():
            self.attack_mode = True
    
    def immediate_attack(self, monsters) -> tuple:
        """Immediate attack - auto-target single adjacent monster or prompt for direction"""
        if not self.can_attack():
            return (None, 0, False, "on_cooldown")
        
        adjacent_monsters = self.get_adjacent_monsters(monsters)
        
        if len(adjacent_monsters) == 0:
            return (None, 0, False, "no_targets")
        elif len(adjacent_monsters) == 1:
            # Auto-attack the single adjacent monster
            monster, dir_x, dir_y = adjacent_monsters[0]
            return self._perform_attack(dir_x, dir_y, monsters)
        else:
            # Multiple adjacent monsters - need direction input
            return (None, 0, False, "multiple_targets")
    
    def _perform_attack(self, dx: int, dy: int, monsters) -> tuple:
        """Internal method to perform the actual attack"""
        self.attack_cooldown = 20  # 20 frame cooldown
        
        target_x = self.x + dx
        target_y = self.y + dy
        
        # Find monster at target position (adjacent, not overlapping)
        target_monster = None
        for monster in monsters:
            if monster.x == target_x and monster.y == target_y and not monster.is_dead:
                # Verify the monster is actually adjacent (within 1 cell)
                distance_x = abs(monster.x - self.x)
                distance_y = abs(monster.y - self.y)
                
                if distance_x <= 1 and distance_y <= 1 and (distance_x + distance_y) > 0:
                    target_monster = monster
                    break
        
        if target_monster:
            # 80% hit chance for player
            if random.random() < 0.8:
                damage = random.randint(12, 20)  # 12-20 damage
                monster_killed = target_monster.take_damage(damage)
                return (target_monster, damage, monster_killed, "hit")
            else:
                return (target_monster, 0, False, "miss")  # Miss
        
        return (None, 0, False, "no_target")  # No target

    def attack(self, dx: int, dy: int, monsters) -> tuple:
        """Attack in a direction. Returns (monster_hit, damage_dealt, monster_killed)"""
        if not self.attack_mode or not self.can_attack():
            return (None, 0, False)
        
        self.attack_mode = False
        self.attack_cooldown = 20  # 20 frame cooldown
        
        target_x = self.x + dx
        target_y = self.y + dy
        
        # Find monster at target position (adjacent, not overlapping)
        target_monster = None
        for monster in monsters:
            if monster.x == target_x and monster.y == target_y and not monster.is_dead:
                # Verify the monster is actually adjacent (within 1 cell)
                distance_x = abs(monster.x - self.x)
                distance_y = abs(monster.y - self.y)
                
                if distance_x <= 1 and distance_y <= 1 and (distance_x + distance_y) > 0:
                    target_monster = monster
                    break
        
        if target_monster:
            # 80% hit chance for player
            if random.random() < 0.8:
                damage = random.randint(12, 20)  # 12-20 damage
                monster_killed = target_monster.take_damage(damage)
                return (target_monster, damage, monster_killed)
            else:
                return (target_monster, 0, False)  # Miss
        
        return (None, 0, False)  # No target
    
    def update(self):
        """Update player state (cooldowns, etc.)"""
        self.attack_cooldown = max(0, self.attack_cooldown - 1)


class MonsterDungeonGame:
    """Enhanced dungeon game with monsters"""
    
    def __init__(self, width: int = 60, height: int = 40):
        pygame.init()
        
        # Get display info for fullscreen
        display_info = pygame.display.Info()
        self.screen_width = display_info.current_w
        self.screen_height = display_info.current_h
        
        # Game settings - 24x24 tiles
        self.tile_size = 24
        
        # Calculate map dimensions to fit screen
        # Reserve space for UI at bottom
        ui_height = 120
        available_height = self.screen_height - ui_height
        
        self.map_width = self.screen_width // self.tile_size
        self.map_height = available_height // self.tile_size
        
        # Ensure minimum size
        self.map_width = max(40, self.map_width)
        self.map_height = max(30, self.map_height)
        
        # Monster colors by type
        self.monster_colors = {
            "goblin": (34, 139, 34),      # Forest Green
            "orc": (128, 0, 0),           # Dark Red
            "skeleton": (211, 211, 211),  # Light Gray
            "spider": (75, 0, 130),       # Indigo
        }
        
        # Color themes
        self.themes = {
            "classic": {
                "wall": (128, 128, 128),
                "floor": (255, 255, 255),
                "door": (139, 69, 19),
                "player": (0, 100, 255),
                "player_border": (255, 0, 0),
                "treasure": (255, 215, 0),
                "health_potion": (255, 20, 147),  # Deep Pink
                "background": (0, 0, 0),
                "health_bar": (255, 0, 0),
                "health_bg": (100, 100, 100)
            },
            "cave": {
                "wall": (101, 67, 33),
                "floor": (205, 175, 149),
                "door": (160, 82, 45),
                "player": (50, 150, 50),
                "player_border": (255, 255, 255),
                "treasure": (255, 215, 0),
                "health_potion": (255, 20, 147),  # Deep Pink
                "background": (20, 20, 20),
                "health_bar": (255, 100, 100),
                "health_bg": (80, 60, 40)
            },
            "ice": {
                "wall": (173, 216, 230),
                "floor": (240, 248, 255),
                "door": (100, 149, 237),
                "player": (255, 20, 147),
                "player_border": (0, 0, 139),
                "treasure": (255, 215, 0),
                "health_potion": (255, 20, 147),  # Deep Pink
                "background": (25, 25, 112),
                "health_bar": (255, 182, 193),
                "health_bg": (70, 70, 140)
            }
        }
        
        self.current_theme = "classic"
        self.colors = self.themes[self.current_theme]
        
        # Initialize pygame - windowed mode
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Dungeon Explorer with Monsters")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 20)
        self.title_font = pygame.font.Font(None, 24)
        
        # Load sprites
        self.load_sprites()
        
        # Game objects
        self.level_manager = LevelManager(self.map_width, self.map_height)
        self.player = None
        self.running = True
        self.game_over = False
        self.victory = False
        self.waiting_for_direction = False  # For multi-target attack mode
        
        # Movement timing for continuous movement
        self.move_delay = 150  # milliseconds between moves when holding key
        self.last_move_time = 0
        
        # Fog of war
        self.visited_cells = set()  # Cells that have been seen
        self.last_seen = {}  # What was last seen in each cell
        self.show_fog_of_war = True  # Global toggle for fog of war visibility
        
        # Console system for displaying messages
        self.console_buffer = []  # Store last 5 messages
        self.max_console_lines = 5
        
        # Generate initial level and place player
        self.initialize_first_level()
    
    def console_print(self, message):
        """Add a message to the console buffer and print to terminal"""
        print(message)  # Still print to terminal
        self.console_buffer.append(message)
        # Keep only the last N messages
        if len(self.console_buffer) > self.max_console_lines:
            self.console_buffer.pop(0)
    
    def load_sprites(self):
        """Load sprites from PNG files (Aseprite files can be used as source but we load PNG exports)"""
        self.sprites = {}
        
        # Sprite files to load (matching actual filenames in assets/sprites/)
        sprite_files = {
            'player': 'soldier',  # Use soldier.png for player
            'monster': 'orc'      # Use orc.png for all monsters
        }
      
        for sprite_name, file_name in sprite_files.items():
            sprite_surface = None
            
            # Load PNG files
            png_path = f"assets/sprites/{file_name}.png"
            if os.path.exists(png_path):
                try:
                    sprite_surface = pygame.image.load(png_path)
                    print(f"Loaded sprite: {png_path}")
                except Exception as e:
                    print(f"Failed to load {png_path}: {e}")
            else:
                print(f"Sprite file not found: {png_path}")
            
            # Scale sprite to tile size if loaded
            if sprite_surface is not None:
                self.sprites[sprite_name] = pygame.transform.scale(
                    sprite_surface, (self.tile_size, self.tile_size)
                )
                print(f"Scaled {sprite_name} sprite to {self.tile_size}x{self.tile_size}")
            else:
                print(f"Warning: Could not load sprite for {sprite_name}, will use fallback shapes")
                self.sprites[sprite_name] = None
    
    def initialize_first_level(self):
        """Initialize the first level and place player"""
        level_data = self.level_manager.get_current_level_data()
        
        # Use the player starting position determined during level creation
        if level_data.player_start_pos:
            player_x, player_y = level_data.player_start_pos
        else:
            # Fallback to random position
            player_x, player_y = level_data.dungeon_map.get_random_floor_position()
            
        self.player = EnhancedPlayer(player_x, player_y)
        
        # Update fog of war for initial position
        self.update_line_of_sight()
    
    def get_current_level_data(self):
        """Get the current level data"""
        return self.level_manager.get_current_level_data()
    
    def save_game(self, filename=None):
        """Save the current game state to a file"""
        if filename is None:
            # Generate auto-save filename with timestamp
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"savegame_{timestamp}.pkl"
        
        # Create saves directory if it doesn't exist
        os.makedirs("saves", exist_ok=True)
        filepath = os.path.join("saves", filename)
        
        # Prepare game state for serialization
        game_state = {
            'version': '1.0',
            'timestamp': datetime.datetime.now().isoformat(),
            'map_width': self.map_width,
            'map_height': self.map_height,
            'current_level': self.level_manager.current_level,
            'player_data': {
                'x': self.player.x,
                'y': self.player.y,
                'prev_x': self.player.prev_x,
                'prev_y': self.player.prev_y,
                'treasures_collected': self.player.treasures_collected,
                'steps_taken': self.player.steps_taken,
                'health': self.player.health,
                'max_health': self.player.max_health,
                'attack_mode': self.player.attack_mode,
                'attack_cooldown': self.player.attack_cooldown
            },
            'levels': {},
            'global_state': {
                'visited_cells': list(self.visited_cells),
                'last_seen': self.last_seen,
                'show_fog_of_war': self.show_fog_of_war,
                'game_over': self.game_over,
                'victory': self.victory
            }
        }
        
        # Save all generated levels
        for level_num, level_data in self.level_manager.levels.items():
            game_state['levels'][level_num] = {
                'level_number': level_data.level_number,
                'dungeon_map': level_data.dungeon_map.dungeon_map.tolist(),
                'player_start_pos': level_data.player_start_pos,
                'visited_cells': list(level_data.visited_cells),
                'last_seen': level_data.last_seen,
                'monsters': [
                    {
                        'x': monster.x,
                        'y': monster.y,
                        'hit_points': monster.hit_points,
                        'max_hit_points': monster.max_hit_points,
                        'monster_type': monster.monster_type,
                        'is_dead': monster.is_dead,
                        'last_move_time': getattr(monster, 'last_move_time', 0),
                        'move_cooldown': getattr(monster, 'move_cooldown', 0),
                        'attack_cooldown': getattr(monster, 'attack_cooldown', 0),
                        'aggressive': getattr(monster, 'aggressive', False),
                        'target_x': getattr(monster, 'target_x', monster.x),
                        'target_y': getattr(monster, 'target_y', monster.y)
                    }
                    for monster in level_data.monsters
                ],
                'collectibles': [
                    {
                        'x': collectible.x,
                        'y': collectible.y,
                        'item_type': collectible.item_type,
                        'collected': collectible.collected
                    }
                    for collectible in level_data.collectibles
                ]
            }
        
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(game_state, f)
            print(f"Game saved to {filepath}")
            return filepath
        except Exception as e:
            print(f"Error saving game: {e}")
            return None
    
    def load_game(self, filename):
        """Load a game state from a file"""
        filepath = filename
        if not os.path.exists(filepath):
            # Try in saves directory
            filepath = os.path.join("saves", filename)
            if not os.path.exists(filepath):
                print(f"Save file not found: {filename}")
                return False
        
        try:
            with open(filepath, 'rb') as f:
                game_state = pickle.load(f)
            
            # Verify version compatibility
            if game_state.get('version') != '1.0':
                print(f"Warning: Save file version {game_state.get('version')} may not be compatible")
            
            # Restore game dimensions
            self.map_width = game_state['map_width']
            self.map_height = game_state['map_height']
            
            # Create new level manager
            self.level_manager = LevelManager(self.map_width, self.map_height)
            self.level_manager.current_level = game_state['current_level']
            
            # Restore player
            player_data = game_state['player_data']
            self.player = EnhancedPlayer(player_data['x'], player_data['y'])
            self.player.prev_x = player_data['prev_x']
            self.player.prev_y = player_data['prev_y']
            self.player.treasures_collected = player_data['treasures_collected']
            self.player.steps_taken = player_data['steps_taken']
            self.player.health = player_data['health']
            self.player.max_health = player_data['max_health']
            self.player.attack_mode = player_data['attack_mode']
            self.player.attack_cooldown = player_data['attack_cooldown']
            
            # Restore global state
            global_state = game_state['global_state']
            self.visited_cells = set(tuple(cell) for cell in global_state['visited_cells'])
            self.last_seen = global_state['last_seen']
            self.show_fog_of_war = global_state['show_fog_of_war']
            self.game_over = global_state['game_over']
            self.victory = global_state['victory']
            
            # Restore all levels
            for level_num, level_state in game_state['levels'].items():
                # Recreate dungeon map
                import numpy as np
                dungeon_array = np.array(level_state['dungeon_map'])
                dungeon_map = DungeonGenerator(self.map_width, self.map_height)
                dungeon_map.dungeon_map = dungeon_array
                
                # Recreate monsters
                monsters = []
                for monster_data in level_state['monsters']:
                    # Create a basic monster object without the room requirement
                    monster = Monster.__new__(Monster)  # Create without calling __init__
                    monster.x = monster_data['x']
                    monster.y = monster_data['y']
                    monster.monster_type = monster_data['monster_type']
                    monster.hit_points = monster_data['hit_points']
                    monster.max_hit_points = monster_data['max_hit_points']
                    monster.is_dead = monster_data['is_dead']
                    monster.last_move_time = monster_data.get('last_move_time', 0)
                    monster.move_cooldown = monster_data.get('move_cooldown', 0)
                    monster.attack_cooldown = monster_data.get('attack_cooldown', 0)
                    monster.aggressive = monster_data.get('aggressive', False)
                    monster.target_x = monster_data.get('target_x', monster.x)
                    monster.target_y = monster_data.get('target_y', monster.y)
                    monster.last_player_room = None
                    
                    # Find the room that contains this monster
                    monster.start_room = None
                    for room in dungeon_map.rooms:
                        if room.contains_position(monster.x, monster.y):
                            monster.start_room = room
                            break
                    
                    # If no room found, create a dummy room to prevent crashes
                    if monster.start_room is None:
                        monster.start_room = Room(monster.x, monster.y, 1, 1)
                    
                    monsters.append(monster)
                
                # Recreate collectibles
                collectibles = []
                for collectible_data in level_state['collectibles']:
                    collectible = Collectible(
                        collectible_data['x'],
                        collectible_data['y'],
                        collectible_data['item_type']
                    )
                    collectible.collected = collectible_data['collected']
                    collectibles.append(collectible)
                
                # Create level data
                level_data = LevelData(
                    level_state['level_number'],
                    dungeon_map,
                    monsters,
                    collectibles,
                    level_state['player_start_pos'],
                    set(tuple(cell) for cell in level_state['visited_cells']),
                    level_state['last_seen']
                )
                
                self.level_manager.levels[int(level_num)] = level_data
            
            print(f"Game loaded from {filepath}")
            print(f"Loaded at level {self.level_manager.current_level} with {self.player.health}/{self.player.max_health} HP")
            return True
            
        except Exception as e:
            print(f"Error loading game: {e}")
            return False
    
    def update_line_of_sight(self):
        """Update line of sight and fog of war"""
        if not self.player:
            return
            
        level_data = self.get_current_level_data()
        
        # Calculate line of sight from player position
        visible_cells = level_data.dungeon_map.calculate_line_of_sight(
            self.player.x, self.player.y, sight_range=8
        )
        
        # Update visited cells
        for x, y in visible_cells:
            self.visited_cells.add((x, y))
            
            # Store what we can see in this cell
            tile_value = level_data.dungeon_map.dungeon_map[y, x]
            tile_name = self.get_tile_name_from_value(tile_value)
            self.last_seen[(x, y)] = {
                'tile': tile_name,
                'monster': None,
                'collectible': None
            }
            
            # Check for monsters in this cell
            for monster in level_data.monsters:
                if monster.x == x and monster.y == y and not monster.is_dead:
                    self.last_seen[(x, y)]['monster'] = monster.monster_type
                    break
            
            # Check for collectibles in this cell
            for collectible in level_data.collectibles:
                if (collectible.x == x and collectible.y == y and 
                    not collectible.collected):
                    self.last_seen[(x, y)]['collectible'] = collectible.item_type
                    break
    
    def get_tile_name_from_value(self, tile_value):
        """Convert numeric tile value to string name"""
        from dungeon_generator import DungeonGenerator
        if tile_value == DungeonGenerator.WALL:
            return "WALL"
        elif tile_value == DungeonGenerator.FLOOR:
            return "FLOOR"
        elif tile_value == DungeonGenerator.DOOR:
            return "DOOR"
        elif tile_value == DungeonGenerator.STAIRS_DOWN:
            return "STAIRS_DOWN"
        elif tile_value == DungeonGenerator.STAIRS_UP:
            return "STAIRS_UP"
        else:
            return "UNKNOWN"
    
    def generate_new_dungeon(self):
        """Generate a completely new set of levels (for R key)"""
        # Clear fog visually before generating new dungeon
        self.clear_fog_of_war()
        self.level_manager = LevelManager(self.map_width, self.map_height)
        self.visited_cells = set()
        self.last_seen = {}
        self.initialize_first_level()
        self.game_over = False
        self.victory = False
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r:
                    self.generate_new_dungeon()
                elif event.key == pygame.K_PAGEDOWN and not self.game_over:
                    # Try to go down stairs
                    self.try_stairs("down")
                elif event.key == pygame.K_PAGEUP and not self.game_over:
                    # Try to go up stairs  
                    self.try_stairs("up")
                elif event.key == pygame.K_t:
                    self.cycle_theme()
                elif (event.key == pygame.K_s and 
                      pygame.key.get_pressed()[pygame.K_LCTRL]):
                    # Ctrl+S to manually save
                    filename = self.save_game()
                    if filename:
                        self.console_print("Game saved!")
                elif event.key == pygame.K_g:
                    # Toggle fog of war
                    self.show_fog_of_war = not self.show_fog_of_war
                    status = "enabled" if self.show_fog_of_war else "disabled"
                    self.console_print(f"Fog of war {status}")
                elif event.key == pygame.K_f and not self.game_over:
                    # F key no longer used for attack - attacks are now directional movement
                    self.console_print("Attack by moving into monsters with arrow keys!")
                elif not self.game_over:
                    # Handle movement (and potential attacks)
                    self.handle_movement_key(event)

    def handle_movement_key(self, event):
        """Handle movement keys - move or attack if monster in direction"""
        dx, dy = 0, 0
        if event.key == pygame.K_UP:
            dy = -1
        elif event.key == pygame.K_DOWN:
            dy = 1
        elif event.key == pygame.K_LEFT:
            dx = -1
        elif event.key == pygame.K_RIGHT:
            dx = 1
        
        if dx != 0 or dy != 0:
            level_data = self.get_current_level_data()
            target_x = self.player.x + dx
            target_y = self.player.y + dy
            
            # Check if there's a monster at the target position
            target_monster = None
            for monster in level_data.monsters:
                if (not monster.is_dead and 
                    monster.x == target_x and monster.y == target_y):
                    target_monster = monster
                    break
            
            if target_monster:
                # Attack the monster
                if self.player.can_attack():
                    result = self.player._perform_attack(dx, dy, level_data.monsters)
                    target_monster, damage, killed, status = result
                    
                    if status == "hit":
                        if killed:
                            self.console_print(f"You killed the {target_monster.monster_type}! Dealt {damage} damage.")
                        else:
                            self.console_print(f"You hit the {target_monster.monster_type} for {damage} damage! ({target_monster.hit_points}/{target_monster.max_hit_points} HP)")
                    elif status == "miss":
                        self.console_print(f"You missed the {target_monster.monster_type}!")
                    # Update move timing to prevent continuous movement from triggering
                    self.last_move_time = pygame.time.get_ticks()
                else:
                    self.console_print("Attack on cooldown!")
            else:
                # Normal movement
                if self.player.move(dx, dy, level_data.dungeon_map, level_data.monsters):
                    self.check_collectibles()
                    self.update_line_of_sight()
                    self.check_stairs()
                    # Update move timing to prevent continuous movement from double-moving
                    self.last_move_time = pygame.time.get_ticks()
    
    def handle_continuous_movement(self):
        """Handle continuous movement when keys are held down"""
        if self.game_over or self.waiting_for_direction:
            return
            
        current_time = pygame.time.get_ticks()
        if current_time - self.last_move_time < self.move_delay:
            return
            
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        
        # Check for movement keys
        if keys[pygame.K_UP]:
            dy = -1
        elif keys[pygame.K_DOWN]:
            dy = 1
        elif keys[pygame.K_LEFT]:
            dx = -1
        elif keys[pygame.K_RIGHT]:
            dx = 1
        
        # Only move if a direction key is pressed and enough time has passed
        if (dx != 0 or dy != 0):
            level_data = self.get_current_level_data()
            if self.player.move(dx, dy, level_data.dungeon_map, level_data.monsters):
                self.check_collectibles()
                self.update_line_of_sight()
                self.check_stairs()
                self.last_move_time = current_time
    
    def _get_direction_name(self, dx: int, dy: int) -> str:
        """Convert direction vector to readable name"""
        if dx == 0 and dy == -1:
            return "Up"
        elif dx == 0 and dy == 1:
            return "Down"
        elif dx == -1 and dy == 0:
            return "Left"
        elif dx == 1 and dy == 0:
            return "Right"
        elif dx == -1 and dy == -1:
            return "Up-Left"
        elif dx == 1 and dy == -1:
            return "Up-Right"
        elif dx == -1 and dy == 1:
            return "Down-Left"
        elif dx == 1 and dy == 1:
            return "Down-Right"
        else:
            return "Unknown"
    
    def cycle_theme(self):
        """Cycle through visual themes"""
        theme_names = list(self.themes.keys())
        current_index = theme_names.index(self.current_theme)
        next_index = (current_index + 1) % len(theme_names)
        self.current_theme = theme_names[next_index]
        self.colors = self.themes[self.current_theme]
        print(f"Switched to {self.current_theme} theme")
    
    def try_stairs(self, direction):
        """Try to use stairs in the given direction"""
        new_pos = self.level_manager.change_level(direction, (self.player.x, self.player.y))
        
        if new_pos:
            # Auto-save before level change
            self.save_game()
            
            # Move player to new level
            self.player.x, self.player.y = new_pos
            
            # Completely clear fog of war state and screen for transition
            self.clear_fog_of_war()
            
            # Reset fog of war data - start fresh on each level
            self.visited_cells = set()
            self.last_seen = {}
            
            # Update line of sight for new level (this will populate initial visibility)
            self.update_line_of_sight()
            
            # Force a complete re-render of the new level
            self.render()
            pygame.display.flip()
            
            print(f"You went {direction} to level {self.level_manager.current_level}")
        else:
            if direction == "up" and self.level_manager.current_level == 1:
                print("These stairs don't go up - you're already on the first level!")
            else:
                print("You need to be standing on stairs to use them!")

    def check_stairs(self):
        """Check if player is on stairs and provide option to use them"""
        level_data = self.get_current_level_data()
        tile_value = level_data.dungeon_map.dungeon_map[self.player.y, self.player.x]
        
        if tile_value == level_data.dungeon_map.STAIRS_DOWN:
            next_level = self.level_manager.current_level + 1
            print(f"Stairs down! ({self.level_manager.current_level} -> {next_level})")
            print("Press 'PgDn' to descend.")
        elif tile_value == level_data.dungeon_map.STAIRS_UP:
            if self.level_manager.current_level > 1:
                prev_level = self.level_manager.current_level - 1
                print(f"Stairs up! ({self.level_manager.current_level} -> {prev_level})")
                print("Press 'PgUp' to ascend.")

    def check_collectibles(self):
        """Check if player collected any items"""
        level_data = self.get_current_level_data()
        
        for collectible in level_data.collectibles:
            if (not collectible.collected and 
                collectible.x == self.player.x and 
                collectible.y == self.player.y):
                collectible.collected = True
                
                if collectible.item_type == "treasure":
                    self.player.treasures_collected += 1
                    self.console_print(f"Treasure collected! Total: {self.player.treasures_collected}")
                    
                    # Check if all treasures in this level are collected
                    treasure_count = sum(1 for c in level_data.collectibles if c.item_type == "treasure")
                    remaining_treasures = sum(1 for c in level_data.collectibles 
                                            if c.item_type == "treasure" and not c.collected)
                    
                    if remaining_treasures == 0:
                        print(f"All treasures collected on level {self.level_manager.current_level}!")
                        
                elif collectible.item_type == "health_potion":
                    heal_amount = random.randint(20, 40)
                    actual_healed = self.player.heal(heal_amount)
                    if actual_healed > 0:
                        self.console_print(f"Health potion used! Healed {actual_healed} HP. Health: {self.player.health}/{self.player.max_health}")
                    else:
                        self.console_print("Health potion used but you're already at full health!")
    
    def update_monsters(self):
        """Update monster AI and handle combat"""
        if self.game_over:
            return
        
        level_data = self.get_current_level_data()
        player_room = level_data.dungeon_map.get_room_containing_position(self.player.x, self.player.y)
        
        for monster in level_data.monsters:
            if monster.is_dead:
                continue
                
            # Update monster AI
            monster.update_ai(self.player.x, self.player.y, player_room, level_data.dungeon_map)
            
            # Check for monster attacks on player
            hit, damage = monster.attack_player(self.player.x, self.player.y)
            if hit:
                self.player.take_damage(damage)
                self.console_print(f"{monster.monster_type.title()} attacks you for {damage} damage! Health: {self.player.health}")
                
                if not self.player.is_alive():
                    self.game_over = True
                    self.console_print("Game Over! You were defeated by monsters!")
        
        # Update player state
        self.player.update()
    
    def get_tile_color(self, tile_value: int) -> tuple:
        """Get color for different tile types"""
        if tile_value == self.dungeon_generator.WALL:
            return self.colors["wall"]
        elif tile_value == self.dungeon_generator.FLOOR:
            return self.colors["floor"]
        elif tile_value == self.dungeon_generator.DOOR:
            return self.colors["door"]
        else:
            return self.colors["background"]
    
    def render_minimap(self, start_x, start_y, map_size=100):
        """Render a minimap of the entire dungeon"""
        level_data = self.get_current_level_data()
        
        scale_x = map_size / self.map_width
        scale_y = map_size / self.map_height
        scale = min(scale_x, scale_y)
        
        mini_width = int(self.map_width * scale)
        mini_height = int(self.map_height * scale)
        
        # Draw minimap background
        minimap_rect = pygame.Rect(start_x, start_y, mini_width, mini_height)
        pygame.draw.rect(self.screen, (50, 50, 50), minimap_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), minimap_rect, 2)
        
        # Draw minimap tiles (only visited cells)
        for y in range(self.map_height):
            for x in range(self.map_width):
                if (x, y) in self.visited_cells:
                    tile_value = level_data.dungeon_map.dungeon_map[y, x]
                    tile_name = self.get_tile_name_from_value(tile_value)
                    if tile_name != "WALL":
                        mini_x = start_x + int(x * scale)
                        mini_y = start_y + int(y * scale)
                        mini_rect = pygame.Rect(mini_x, mini_y, max(1, int(scale)), max(1, int(scale)))
                        
                        if tile_name == "FLOOR":
                            pygame.draw.rect(self.screen, (200, 200, 200), mini_rect)
                        elif tile_name == "DOOR":
                            pygame.draw.rect(self.screen, (139, 69, 19), mini_rect)
                        elif tile_name == "STAIRS_DOWN":
                            pygame.draw.rect(self.screen, (0, 100, 200), mini_rect)
                        elif tile_name == "STAIRS_UP":
                            pygame.draw.rect(self.screen, (200, 100, 0), mini_rect)
        
        # Draw monsters on minimap (only if visible)
        visible_cells = level_data.dungeon_map.calculate_line_of_sight(
            self.player.x, self.player.y, sight_range=8
        )
        
        for monster in level_data.monsters:
            if not monster.is_dead and (monster.x, monster.y) in visible_cells:
                monster_mini_x = start_x + int(monster.x * scale)
                monster_mini_y = start_y + int(monster.y * scale)
                color = self.monster_colors.get(monster.monster_type, (255, 0, 255))
                pygame.draw.circle(self.screen, color, (monster_mini_x, monster_mini_y), max(1, int(scale)))
        
        # Draw player on minimap
        player_mini_x = start_x + int(self.player.x * scale)
        player_mini_y = start_y + int(self.player.y * scale)
        pygame.draw.circle(self.screen, (255, 0, 0), (player_mini_x, player_mini_y), max(2, int(scale)))
        
        # Draw collectibles on minimap (only if visited)
        for collectible in level_data.collectibles:
            if not collectible.collected and (collectible.x, collectible.y) in self.visited_cells:
                collectible_mini_x = start_x + int(collectible.x * scale)
                collectible_mini_y = start_y + int(collectible.y * scale)
                
                # Choose color based on item type
                if collectible.item_type == "health_potion":
                    color = (255, 20, 147)  # Deep Pink
                else:  # treasure
                    color = (255, 215, 0)   # Gold
                
                pygame.draw.circle(self.screen, color, (collectible_mini_x, collectible_mini_y), max(1, int(scale)))
    
    def render_health_bar(self, x, y, width=200, height=20):
        """Render player health bar"""
        # Background
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, self.colors["health_bg"], bg_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), bg_rect, 2)
        
        # Health bar
        health_percentage = self.player.health / self.player.max_health
        health_width = int(width * health_percentage)
        health_rect = pygame.Rect(x, y, health_width, height)
        pygame.draw.rect(self.screen, self.colors["health_bar"], health_rect)
        
        # Health text
        health_text = self.font.render(f"Health: {self.player.health}/{self.player.max_health}", True, (255, 255, 255))
        self.screen.blit(health_text, (x, y - 20))
    
    def draw_sight_rays(self, ray_paths):
        """Draw the line of sight rays as faint gray transparent lines"""
        if not ray_paths:
            return
            
        # Create a surface for drawing transparent lines
        ray_surface = pygame.Surface((self.screen_width, self.screen_height))
        ray_surface.set_alpha(30)  # Very transparent (0-255, lower = more transparent)
        ray_surface.fill((0, 0, 0))  # Fill with black (transparent background)
        ray_surface.set_colorkey((0, 0, 0))  # Make black transparent
        
        # Draw each ray path (show every 3rd ray to reduce visual clutter)
        for i, ray_path in enumerate(ray_paths):
            if i % 3 == 0 and len(ray_path) > 1:  # Only show every 3rd ray
                points = []
                for x, y in ray_path:
                    # Convert to screen coordinates (center of tile)
                    screen_x = x * self.tile_size + self.tile_size // 2
                    screen_y = y * self.tile_size + self.tile_size // 2
                    points.append((screen_x, screen_y))
                
                # Draw the ray as a series of connected lines
                if len(points) > 1:
                    pygame.draw.lines(ray_surface, (160, 160, 160), False, points, 1)
        
        # Blit the transparent ray surface onto the main screen
        self.screen.blit(ray_surface, (0, 0))
    
    def clear_fog_of_war(self):
        """Completely clear fog of war state"""
        self.visited_cells = set()
        self.last_seen = {}
        
        # Clear screen multiple times to ensure any lingering fog artifacts are gone
        for _ in range(2):
            self.screen.fill(self.colors["background"])
            pygame.display.flip()

    def draw_stairs_arrow(self, level_data):
        """Draw an arrow pointing towards the down stairs location"""
        # Find the down stairs position
        stairs_x, stairs_y = None, None
        for y in range(self.map_height):
            for x in range(self.map_width):
                tile = level_data.dungeon_map.dungeon_map[y, x]
                if tile == level_data.dungeon_map.STAIRS_DOWN:
                    stairs_x, stairs_y = x, y
                    break
            if stairs_x is not None:
                break
        
        if stairs_x is None:
            return  # No down stairs found
        
        # Calculate direction from player to stairs
        dx = stairs_x - self.player.x
        dy = stairs_y - self.player.y
        
        # Skip if player is on or very close to stairs
        if abs(dx) <= 1 and abs(dy) <= 1:
            return
        
        # Normalize the direction for the arrow
        import math
        distance = math.sqrt(dx*dx + dy*dy)
        if distance == 0:
            return
        
        # Calculate arrow position (top-right corner of screen)
        arrow_center_x = self.screen_width - 60
        arrow_center_y = 60
        
        # Calculate arrow direction (unit vector)
        unit_x = dx / distance
        unit_y = dy / distance
        
        # Arrow size
        arrow_length = 30
        arrow_width = 20
        
        # Calculate arrow tip
        tip_x = arrow_center_x + unit_x * arrow_length
        tip_y = arrow_center_y + unit_y * arrow_length
        
        # Calculate arrow base points (perpendicular to direction)
        base_x = arrow_center_x - unit_x * arrow_length * 0.5
        base_y = arrow_center_y - unit_y * arrow_length * 0.5
        
        # Calculate perpendicular vector for arrow width
        perp_x = -unit_y * arrow_width * 0.5
        perp_y = unit_x * arrow_width * 0.5
        
        # Arrow points
        points = [
            (tip_x, tip_y),  # Tip
            (base_x + perp_x, base_y + perp_y),  # Base left
            (base_x - perp_x, base_y - perp_y),  # Base right
        ]
        
        # Draw arrow background circle for visibility
        pygame.draw.circle(self.screen, (0, 0, 0),
                           (arrow_center_x, arrow_center_y), 35, 0)
        pygame.draw.circle(self.screen, (255, 255, 255),
                           (arrow_center_x, arrow_center_y), 35, 2)
        
        # Draw the arrow
        pygame.draw.polygon(self.screen, (255, 255, 0), points)
        pygame.draw.polygon(self.screen, (0, 0, 0), points, 2)
        
        # Add "DOWN" text below the arrow
        text_surface = self.font.render("DOWN", True, (255, 255, 255))
        text_rect = text_surface.get_rect(
            center=(arrow_center_x, arrow_center_y + 45))
        self.screen.blit(text_surface, text_rect)

    def render(self):
        """Render the game with fog of war"""
        self.screen.fill(self.colors["background"])
        
        level_data = self.get_current_level_data()
        
        # Calculate current line of sight and get ray paths for visualization
        result = level_data.dungeon_map.calculate_line_of_sight(
            self.player.x, self.player.y, sight_range=8, return_rays=True
        )
        visible_cells, ray_paths = result
        
        # Draw dungeon map with fog of war
        for y in range(self.map_height):
            for x in range(self.map_width):
                rect = pygame.Rect(
                    x * self.tile_size,
                    y * self.tile_size,
                    self.tile_size,
                    self.tile_size
                )
                
                if (x, y) in visible_cells:
                    # Currently visible - draw normally
                    tile_value = level_data.dungeon_map.dungeon_map[y, x]
                    tile_name = self.get_tile_name_from_value(tile_value)
                    color = self.get_tile_color_from_string(tile_name)
                    pygame.draw.rect(self.screen, color, rect)
                    
                    # Draw tile borders for walls
                    if tile_value == level_data.dungeon_map.WALL:
                        pygame.draw.rect(self.screen, self.colors["background"], rect, 1)
                    elif tile_value == level_data.dungeon_map.STAIRS_DOWN:
                        pygame.draw.rect(self.screen, (0, 0, 255), rect)
                        pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
                    elif tile_value == level_data.dungeon_map.STAIRS_UP:
                        pygame.draw.rect(self.screen, (255, 165, 0), rect)
                        pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
                        
                elif self.show_fog_of_war and (x, y) in self.visited_cells:
                    # Previously seen - draw with fog of war effect
                    if (x, y) in self.last_seen:
                        tile = self.last_seen[(x, y)]['tile']
                        if tile != "WALL":
                            color = self.get_tile_color_from_string(tile)
                            # Use darker but more distinct fog color (not just darkened)
                            fog_color = tuple(max(20, c // 4) for c in color)
                            # Add a slight blue tint to make it more distinct from walls
                            fog_color = (fog_color[0], fog_color[1], min(255, fog_color[2] + 30))
                            pygame.draw.rect(self.screen, fog_color, rect)
                # Unexplored cells remain black (background color)
        
        # Draw collectibles (only if visible or last seen)
        for collectible in level_data.collectibles:
            if not collectible.collected:
                collectible_pos = (collectible.x, collectible.y)
                
                if collectible_pos in visible_cells:
                    # Currently visible - draw normally
                    self.draw_collectible(collectible, normal=True)
                elif (self.show_fog_of_war and 
                      collectible_pos in self.visited_cells and 
                      collectible_pos in self.last_seen and
                      self.last_seen[collectible_pos].get('collectible') == collectible.item_type):
                    # Last seen - draw darkened (only if fog of war is enabled)
                    self.draw_collectible(collectible, normal=False)
        
        # Draw monsters (only if currently visible)
        for monster in level_data.monsters:
            if not monster.is_dead and (monster.x, monster.y) in visible_cells:
                monster_x = monster.x * self.tile_size
                monster_y = monster.y * self.tile_size
                
                # Use sprite if available, otherwise fallback to detailed drawing
                if self.sprites.get('monster') is not None:
                    self.screen.blit(self.sprites['monster'], (monster_x, monster_y))
                else:
                    # Enhanced monster sprites based on type
                    self.draw_monster_sprite(monster, monster_x, monster_y)
                
                # Draw aggression indicator
                if monster.aggressive:
                    indicator_rect = pygame.Rect(monster_x, monster_y, 4, 4)
                    pygame.draw.rect(self.screen, (255, 0, 0), indicator_rect)
                
                # Draw health bar for monsters
                if monster.hit_points < monster.max_hit_points:
                    health_width = int((self.tile_size - 4) * (monster.hit_points / monster.max_hit_points))
                    health_rect = pygame.Rect(
                        monster_x + 2, monster_y - 3,
                        health_width, 2
                    )
                    bg_rect = pygame.Rect(
                        monster_x + 2, monster_y - 3,
                        self.tile_size - 4, 2
                    )
                    pygame.draw.rect(self.screen, (100, 100, 100), bg_rect)
                    pygame.draw.rect(self.screen, (255, 0, 0), health_rect)
        
        # Draw player (always visible)
        if self.player.is_alive():
            player_x = self.player.x * self.tile_size
            player_y = self.player.y * self.tile_size
            
            # Use sprite if available, otherwise fallback to detailed drawing
            if self.sprites.get('player') is not None:
                self.screen.blit(self.sprites['player'], (player_x, player_y))
                
                # Draw border if waiting for direction input
                if self.waiting_for_direction:
                    pygame.draw.rect(self.screen, (255, 255, 0),
                                    (player_x, player_y, self.tile_size, 
                                     self.tile_size), 2)
            else:
                # Enhanced player sprite
                self.draw_player_sprite(player_x, player_y)
            
            # Draw attack cooldown indicator
            if self.player.attack_cooldown > 0:
                cooldown_rect = pygame.Rect(
                    player_x + self.tile_size - 4, player_y,
                    3, 3
                )
                pygame.draw.rect(self.screen, (255, 165, 0), cooldown_rect)
        
        # Draw line of sight rays (faint gray transparent lines)
        self.draw_sight_rays(ray_paths)
        
        # Draw direction arrow pointing to stairs down
        self.draw_stairs_arrow(level_data)
        
        # Draw UI
        self.render_ui(level_data)
        
        pygame.display.flip()
    
    def get_tile_color_from_string(self, tile_name: str) -> tuple:
        """Get color for tile by string name"""
        if tile_name == "WALL":
            return self.colors["wall"]
        elif tile_name == "FLOOR":
            return self.colors["floor"]
        elif tile_name == "DOOR":
            return self.colors["door"]
        elif tile_name in ["STAIRS_DOWN", "STAIRS_UP"]:
            return self.colors["floor"]  # Base color, special rendering handled elsewhere
        else:
            return self.colors["background"]
    
    def draw_collectible(self, collectible, normal=True):
        """Draw a collectible item with enhanced sprites"""
        self.draw_collectible_sprite(collectible, normal)
    
    def draw_collectible_sprite(self, collectible, normal=True):
        """Draw enhanced collectible sprites"""
        x = collectible.x * self.tile_size
        y = collectible.y * self.tile_size
        center_x = x + self.tile_size // 2
        center_y = y + self.tile_size // 2
        
        if collectible.item_type == "health_potion":
            # Draw a potion bottle shape
            if normal:
                base_color = self.colors["health_potion"]
                border_color = (255, 255, 255)
            else:
                base_color = tuple(c // 3 for c in self.colors["health_potion"])
                border_color = (85, 85, 85)
            
            # Bottle body (rectangle)
            bottle_rect = pygame.Rect(center_x - 6, center_y - 4, 12, 12)
            pygame.draw.rect(self.screen, base_color, bottle_rect)
            pygame.draw.rect(self.screen, (255, 255, 255) if normal else (85, 85, 85), bottle_rect, 1)
            
            # Bottle neck (smaller rectangle)
            neck_rect = pygame.Rect(center_x - 3, center_y - 8, 6, 4)
            pygame.draw.rect(self.screen, base_color, neck_rect)
            pygame.draw.rect(self.screen, (255, 255, 255) if normal else (85, 85, 85), neck_rect, 1)
            
            # Cork (small circle)
            cork_color = (139, 69, 19) if normal else tuple(c // 3 for c in (139, 69, 19))
            pygame.draw.circle(self.screen, cork_color, (center_x, center_y - 9), 2)
            
            # Liquid bubble effect
            if normal:
                pygame.draw.circle(self.screen, (255, 255, 255), (center_x - 2, center_y - 1), 1)
                
        else:  # treasure
            # Draw a treasure chest or coin
            base_color = self.colors["treasure"] if normal else tuple(c // 3 for c in self.colors["treasure"])
            
            # Coin shape (circle with inner details)
            pygame.draw.circle(self.screen, base_color, (center_x, center_y), 8)
            pygame.draw.circle(self.screen, (255, 255, 255) if normal else (85, 85, 85), (center_x, center_y), 8, 2)
            
            # Inner circle for coin detail
            inner_color = tuple(min(255, c + 40) for c in base_color) if normal else base_color
            pygame.draw.circle(self.screen, inner_color, (center_x, center_y), 5)
            pygame.draw.circle(self.screen, base_color, (center_x, center_y), 5, 1)
            
            # $ symbol or gem effect
            if normal:
                # Small highlight to make it sparkle
                pygame.draw.circle(self.screen, (255, 255, 255), (center_x - 2, center_y - 2), 1)

    def draw_monster_sprite(self, monster, x, y):
        """Draw enhanced monster sprites based on type"""
        center_x = x + self.tile_size // 2
        center_y = y + self.tile_size // 2
        base_color = self.monster_colors.get(monster.monster_type, (255, 0, 255))
        
        if monster.monster_type == "goblin":
            # Small green humanoid with pointed ears
            # Body (oval)
            body_rect = pygame.Rect(center_x - 6, center_y - 2, 12, 10)
            pygame.draw.ellipse(self.screen, base_color, body_rect)
            
            # Head (circle)
            pygame.draw.circle(self.screen, base_color, (center_x, center_y - 6), 5)
            
            # Ears (triangles)
            ear_points_left = [(center_x - 7, center_y - 6), (center_x - 4, center_y - 9), (center_x - 4, center_y - 3)]
            ear_points_right = [(center_x + 7, center_y - 6), (center_x + 4, center_y - 9), (center_x + 4, center_y - 3)]
            pygame.draw.polygon(self.screen, base_color, ear_points_left)
            pygame.draw.polygon(self.screen, base_color, ear_points_right)
            
            # Eyes (red dots)
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x - 2, center_y - 6), 1)
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x + 2, center_y - 6), 1)
            
        elif monster.monster_type == "orc":
            # Larger, bulkier humanoid
            # Body (larger rectangle)
            body_rect = pygame.Rect(center_x - 7, center_y - 3, 14, 12)
            pygame.draw.rect(self.screen, base_color, body_rect)
            
            # Head (larger circle)
            pygame.draw.circle(self.screen, base_color, (center_x, center_y - 7), 6)
            
            # Tusks (white triangles)
            tusk_left = [(center_x - 3, center_y - 4), (center_x - 2, center_y - 7), (center_x - 1, center_y - 4)]
            tusk_right = [(center_x + 3, center_y - 4), (center_x + 2, center_y - 7), (center_x + 1, center_y - 4)]
            pygame.draw.polygon(self.screen, (255, 255, 255), tusk_left)
            pygame.draw.polygon(self.screen, (255, 255, 255), tusk_right)
            
            # Eyes (red dots)
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x - 2, center_y - 7), 1)
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x + 2, center_y - 7), 1)
            
        elif monster.monster_type == "skeleton":
            # Bone-white skeletal figure
            bone_color = (240, 240, 220)
            
            # Skull (circle)
            pygame.draw.circle(self.screen, bone_color, (center_x, center_y - 6), 5)
            pygame.draw.circle(self.screen, (0, 0, 0), (center_x, center_y - 6), 5, 1)
            
            # Eye sockets (black circles)
            pygame.draw.circle(self.screen, (0, 0, 0), (center_x - 2, center_y - 6), 1)
            pygame.draw.circle(self.screen, (0, 0, 0), (center_x + 2, center_y - 6), 1)
            
            # Rib cage (lines)
            for i in range(3):
                y_pos = center_y - 2 + i * 2
                pygame.draw.line(self.screen, bone_color, (center_x - 4, y_pos), (center_x + 4, y_pos), 1)
            
            # Arms (lines)
            pygame.draw.line(self.screen, bone_color, (center_x - 4, center_y - 2), (center_x - 7, center_y + 2), 2)
            pygame.draw.line(self.screen, bone_color, (center_x + 4, center_y - 2), (center_x + 7, center_y + 2), 2)
            
            # Legs (lines)
            pygame.draw.line(self.screen, bone_color, (center_x - 2, center_y + 4), (center_x - 4, center_y + 8), 2)
            pygame.draw.line(self.screen, bone_color, (center_x + 2, center_y + 4), (center_x + 4, center_y + 8), 2)
            
        elif monster.monster_type == "spider":
            # Spider with 8 legs
            # Body (oval)
            body_rect = pygame.Rect(center_x - 4, center_y - 2, 8, 6)
            pygame.draw.ellipse(self.screen, base_color, body_rect)
            
            # Head (smaller circle)
            pygame.draw.circle(self.screen, base_color, (center_x, center_y - 4), 3)
            
            # 8 legs (4 on each side)
            leg_color = tuple(max(0, c - 40) for c in base_color)
            for i in range(4):
                # Left side legs
                start_x = center_x - 4
                start_y = center_y - 1 + i
                end_x = center_x - 8
                end_y = center_y - 2 + i * 1.5
                pygame.draw.line(self.screen, leg_color, (start_x, start_y), (end_x, end_y), 1)
                
                # Right side legs
                start_x = center_x + 4
                end_x = center_x + 8
                pygame.draw.line(self.screen, leg_color, (start_x, start_y), (end_x, end_y), 1)
            
            # Eyes (multiple red dots)
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x - 1, center_y - 4), 1)
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x + 1, center_y - 4), 1)
            pygame.draw.circle(self.screen, (150, 0, 0), (center_x - 2, center_y - 3), 1)
            pygame.draw.circle(self.screen, (150, 0, 0), (center_x + 2, center_y - 3), 1)
        
        # Draw black border around monster
        pygame.draw.rect(self.screen, (0, 0, 0), (x + 1, y + 1, self.tile_size - 2, self.tile_size - 2), 1)

    def draw_player_sprite(self, x, y):
        """Draw enhanced player sprite"""
        center_x = x + self.tile_size // 2
        center_y = y + self.tile_size // 2
        
        # Body (armor - rectangle)
        armor_color = self.colors["player"]
        body_rect = pygame.Rect(center_x - 5, center_y - 2, 10, 10)
        pygame.draw.rect(self.screen, armor_color, body_rect)
        
        # Head (circle)
        skin_color = (255, 220, 177)  # Flesh tone
        pygame.draw.circle(self.screen, skin_color, (center_x, center_y - 6), 4)
        
        # Helmet (partial circle on top)
        helmet_color = tuple(max(0, c - 30) for c in armor_color)
        helmet_rect = pygame.Rect(center_x - 4, center_y - 10, 8, 6)
        pygame.draw.ellipse(self.screen, helmet_color, helmet_rect)
        
        # Shield (left side)
        shield_color = (150, 150, 150)
        shield_rect = pygame.Rect(center_x - 8, center_y - 1, 3, 6)
        pygame.draw.rect(self.screen, shield_color, shield_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), shield_rect, 1)
        
        # Sword (right side)
        sword_color = (192, 192, 192)  # Silver
        sword_handle = pygame.Rect(center_x + 6, center_y + 1, 2, 4)
        sword_blade = pygame.Rect(center_x + 6, center_y - 5, 2, 6)
        pygame.draw.rect(self.screen, (139, 69, 19), sword_handle)  # Brown handle
        pygame.draw.rect(self.screen, sword_color, sword_blade)
        
        # Eyes
        pygame.draw.circle(self.screen, (0, 0, 0), (center_x - 1, center_y - 6), 1)
        pygame.draw.circle(self.screen, (0, 0, 0), (center_x + 1, center_y - 6), 1)
        
        # Change border color if waiting for direction input
        border_color = (255, 255, 0) if self.waiting_for_direction else self.colors["player_border"]
        pygame.draw.rect(self.screen, border_color, (x + 1, y + 1, self.tile_size - 2, self.tile_size - 2), 2)

    def render_ui(self, level_data):
        """Render the user interface with prominent health/stats in upper left and console at bottom"""
        # === UPPER LEFT: Health and Key Stats ===
        # Health bar (larger and more prominent)
        health_x, health_y = 10, 10
        health_width, health_height = 250, 25
        
        # Health background
        health_bg = pygame.Rect(health_x, health_y, health_width, health_height)
        pygame.draw.rect(self.screen, (50, 50, 50), health_bg)
        pygame.draw.rect(self.screen, (255, 255, 255), health_bg, 2)
        
        # Health bar fill
        health_percentage = self.player.health / self.player.max_health
        health_fill_width = int(health_width * health_percentage)
        health_fill = pygame.Rect(health_x, health_y, health_fill_width, health_height)
        
        # Color based on health level
        if health_percentage > 0.6:
            health_color = (0, 255, 0)  # Green
        elif health_percentage > 0.3:
            health_color = (255, 255, 0)  # Yellow
        else:
            health_color = (255, 0, 0)  # Red
            
        pygame.draw.rect(self.screen, health_color, health_fill)
        
        # Health text (centered on bar)
        health_text = f"Health: {self.player.health}/{self.player.max_health}"
        health_surface = self.font.render(health_text, True, (0, 0, 0))
        text_rect = health_surface.get_rect(center=(health_x + health_width//2, health_y + health_height//2))
        self.screen.blit(health_surface, text_rect)
        
        # Key stats below health bar
        stats_y = health_y + health_height + 15
        key_stats = [
            f"Level: {self.level_manager.current_level}",
            f"Steps: {self.player.steps_taken}",
            f"Treasures: {self.player.treasures_collected}",
        ]
        
        for i, stat in enumerate(key_stats):
            stat_surface = self.font.render(stat, True, (255, 255, 255))
            self.screen.blit(stat_surface, (health_x, stats_y + i * 20))
        
        # === BOTTOM CENTER: Console Box ===
        self.render_console()
        
        # === UPPER RIGHT: Title ===
        title_color = (255, 255, 255) if not self.game_over else ((0, 255, 0) if self.victory else (255, 0, 0))
        if self.game_over:
            title_text = "VICTORY!" if self.victory else "GAME OVER!"
        else:
            title_text = f"Dungeon Explorer - Level {self.level_manager.current_level}"
        
        title_surface = self.title_font.render(title_text, True, title_color)
        title_rect = title_surface.get_rect(topright=(self.screen_width - 10, 10))
        self.screen.blit(title_surface, title_rect)
        
        # === LOWER RIGHT: Minimap ===
        minimap_x = self.screen_width - 120
        minimap_y = self.screen_height - 120
        self.render_minimap(minimap_x, minimap_y, map_size=100)
        
        # === BOTTOM LEFT: Controls ===
        controls_y = self.screen_height - 120
        controls = [
            "Arrows: Move/Attack",
            "PgDn: Down Stairs",
            "PgUp: Up Stairs",
            "R: New Game",
            "Ctrl+S: Save",
            "G: Toggle Fog"
        ]
        
        for i, control in enumerate(controls):
            color = (180, 180, 180)
            text_surface = self.font.render(control, True, color)
            self.screen.blit(text_surface, (10, controls_y + i * 18))

    def render_console(self):
        """Render console messages at bottom center"""
        if not self.console_buffer:
            return
            
        # Console box dimensions
        console_width = 400
        console_height = 120
        console_x = (self.screen_width - console_width) // 2
        console_y = self.screen_height - console_height - 10
        
        # Console background
        console_rect = pygame.Rect(console_x, console_y, console_width, console_height)
        pygame.draw.rect(self.screen, (20, 20, 20), console_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), console_rect, 2)
        
        # Console title
        title_surface = self.font.render("Console", True, (255, 255, 255))
        self.screen.blit(title_surface, (console_x + 5, console_y + 5))
        
        # Console messages
        message_y = console_y + 25
        for i, message in enumerate(self.console_buffer[-self.max_console_lines:]):
            # Truncate long messages
            if len(message) > 50:
                message = message[:47] + "..."
            
            message_surface = self.font.render(message, True, (200, 200, 200))
            self.screen.blit(message_surface, (console_x + 5, message_y + i * 18))
    
    def run(self):
        """Main game loop"""
        print("Starting Multi-Level Dungeon Explorer!")
        print("Controls:")
        print("  Arrow Keys - Move player (attack by moving into monsters)")
        print("  PgDn - Go down stairs (when standing on down stairs)")
        print("  PgUp - Go up stairs (when standing on up stairs)")
        print("  R - Generate new game")
        print("  Ctrl+S - Save game")
        print("  T - Change visual theme")
        print("  G - Toggle fog of war")
        print("  ESC - Quit game")
        print("Command Line:")
        print("  --load <filename> - Load a saved game")
        
        level_data = self.get_current_level_data()
        treasure_count = sum(1 for c in level_data.collectibles if c.item_type == "treasure")
        potion_count = sum(1 for c in level_data.collectibles if c.item_type == "health_potion")
        
        print(f"Fight monsters and explore multiple levels of the dungeon!")
        print(f"Level 1 has {treasure_count} treasures and {potion_count} health potions!")
        print(f"Level 1 has {len(level_data.monsters)} monsters")
        print("Gameplay Features:")
        print("  - Multi-level dungeons with stairs for navigation")
        print("  - Line of sight: only see what's in your field of view")
        print("  - Fog of war: previously seen areas are darkened")
        print("  - Doors block line of sight")
        print("  - Each level has its own monsters, treasures, and layout")
        print("Combat Info:")
        print("  - You start with 100 HP, monsters have 25 HP each")
        print("  - Player attacks: 80% hit chance, 12-20 damage")
        print("  - Monster attacks: 70% hit chance, 8-15 damage (cardinal only)")
        print("  - Health potions heal 20-40 HP")
        print("  - Attack by moving into monsters with arrow keys")
        
        while self.running:
            self.handle_events()
            self.handle_continuous_movement()
            self.update_monsters()
            self.render()
            self.clock.tick(60)  # 60 FPS
        
        pygame.quit()
        if self.victory:
            print(f"Victory! You explored the dungeon in {self.player.steps_taken} steps!")
        elif not self.player.is_alive():
            print(f"Game Over! You survived {self.player.steps_taken} steps and collected {self.player.treasures_collected} treasures.")
        else:
            print(f"Game ended! Final score: {self.player.treasures_collected} treasures in {self.player.steps_taken} steps")
        sys.exit()


def main():
    """Main function to start the monster game"""
    parser = argparse.ArgumentParser(description='Dungeon Explorer Game')
    parser.add_argument('--load', type=str, help='Load a saved game file')
    
    args = parser.parse_args()
    
    game = MonsterDungeonGame()
    
    if args.load:
        # Try to load the specified save file
        if game.load_game(args.load):
            print("Game loaded successfully!")
        else:
            print("Failed to load game, starting new game...")
            game.initialize_first_level()
    else:
        # Start new game normally
        pass  # initialization already done in __init__
    
    game.run()


if __name__ == "__main__":
    main()
