import random
import numpy as np
from typing import Tuple, List, Optional


class Monster:
    """Represents a monster in the dungeon"""
    def __init__(self, x: int, y: int, room: 'Room', monster_type: str = "goblin"):
        self.x = x
        self.y = y
        self.start_room = room  # The room where the monster spawned
        self.monster_type = monster_type
        self.target_x = x
        self.target_y = y
        self.move_cooldown = 0
        self.aggressive = False
        self.last_player_room = None
        self.hit_points = 25
        self.max_hit_points = 25
        self.attack_cooldown = 0
        self.is_dead = False
    
    def is_in_room(self, room: 'Room') -> bool:
        """Check if monster is currently in the given room"""
        if room is None:
            return False
        return (room.x <= self.x < room.x + room.width and
                room.y <= self.y < room.y + room.height)
    
    def take_damage(self, damage: int) -> bool:
        """Take damage and return True if monster dies"""
        if self.is_dead:
            return True
        
        self.hit_points = max(0, self.hit_points - damage)
        if self.hit_points <= 0:
            self.is_dead = True
            return True
        return False
    
    def can_attack(self) -> bool:
        """Check if monster can attack (not on cooldown)"""
        return self.attack_cooldown <= 0 and not self.is_dead
    
    def attack_player(self, player_x: int, player_y: int) -> tuple:
        """Attempt to attack player if adjacent in cardinal directions only. Returns (hit, damage)"""
        if self.is_dead or not self.can_attack():
            return (False, 0)
        
        # Check if player is adjacent in cardinal directions only (no diagonals)
        dx = self.x - player_x
        dy = self.y - player_y
        
        # Adjacent means exactly 1 cell away in cardinal directions only
        # (up, down, left, right) - no diagonals
        is_adjacent_cardinal = ((abs(dx) == 1 and dy == 0) or 
                               (dx == 0 and abs(dy) == 1))
        
        if is_adjacent_cardinal:
            self.attack_cooldown = 30  # 30 frame cooldown
            # 70% hit chance for monsters
            if random.random() < 0.7:
                damage = random.randint(8, 15)  # 8-15 damage
                return (True, damage)
            else:
                return (False, 0)  # Miss
        
        return (False, 0)
    
    def update_ai(self, player_x: int, player_y: int, player_room: Optional['Room'], dungeon_map):
        """Update monster AI behavior"""
        if self.is_dead:
            return
        
        # Update cooldowns
        self.move_cooldown = max(0, self.move_cooldown - 1)
        self.attack_cooldown = max(0, self.attack_cooldown - 1)
        
        if self.move_cooldown > 0:
            return
        
        # Check if monster should flee (low health)
        should_flee = self.hit_points <= (self.max_hit_points * 0.3)  # Flee when at 30% health or less
        
        # Check if monster is in its starting room (with None check)
        monster_in_start_room = self.start_room and self.is_in_room(self.start_room)
        
        if should_flee:
            # Flee from player
            self._flee_from_target(player_x, player_y, dungeon_map)
        elif player_room and self.start_room and player_room == self.start_room and monster_in_start_room:
            # If player is in the same room as the monster, become aggressive
            self.aggressive = True
            self.last_player_room = player_room
            self._move_towards_target(player_x, player_y, dungeon_map)
        elif self.aggressive and player_room != self.last_player_room:
            # Player left the room, become less aggressive
            self.aggressive = False
            self._random_movement(dungeon_map, player_x, player_y)
        elif self.aggressive:
            # Continue being aggressive if still in same room situation
            self._move_towards_target(player_x, player_y, dungeon_map)
        else:
            # Random movement, preferring to stay in starting room
            self._random_movement(dungeon_map, player_x, player_y)
        
        self.move_cooldown = random.randint(8, 15)  # Move every 8-15 frames
    
    def _move_towards_target(self, target_x: int, target_y: int, dungeon_map):
        """Move towards a target (aggressive behavior)"""
        dx = 0
        dy = 0
        
        if target_x > self.x:
            dx = 1
        elif target_x < self.x:
            dx = -1
        
        if target_y > self.y:
            dy = 1
        elif target_y < self.y:
            dy = -1
        
        # Try to move, but don't overlap with player
        new_x = self.x + dx
        new_y = self.y + dy
        
        # Don't move into player position
        if new_x == target_x and new_y == target_y:
            return
        
        if self._can_move_to(new_x, new_y, dungeon_map):
            self.x = new_x
            self.y = new_y
    
    def _can_move_to(self, x: int, y: int, dungeon_map) -> bool:
        """Check if monster can move to a position"""
        return dungeon_map.is_walkable(x, y)
    
    def _flee_from_target(self, target_x: int, target_y: int, dungeon_map):
        """Move away from a target (fleeing behavior)"""
        dx = 0
        dy = 0
        
        # Move in opposite direction from target
        if target_x > self.x:
            dx = -1
        elif target_x < self.x:
            dx = 1
        
        if target_y > self.y:
            dy = -1
        elif target_y < self.y:
            dy = 1
        
        # Try to move away
        new_x = self.x + dx
        new_y = self.y + dy
        
        if self._can_move_to(new_x, new_y, dungeon_map):
            self.x = new_x
            self.y = new_y
        else:
            # If can't flee in preferred direction, try random movement
            self._random_movement(dungeon_map, target_x, target_y)
    
    def _random_movement(self, dungeon_map, player_x: int, player_y: int):
        """Random movement, preferring to stay in starting room"""
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            new_x = self.x + dx
            new_y = self.y + dy
            
            # Don't move into player position
            if new_x == player_x and new_y == player_y:
                continue
            
            if self._can_move_to(new_x, new_y, dungeon_map):
                # Prefer to stay in starting room if possible (but handle None room)
                if self.start_room:
                    new_room_contains = (self.start_room.x <= new_x < self.start_room.x + self.start_room.width and
                                       self.start_room.y <= new_y < self.start_room.y + self.start_room.height)
                    current_room_contains = self.is_in_room(self.start_room)
                    
                    # If we're in our room and the new position is also in our room, move there
                    # If we're outside our room, try to get back in
                    if new_room_contains or not current_room_contains:
                        self.x = new_x
                        self.y = new_y
                        break
                else:
                    # No start room, just move to any valid position
                    self.x = new_x
                    self.y = new_y
                    break


