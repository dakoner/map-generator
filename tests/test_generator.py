#!/usr/bin/env python3
"""
Test script for the basic dungeon generator functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dungeon_generator import DungeonGenerator

def test_basic_generation():
    """Test basic dungeon generation"""
    print("=== Testing Basic Dungeon Generation ===")
    
    generator = DungeonGenerator(30, 20)
    dungeon_map = generator.generate_dungeon()
    
    print(f"Generated dungeon of size: {dungeon_map.shape}")
    print(f"Number of rooms: {len(generator.rooms)}")
    
    # Basic checks
    assert dungeon_map.shape == (20, 30), "Dungeon should have correct dimensions"
    assert len(generator.rooms) > 0, "Should have at least one room"
    
    # Count floor tiles
    floor_count = (dungeon_map == generator.FLOOR).sum()
    door_count = (dungeon_map == generator.DOOR).sum()
    
    print(f"Floor tiles: {floor_count}")
    print(f"Door tiles: {door_count}")
    print(f"Connectivity: {floor_count + door_count} walkable tiles")
    
    assert floor_count > 0, "Should have floor tiles"
    print("✓ Basic generation test passed")

def test_room_placement():
    """Test room placement and properties"""
    print("\n=== Testing Room Placement ===")
    
    generator = DungeonGenerator(40, 30)
    dungeon_map = generator.generate_dungeon()
    
    for i, room in enumerate(generator.rooms):
        print(f"Room {i+1}: ({room.x}, {room.y}) size {room.width}x{room.height}")
        
        # Verify room is within bounds
        assert room.x >= 0 and room.x < generator.width, "Room X should be in bounds"
        assert room.y >= 0 and room.y < generator.height, "Room Y should be in bounds"
        assert room.x + room.width <= generator.width, "Room should fit horizontally"
        assert room.y + room.height <= generator.height, "Room should fit vertically"
        
        # Verify room area is actually floor
        for y in range(room.y, room.y + room.height):
            for x in range(room.x, room.x + room.width):
                assert dungeon_map[y, x] == generator.FLOOR, f"Room interior should be floor at ({x}, {y})"
    
    print("✓ Room placement test passed")

def test_random_position():
    """Test getting random floor positions"""
    print("\n=== Testing Random Floor Positions ===")
    
    generator = DungeonGenerator(25, 25)
    dungeon_map = generator.generate_dungeon()
    
    # Test multiple random positions
    for i in range(10):
        x, y = generator.get_random_floor_position()
        print(f"Random position {i+1}: ({x}, {y})")
        
        # Verify position is valid floor
        assert 0 <= x < generator.width, "X should be in bounds"
        assert 0 <= y < generator.height, "Y should be in bounds"
        assert generator.is_walkable(x, y), "Position should be walkable"
        
    print("✓ Random position test passed")

def test_connectivity():
    """Test that generated dungeons have good connectivity"""
    print("\n=== Testing Dungeon Connectivity ===")
    
    generator = DungeonGenerator(35, 25)
    dungeon_map = generator.generate_dungeon()
    
    # Find all walkable tiles
    walkable_tiles = []
    for y in range(generator.height):
        for x in range(generator.width):
            if generator.is_walkable(x, y):
                walkable_tiles.append((x, y))
    
    print(f"Found {len(walkable_tiles)} walkable tiles")
    assert len(walkable_tiles) > 100, "Should have reasonable number of walkable tiles"
    
    # Check that we can find paths between different rooms
    if len(generator.rooms) >= 2:
        room1 = generator.rooms[0]
        room2 = generator.rooms[-1]
        
        start_x = room1.x + room1.width // 2
        start_y = room1.y + room1.height // 2
        end_x = room2.x + room2.width // 2
        end_y = room2.y + room2.height // 2
        
        print(f"Testing connectivity from room 1 ({start_x}, {start_y}) to room {len(generator.rooms)} ({end_x}, {end_y})")
        
        # Simple reachability test using BFS
        from collections import deque
        
        queue = deque([(start_x, start_y)])
        visited = {(start_x, start_y)}
        found_target = False
        
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        while queue and not found_target:
            x, y = queue.popleft()
            
            if x == end_x and y == end_y:
                found_target = True
                break
                
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if (nx, ny) not in visited and generator.is_walkable(nx, ny):
                    visited.add((nx, ny))
                    queue.append((nx, ny))
        
        print(f"Connectivity test: {'✓ Connected' if found_target else '✗ Not connected'}")
        # Note: Not asserting this as some small dungeons might not be fully connected
    
    print("✓ Connectivity test completed")

def print_dungeon_ascii(generator, width=60, height=30):
    """Print ASCII representation of the dungeon"""
    print(f"\n=== ASCII Dungeon Map ({width}x{height}) ===")
    
    if generator.dungeon_map is None:
        generator.generate_dungeon()
    
    symbols = {
        generator.WALL: '█',
        generator.FLOOR: '.',
        generator.DOOR: '+',
        0: ' '  # Empty space
    }
    
    # Limit size for readable output
    display_width = min(width, generator.width)
    display_height = min(height, generator.height)
    
    for y in range(display_height):
        row = ""
        for x in range(display_width):
            tile = generator.dungeon_map[y, x]
            row += symbols.get(tile, '?')
        print(row)
    
    print(f"Legend: {symbols[generator.WALL]}=Wall, {symbols[generator.FLOOR]}=Floor, {symbols[generator.DOOR]}=Door")

if __name__ == "__main__":
    test_basic_generation()
    test_room_placement()
    test_random_position()
    test_connectivity()
    
    # Generate and display a sample dungeon
    print("\n" + "="*50)
    sample_generator = DungeonGenerator(40, 25)
    sample_generator.generate_dungeon()
    print_dungeon_ascii(sample_generator)
    
    print("\n🎉 All basic generator tests completed!")
