#!/usr/bin/env python3
"""
Test script to demonstrate monster AI behavior
Shows monsters in different rooms and their movement patterns
"""

from dungeon_generator import DungeonGenerator, Monster
import random


def print_dungeon_with_monsters(dungeon_map, player_x, player_y, monsters):
    """Print the dungeon map with monsters to console"""
    
    # ASCII symbols for different tile types
    symbols = {
        0: '.',  # Floor
        1: '#',  # Wall
        2: '+',  # Door
    }
    
    # Monster symbols by type
    monster_symbols = {
        "goblin": 'g',
        "orc": 'o', 
        "skeleton": 's',
        "spider": 'S'
    }
    
    print("\nDungeon Map with Monsters:")
    print("Legend: # = Wall, . = Floor, + = Door, @ = Player")
    print("Monsters: g = Goblin, o = Orc, s = Skeleton, S = Spider")
    print("Aggressive monsters shown in CAPS")
    print("-" * (dungeon_map.shape[1] + 2))
    
    for y in range(dungeon_map.shape[0]):
        row = "|"
        for x in range(dungeon_map.shape[1]):
            # Check if there's a monster at this position
            monster_here = None
            for monster in monsters:
                if monster.x == x and monster.y == y:
                    monster_here = monster
                    break
            
            if player_x == x and player_y == y:
                row += "@"  # Player position
            elif monster_here:
                symbol = monster_symbols.get(monster_here.monster_type, "M")
                if monster_here.aggressive:
                    symbol = symbol.upper()
                row += symbol
            else:
                row += symbols.get(dungeon_map[y, x], "?")
        row += "|"
        print(row)
    
    print("-" * (dungeon_map.shape[1] + 2))


def simulate_monster_behavior():
    """Simulate and demonstrate monster behavior"""
    print("Monster AI Behavior Demonstration")
    print("=" * 50)
    
    # Create dungeon generator
    generator = DungeonGenerator(width=30, height=20)
    
    # Generate dungeon
    print("Generating dungeon...")
    dungeon_map = generator.generate_dungeon(max_rooms=6, min_room_size=4, max_room_size=7)
    
    # Spawn monsters
    monsters = generator.spawn_monsters(monster_density=0.8)
    
    # Get player spawn position (in a random room)
    player_x, player_y = generator.get_random_floor_position()
    
    print(f"Generated {len(generator.rooms)} rooms")
    print(f"Spawned {len(monsters)} monsters")
    print(f"Player starting at ({player_x}, {player_y})")
    
    # Show initial state
    print("\n=== INITIAL STATE ===")
    print_dungeon_with_monsters(dungeon_map, player_x, player_y, monsters)
    
    # Show monster room assignments
    print("\nMonster Room Assignments:")
    for i, monster in enumerate(monsters):
        room = monster.start_room
        print(f"Monster {i+1} ({monster.monster_type}): Room at ({room.x}, {room.y}) size {room.width}x{room.height}")
    
    # Simulate some turns
    print("\n=== SIMULATION ===")
    player_room = generator.get_room_containing_position(player_x, player_y)
    
    for turn in range(10):
        print(f"\n--- Turn {turn + 1} ---")
        
        # Update monster AI
        for monster in monsters:
            monster.update_ai(player_x, player_y, player_room, generator)
        
        # Show aggressive monsters
        aggressive_monsters = [m for m in monsters if m.aggressive]
        if aggressive_monsters:
            print(f"Aggressive monsters: {len(aggressive_monsters)}")
            for monster in aggressive_monsters:
                print(f"  {monster.monster_type} at ({monster.x}, {monster.y}) targeting player")
        else:
            print("No aggressive monsters (player not in same room)")
        
        # Show monster positions
        print("Monster positions:")
        for i, monster in enumerate(monsters):
            in_start_room = monster.is_in_room(monster.start_room)
            status = "in start room" if in_start_room else "wandering"
            aggro = " (AGGRESSIVE)" if monster.aggressive else ""
            print(f"  {monster.monster_type} at ({monster.x}, {monster.y}) - {status}{aggro}")
    
    # Final state
    print(f"\n=== FINAL STATE (Turn 10) ===")
    print_dungeon_with_monsters(dungeon_map, player_x, player_y, monsters)
    
    print("\nNote: In the actual game, monsters move every 8-15 frames and")
    print("chase the player when they enter the same room!")


if __name__ == "__main__":
    simulate_monster_behavior()
