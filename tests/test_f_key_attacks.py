#!/usr/bin/env python3
"""
Test script to verify the new F key attack system:
1. F key auto-attacks single adjacent enemies
2. F key prompts for direction when multiple enemies are adjacent
3. Attacks work correctly with the new system
"""

from dungeon_generator import DungeonGenerator, Monster, Room
from monster_game import EnhancedPlayer
import random

def test_f_key_attack_system():
    """Test the new F key attack mechanics"""
    
    # Create a simple test setup
    generator = DungeonGenerator(20, 20)
    generator.generate_dungeon()
    
    player = EnhancedPlayer(10, 10)
    test_room = Room(8, 8, 6, 6)
    
    print("=== Testing F Key Attack System ===")
    print(f"Player at: ({player.x}, {player.y})")
    
    # Test 1: No adjacent monsters
    print("\n1. Testing with no adjacent monsters:")
    monsters = []
    target_monster, damage, killed, status = player.immediate_attack(monsters)
    print(f"Result: {status} (should be 'no_targets')")
    
    # Test 2: Single adjacent monster
    print("\n2. Testing with single adjacent monster:")
    monsters = [Monster(11, 10, test_room, "goblin")]  # Adjacent right
    monsters[0].attack_cooldown = 0  # Ensure can attack
    
    target_monster, damage, killed, status = player.immediate_attack(monsters)
    print(f"Result: {status}")
    if status in ["hit", "miss"]:
        print(f"Auto-targeted: {target_monster.monster_type}, Damage: {damage}")
    
    # Test 3: Multiple adjacent monsters
    print("\n3. Testing with multiple adjacent monsters:")
    monsters = [
        Monster(11, 10, test_room, "goblin"),    # Right
        Monster(9, 10, test_room, "orc"),        # Left
        Monster(10, 9, test_room, "skeleton"),   # Up
    ]
    
    target_monster, damage, killed, status = player.immediate_attack(monsters)
    print(f"Result: {status} (should be 'multiple_targets')")
    
    if status == "multiple_targets":
        print("Getting adjacent monsters list:")
        adjacent = player.get_adjacent_monsters(monsters)
        for monster, dx, dy in adjacent:
            direction = "Right" if dx == 1 else ("Left" if dx == -1 else ("Up" if dy == -1 else "Down"))
            print(f"  {direction}: {monster.monster_type}")
    
    # Test 4: Directional attack after F key
    print("\n4. Testing directional attack (right direction):")
    target_monster, damage, killed, status = player._perform_attack(1, 0, monsters)  # Attack right
    print(f"Result: {status}")
    if status in ["hit", "miss"]:
        print(f"Targeted: {target_monster.monster_type}, Damage: {damage}")
    
    # Test 5: Attack on cooldown
    print("\n5. Testing attack on cooldown:")
    player.attack_cooldown = 10  # Set cooldown
    target_monster, damage, killed, status = player.immediate_attack(monsters)
    print(f"Result: {status} (should be 'on_cooldown')")
    
    # Test 6: Test adjacent monster detection
    print("\n6. Testing get_adjacent_monsters function:")
    player.attack_cooldown = 0  # Reset cooldown
    
    test_monsters = [
        Monster(11, 10, test_room, "goblin"),    # Adjacent right (distance 1)
        Monster(12, 10, test_room, "orc"),       # Not adjacent (distance 2)
        Monster(9, 9, test_room, "skeleton"),    # Adjacent diagonal (distance 2, but adjacent)
        Monster(10, 8, test_room, "spider"),     # Not adjacent (distance 2)
    ]
    
    adjacent = player.get_adjacent_monsters(test_monsters)
    print(f"Found {len(adjacent)} adjacent monsters:")
    for monster, dx, dy in adjacent:
        distance = abs(dx) + abs(dy)
        print(f"  {monster.monster_type} at direction ({dx}, {dy}), Manhattan distance: {distance}")

def test_attack_integration():
    """Test that the new attack system integrates properly with the game"""
    
    print("\n=== Testing Attack Integration ===")
    
    generator = DungeonGenerator(15, 15)
    generator.generate_dungeon()
    
    player = EnhancedPlayer(7, 7)
    test_room = Room(5, 5, 6, 6)
    
    # Create a test scenario
    monsters = [Monster(8, 7, test_room, "goblin")]  # Adjacent right
    
    print(f"Player HP: {player.health}")
    print(f"Monster HP: {monsters[0].hit_points}")
    
    # Attack until monster dies or player can't attack
    attack_count = 0
    while monsters[0].hit_points > 0 and attack_count < 10:
        player.attack_cooldown = 0  # Reset for testing
        target_monster, damage, killed, status = player.immediate_attack(monsters)
        attack_count += 1
        
        print(f"Attack {attack_count}: {status}", end="")
        if status in ["hit", "miss"]:
            print(f" - Damage: {damage}, Monster HP: {monsters[0].hit_points}")
            if killed:
                print(f"Monster killed after {attack_count} attacks!")
                break
        else:
            print()
    
    print(f"Test completed after {attack_count} attacks")

if __name__ == "__main__":
    test_f_key_attack_system()
    test_attack_integration()