class Room:
    """Represents a room in the dungeon"""
    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.connections: List['Room'] = []
    
    def center(self) -> Tuple[int, int]:
        """Get the center coordinates of the room"""
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    def add_connection(self, other_room: 'Room'):
        """Add a connection to another room"""
        if other_room not in self.connections:
            self.connections.append(other_room)
            other_room.connections.append(self)
    
    def contains_position(self, x: int, y: int) -> bool:
        """Check if the given position is inside this room"""
        return (self.x <= x < self.x + self.width and 
                self.y <= y < self.y + self.height)


class DungeonGenerator:
    """Generates procedural dungeons with rooms and corridors"""
    
    # Tile types
    WALL = 0
    FLOOR = 1
    DOOR = 2
    STAIRS_DOWN = 3
    STAIRS_UP = 4
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.rooms: List[Room] = []
        self.dungeon_map = np.zeros((height, width), dtype=int)
        self.doors = []  # List of door positions (x, y)
        self.stairs_down = None  # Position of down stairs
        self.stairs_up = None    # Position of up stairs
    
    def generate_dungeon(self, max_rooms: int = 15, min_room_size: int = 6, 
                        max_room_size: int = 12, level: int = 0, 
                        has_up_stairs: bool = False) -> np.ndarray:
        """Generate a complete dungeon with rooms, corridors, and stairs"""
        # Reset the dungeon
        self.dungeon_map.fill(self.WALL)
        self.rooms.clear()
        self.doors.clear()
        self.stairs_down = None
        self.stairs_up = None
        
        # Try to place rooms
        for _ in range(max_rooms * 3):  # Try 3 times as many attempts
            if len(self.rooms) >= max_rooms:
                break
            self._try_place_room(min_room_size, max_room_size)
        
        # Connect all rooms with corridors
        self._connect_rooms()
        
        # Place doors at corridor ends
        self._place_doors()
        
        # Place stairs
        self._place_stairs(level, has_up_stairs)
        
        return self.dungeon_map
    
    def _try_place_room(self, min_size: int, max_size: int):
        """Try to place a single room"""
        width = random.randint(min_size, max_size)
        height = random.randint(min_size, max_size)
        
        # Try to find a valid position
        for _ in range(50):  # 50 attempts to place this room
            x = random.randint(1, self.width - width - 1)
            y = random.randint(1, self.height - height - 1)
            
            # Check if room overlaps with existing rooms (with buffer)
            if self._room_overlaps(x, y, width, height):
                continue
            
            # Place the room
            room = Room(x, y, width, height)
            self._carve_room(room)
            self.rooms.append(room)
            break
    
    def _room_overlaps(self, x: int, y: int, width: int, height: int, buffer: int = 2) -> bool:
        """Check if a room would overlap with existing rooms"""
        for room in self.rooms:
            if not (x + width + buffer <= room.x or 
                   x >= room.x + room.width + buffer or
                   y + height + buffer <= room.y or 
                   y >= room.y + room.height + buffer):
                return True
        return False
    
    def _carve_room(self, room: Room):
        """Carve out a room in the dungeon"""
        for y in range(room.y, room.y + room.height):
            for x in range(room.x, room.x + room.width):
                self.dungeon_map[y, x] = self.FLOOR
    
    def _connect_rooms(self):
        """Connect all rooms with corridors"""
        if len(self.rooms) < 2:
            return
        
        # Connect each room to the next one
        for i in range(len(self.rooms) - 1):
            room1 = self.rooms[i]
            room2 = self.rooms[i + 1]
            self._create_corridor(room1, room2)
        
        # Optionally add some extra connections for more interesting layouts
        for _ in range(min(3, len(self.rooms) // 3)):
            room1 = random.choice(self.rooms)
            room2 = random.choice(self.rooms)
            if room1 != room2:
                self._create_corridor(room1, room2)
    
    def _create_corridor(self, room1: Room, room2: Room):
        """Create a corridor between two rooms"""
        x1, y1 = room1.center()
        x2, y2 = room2.center()
        
        # Create L-shaped corridor
        if random.choice([True, False]):
            # Horizontal first, then vertical
            self._carve_horizontal_corridor(x1, x2, y1)
            self._carve_vertical_corridor(y1, y2, x2)
        else:
            # Vertical first, then horizontal
            self._carve_vertical_corridor(y1, y2, x1)
            self._carve_horizontal_corridor(x1, x2, y2)
        
        # Mark rooms as connected
        room1.add_connection(room2)
    
    def _carve_horizontal_corridor(self, x1: int, x2: int, y: int):
        """Carve a horizontal corridor"""
        start_x = min(x1, x2)
        end_x = max(x1, x2)
        for x in range(start_x, end_x + 1):
            if 0 <= x < self.width and 0 <= y < self.height:
                if self.dungeon_map[y, x] == self.WALL:
                    self.dungeon_map[y, x] = self.FLOOR
    
    def _carve_vertical_corridor(self, y1: int, y2: int, x: int):
        """Carve a vertical corridor"""
        start_y = min(y1, y2)
        end_y = max(y1, y2)
        for y in range(start_y, end_y + 1):
            if 0 <= x < self.width and 0 <= y < self.height:
                if self.dungeon_map[y, x] == self.WALL:
                    self.dungeon_map[y, x] = self.FLOOR
    
    def _place_doors(self):
        """Place doors at corridor ends before entering rooms"""
        for room in self.rooms:
            # Check all positions around the room perimeter
            for x in range(room.x - 1, room.x + room.width + 1):
                for y in range(room.y - 1, room.y + room.height + 1):
                    if (0 <= x < self.width and 0 <= y < self.height and
                        self.dungeon_map[y, x] == self.FLOOR):
                        
                        # Check if this is a corridor position adjacent to room
                        if self._is_corridor_entrance(x, y, room):
                            self.dungeon_map[y, x] = self.DOOR
                            self.doors.append((x, y))
    
    def _is_corridor_entrance(self, x: int, y: int, room: Room) -> bool:
        """Check if position is a corridor entrance to a room"""
        # Must be adjacent to room but not inside it
        adjacent_to_room = False
        inside_room = (room.x <= x < room.x + room.width and 
                      room.y <= y < room.y + room.height)
        
        if inside_room:
            return False
            
        # Check if adjacent to room
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            adj_x, adj_y = x + dx, y + dy
            if (room.x <= adj_x < room.x + room.width and 
                room.y <= adj_y < room.y + room.height):
                adjacent_to_room = True
                break
        
        if not adjacent_to_room:
            return False
            
        # Check if it's part of a corridor (has corridor neighbors)
        corridor_neighbors = 0
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if (0 <= nx < self.width and 0 <= ny < self.height):
                if (self.dungeon_map[ny, nx] == self.FLOOR and 
                    not self._is_inside_any_room(nx, ny)):
                    corridor_neighbors += 1
        
        return corridor_neighbors > 0
    
    def _is_inside_any_room(self, x: int, y: int) -> bool:
        """Check if position is inside any room"""
        for room in self.rooms:
            if (room.x <= x < room.x + room.width and 
                room.y <= y < room.y + room.height):
                return True
        return False
    
    def _place_stairs(self, level: int, has_up_stairs: bool):
        """Place stairs in the dungeon"""
        # Always place down stairs (except maybe on final levels in future)
        if len(self.rooms) > 0:
            # Place down stairs in a random room
            down_room = random.choice(self.rooms)
            self.stairs_down = self._get_random_room_position(down_room)
            if self.stairs_down:
                x, y = self.stairs_down
                self.dungeon_map[y, x] = self.STAIRS_DOWN
        
        # Place up stairs if this isn't the first level
        if has_up_stairs and len(self.rooms) > 1:
            # Place up stairs in a different room from down stairs
            available_rooms = [r for r in self.rooms if r != 
                             self.get_room_containing_position(*self.stairs_down)]
            if available_rooms:
                up_room = random.choice(available_rooms)
                self.stairs_up = self._get_random_room_position(up_room)
                if self.stairs_up:
                    x, y = self.stairs_up
                    self.dungeon_map[y, x] = self.STAIRS_UP
    
    def _get_random_room_position(self, room: Room) -> Optional[Tuple[int, int]]:
        """Get a random floor position within a room"""
        for _ in range(20):  # Try up to 20 times
            x = random.randint(room.x + 1, room.x + room.width - 2)
            y = random.randint(room.y + 1, room.y + room.height - 2)
            if self.dungeon_map[y, x] == self.FLOOR:
                return (x, y)
        return None
    
    def get_random_floor_position(self) -> Tuple[int, int]:
        """Get a random floor position in the dungeon"""
        floor_positions = []
        for y in range(self.height):
            for x in range(self.width):
                if self.dungeon_map[y, x] == self.FLOOR:
                    floor_positions.append((x, y))
        
        if floor_positions:
            return random.choice(floor_positions)
        else:
            # Fallback: return center of first room if available
            if self.rooms:
                return self.rooms[0].center()
            else:
                return (self.width // 2, self.height // 2)
    
    def is_walkable(self, x: int, y: int) -> bool:
        """Check if a position is walkable"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.dungeon_map[y, x] in [self.FLOOR, self.DOOR, 
                                            self.STAIRS_DOWN, self.STAIRS_UP]
        return False
    
    def blocks_line_of_sight(self, x: int, y: int) -> bool:
        """Check if a position blocks line of sight"""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return True
        return self.dungeon_map[y, x] in [self.WALL, self.DOOR]
    
    def calculate_line_of_sight(self, player_x: int, player_y: int, 
                               sight_range: int = 8, return_rays: bool = False) -> set:
        """Calculate all positions visible from player position using comprehensive grid checking"""
        visible_positions = set()
        visible_positions.add((player_x, player_y))
        ray_paths = []
        
        # Check every cell within the sight range
        for dy in range(-sight_range, sight_range + 1):
            for dx in range(-sight_range, sight_range + 1):
                target_x = player_x + dx
                target_y = player_y + dy
                
                # Skip the player's position (already added)
                if dx == 0 and dy == 0:
                    continue
                
                # Check if within circular sight range
                distance = (dx * dx + dy * dy) ** 0.5
                if distance <= sight_range:
                    # Cast a ray to this specific cell
                    ray_points = self._bresenham_line(player_x, player_y, target_x, target_y)
                    
                    # Check if we can see this cell (ray doesn't hit a blocking tile before reaching it)
                    can_see = False
                    for i, (x, y) in enumerate(ray_points):
                        if 0 <= x < self.width and 0 <= y < self.height:
                            if x == target_x and y == target_y:
                                # We reached the target cell
                                visible_positions.add((x, y))
                                can_see = True
                                break
                            elif self.blocks_line_of_sight(x, y) and (x != player_x or y != player_y):
                                # Hit a blocking tile before reaching target
                                break
                            else:
                                # This cell is visible along the path
                                visible_positions.add((x, y))
                    
                    # Store the ray path if requested and if we can see the target
                    if return_rays and can_see:
                        ray_paths.append(ray_points)
        
        if return_rays:
            return visible_positions, ray_paths
        return visible_positions
    
    def _bresenham_line(self, x0: int, y0: int, x1: int, y1: int) -> list:
        """Bresenham's line algorithm that stops at sight-blocking tiles"""
        points = []
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        
        x, y = x0, y0
        
        while True:
            if 0 <= x < self.width and 0 <= y < self.height:
                points.append((x, y))
                
                # Stop if we hit a sight-blocking tile
                if self.blocks_line_of_sight(x, y) and (x != x0 or y != y0):
                    break
            else:
                break  # Out of bounds
                
            if x == x1 and y == y1:
                break
                
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
        
        return points
    
    def get_room_containing_position(self, x: int, y: int) -> Optional[Room]:
        """Get the room that contains the given position"""
        for room in self.rooms:
            if (room.x <= x < room.x + room.width and 
                room.y <= y < room.y + room.height):
                return room
        return None
    
    def spawn_monsters(self, monster_density: float = 0.5, player_pos: Tuple[int, int] = None) -> List[Monster]:
        """Spawn monsters in rooms (at most one per room, excluding player's starting room)"""
        monsters = []
        
        # Find the room containing the player if player position is provided
        player_room = None
        if player_pos:
            player_room = self.get_room_containing_position(player_pos[0], player_pos[1])
        
        for room in self.rooms:
            # Skip the room containing the player
            if player_room and room == player_room:
                continue
                
            # Only spawn one monster per room maximum
            # Use random chance to determine if this room gets a monster
            if random.random() < monster_density:
                # Find a random position in the room
                for attempt in range(20):  # Try up to 20 times
                    monster_x = random.randint(room.x + 1, room.x + room.width - 2)
                    monster_y = random.randint(room.y + 1, room.y + room.height - 2)
                    
                    # Make sure position is valid
                    if self.is_walkable(monster_x, monster_y):
                        # Choose monster type
                        monster_types = ["goblin", "orc", "skeleton", "spider"]
                        monster_type = random.choice(monster_types)
                        
                        monster = Monster(monster_x, monster_y, room, monster_type)
                        monsters.append(monster)
                        break  # Only one monster per room
        
        return monsters
    
    def print_ascii_map(self, player_pos: Tuple[int, int] = None, monsters: List[Monster] = None):
        """Print an ASCII representation of the dungeon"""
        symbols = {
            self.WALL: '█',
            self.FLOOR: '.',
            self.DOOR: '+'
        }
        
        for y in range(self.height):
            row = ""
            for x in range(self.width):
                # Check if player is at this position
                if player_pos and player_pos == (x, y):
                    row += '@'
                # Check if monster is at this position
                elif monsters:
                    monster_here = None
                    for monster in monsters:
                        if monster.x == x and monster.y == y and not monster.is_dead:
                            monster_here = monster
                            break
                    
                    if monster_here:
                        if monster_here.monster_type == "goblin":
                            row += 'G'
                        elif monster_here.monster_type == "orc":
                            row += 'O'
                        elif monster_here.monster_type == "skeleton":
                            row += 'S'
                        elif monster_here.monster_type == "spider":
                            row += 'P'
                        else:
                            row += 'M'
                    else:
                        row += symbols.get(self.dungeon_map[y, x], '?')
                else:
                    row += symbols.get(self.dungeon_map[y, x], '?')
            print(row)


if __name__ == "__main__":
    # Demo the dungeon generator
    print("Generating dungeon...")
    generator = DungeonGenerator(50, 30)
    dungeon_map = generator.generate_dungeon()
    
    # Get a random starting position
    player_x, player_y = generator.get_random_floor_position()
    print(f"Player starting position: ({player_x}, {player_y})")
    
    # Spawn some monsters
    monsters = generator.spawn_monsters()
    print(f"Spawned {len(monsters)} monsters")
    
    # Print the dungeon
    print("\nDungeon Layout:")
    print("Legend: █=Wall, .=Floor, +=Door, @=Player, G=Goblin, O=Orc, S=Skeleton, P=Spider")
    generator.print_ascii_map((player_x, player_y), monsters)
    
    print(f"\nGenerated {len(generator.rooms)} rooms")
    for i, room in enumerate(generator.rooms):
        print(f"Room {i+1}: ({room.x}, {room.y}) {room.width}x{room.height}")
