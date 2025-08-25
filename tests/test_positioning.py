#!/usr/bin/env python3
"""
Test script to verify monster positioning mechanics:
1. Monsters cannot overlap with player
2. Attacks only work when adjacent
"""

from dungeon_generator import DungeonGenerator, Monster, Room
from monster_game import EnhancedPlayer
import random

def test_adjacency_and_overlap():
    """Test that monsters don't overlap and attacks only work when adjacent"""
    
    # Create a simple test setup
    generator = DungeonGenerator(20, 20)
    generator.generate_dungeon()
    
    # Create player at position (5, 5)
    player = EnhancedPlayer(5, 5)
    
    # Create a dummy room for the monster
    test_room = Room(4, 4, 4, 4)
    
    # Create monster adjacent to player at (6, 5)
    monster = Monster(6, 5, test_room, "goblin")
    
    print("=== Testing Monster Positioning ===")
    print(f"Player at: ({player.x}, {player.y})")
    print(f"Monster at: ({monster.x}, {monster.y})")
    
    # Test 1: Monster should be able to attack when adjacent (test multiple times)
    print(f"Monster can_attack: {monster.can_attack()}")
    print(f"Monster attack_cooldown: {monster.attack_cooldown}")
    print(f"Monster is_dead: {monster.is_dead}")
    
    # Debug adjacency calculation
    dx = abs(monster.x - player.x)
    dy = abs(monster.y - player.y)
    is_adjacent = (dx <= 1 and dy <= 1 and (dx + dy) > 0 and not (dx == 0 and dy == 0))
    print(f"dx={dx}, dy={dy}, dx+dy={dx+dy}, is_adjacent={is_adjacent}")
    
    # Test multiple times to see if attack can work
    hits = 0
    attempts = 10
    for i in range(attempts):
        monster.attack_cooldown = 0  # Reset cooldown for each attempt
        hit, damage = monster.attack_player(player.x, player.y)
        if hit:
            hits += 1
            print(f"Attempt {i+1}: Hit for {damage} damage!")
    print(f"Adjacent attack test: {hits}/{attempts} hits ({hits/attempts*100:.1f}% hit rate)")
    
    # Test 2: Move monster to overlap position (should not be allowed)
    print(f"\nTesting monster movement to player position...")
    old_x, old_y = monster.x, monster.y
    monster._move_towards_target(player.x, player.y, generator)
    print(f"Monster position after trying to move to player: ({monster.x}, {monster.y})")
    print(f"Monster stayed in place: {monster.x == old_x and monster.y == old_y}")
    
    # Test 3: Move monster away and test non-adjacent attack
    monster.x, monster.y = 8, 8  # Far from player
    print(f"\nMonster moved to distant position: ({monster.x}, {monster.y})")
    hit, damage = monster.attack_player(player.x, player.y)
    print(f"Distant attack test: Hit={hit}, Damage={damage} (should be False, 0)")
    
    # Test 4: Test player cannot move into monster position
    monster.x, monster.y = 6, 5  # Reset monster to adjacent position
    print(f"\nTesting player movement into monster position...")
    old_player_x, old_player_y = player.x, player.y
    moved = player.move(1, 0, generator, [monster])  # Try to move right into monster
    print(f"Player tried to move into monster: Allowed={moved}")
    print(f"Player position: ({player.x}, {player.y}) (should be unchanged)")
    
    # Test 5: Test adjacent positions for valid attacks
    print(f"\n=== Testing all adjacent positions ===")
    adjacent_positions = [
        (player.x - 1, player.y),     # Left
        (player.x + 1, player.y),     # Right
        (player.x, player.y - 1),     # Up
        (player.x, player.y + 1),     # Down
        (player.x - 1, player.y - 1), # Diagonal up-left
        (player.x + 1, player.y - 1), # Diagonal up-right
        (player.x - 1, player.y + 1), # Diagonal down-left
        (player.x + 1, player.y + 1), # Diagonal down-right
    ]
    
    for i, (mx, my) in enumerate(adjacent_positions):
        monster.x, monster.y = mx, my
        hit, damage = monster.attack_player(player.x, player.y)
        distance = abs(mx - player.x) + abs(my - player.y)  # Manhattan distance
        print(f"Position {i+1}: Monster at ({mx}, {my}), Distance={distance}, Can attack={hit != False}")

def test_player_attack_adjacency():
    """Test that player attacks only work when adjacent to monsters"""
    
    generator = DungeonGenerator(20, 20)
    generator.generate_dungeon()
    
    player = EnhancedPlayer(10, 10)
    
    # Create dummy room for monsters
    test_room = Room(8, 8, 6, 6)
    
    # Create monsters at various distances
    monsters = [
        Monster(11, 10, test_room, "goblin"),     # Adjacent right
        Monster(12, 10, test_room, "goblin"),     # 2 spaces away
        Monster(9, 9, test_room, "goblin"),       # Diagonal adjacent
        Monster(8, 8, test_room, "goblin"),       # Far away
    ]
    
    print(f"\n=== Testing Player Attack Adjacency ===")
    print(f"Player at: ({player.x}, {player.y})")
    
    for i, monster in enumerate(monsters):
        print(f"\nMonster {i+1} at: ({monster.x}, {monster.y})")
        
        # Calculate direction from player to monster
        dx = 1 if monster.x > player.x else (-1 if monster.x < player.x else 0)
        dy = 1 if monster.y > player.y else (-1 if monster.y < player.y else 0)
        
        print(f"Attack direction: ({dx}, {dy})")
        
        # Enable attack mode and reset cooldown for testing
        player.start_attack_mode()
        player.attack_cooldown = 0
        
        target_monster, damage, killed = player.attack(dx, dy, monsters)
        
        if target_monster:
            distance = abs(monster.x - player.x) + abs(monster.y - player.y)
            print(f"Attack successful! Target: {target_monster.monster_type}, Damage: {damage}, Distance: {distance}")
        else:
            print("Attack failed - no valid target")

if __name__ == "__main__":
    test_adjacency_and_overlap()
    test_player_attack_adjacency()
