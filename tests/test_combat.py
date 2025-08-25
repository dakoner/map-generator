#!/usr/bin/env python3
"""
Test script to demonstrate the new combat system
Shows combat mechanics between player and monsters
"""

from dungeon_generator import DungeonGenerator, Monster
from monster_game import EnhancedPlayer
import random


def simulate_combat():
    """Simulate combat scenarios"""
    print("Combat System Demonstration")
    print("=" * 50)
    
    # Create a simple test scenario
    generator = DungeonGenerator(width=20, height=15)
    dungeon_map = generator.generate_dungeon(max_rooms=3, min_room_size=5, max_room_size=8)
    
    # Create player and monster for testing
    player_x, player_y = generator.get_random_floor_position()
    player = EnhancedPlayer(player_x, player_y)
    
    # Spawn a monster near the player for testing
    monsters = generator.spawn_monsters(monster_density=1.0)  # Ensure we get monsters
    
    if not monsters:
        print("No monsters spawned, creating test monster...")
        test_room = generator.rooms[0] if generator.rooms else None
        if test_room:
            test_monster = Monster(test_room.center_x, test_room.center_y, test_room, "goblin")
            monsters = [test_monster]
    
    print(f"Player starting stats: {player.health}/{player.max_health} HP at ({player.x}, {player.y})")
    print(f"Created {len(monsters)} monsters for testing")
    
    # Show monster stats
    for i, monster in enumerate(monsters):
        print(f"Monster {i+1} ({monster.monster_type}): {monster.hit_points}/{monster.max_hit_points} HP at ({monster.x}, {monster.y})")
    
    print("\n=== COMBAT SIMULATION ===")
    
    # Simulate several combat rounds
    for round_num in range(10):
        print(f"\n--- Round {round_num + 1} ---")
        
        # Update monsters
        player_room = generator.get_room_containing_position(player.x, player.y)
        alive_monsters = [m for m in monsters if not m.is_dead]
        
        if not alive_monsters:
            print("All monsters defeated!")
            break
        
        if not player.is_alive():
            print("Player defeated!")
            break
        
        # Update player
        player.update()
        
        # Monster actions
        for monster in alive_monsters:
            monster.update_ai(player.x, player.y, player_room, generator)
            
            # Check if monster can attack
            hit, damage = monster.attack_player(player.x, player.y)
            if hit:
                player.take_damage(damage)
                print(f"{monster.monster_type.title()} attacks player for {damage} damage! Player HP: {player.health}/{player.max_health}")
                if not player.is_alive():
                    print("Player has been defeated!")
                    break
        
        # Simulate player attack on a random monster
        if alive_monsters and player.can_attack() and random.random() < 0.3:  # 30% chance to attack
            target = random.choice(alive_monsters)
            
            # Simulate player being adjacent to monster for attack
            dx = 1 if target.x > player.x else (-1 if target.x < player.x else 0)
            dy = 1 if target.y > player.y else (-1 if target.y < player.y else 0)
            
            target_monster, damage, killed = player.attack(dx, dy, monsters)
            if target_monster:
                if damage > 0:
                    if killed:
                        print(f"Player kills {target_monster.monster_type} with {damage} damage!")
                    else:
                        print(f"Player hits {target_monster.monster_type} for {damage} damage! Monster HP: {target_monster.hit_points}/{target_monster.max_hit_points}")
                else:
                    print(f"Player misses {target_monster.monster_type}!")
        
        # Show current status
        alive_count = len([m for m in monsters if not m.is_dead])
        print(f"Status: Player {player.health}/{player.max_health} HP, {alive_count} monsters alive")
    
    print(f"\n=== FINAL RESULTS ===")
    print(f"Player final HP: {player.health}/{player.max_health}")
    
    for i, monster in enumerate(monsters):
        status = "DEAD" if monster.is_dead else f"{monster.hit_points}/{monster.max_hit_points} HP"
        print(f"Monster {i+1} ({monster.monster_type}): {status}")
    
    if player.is_alive():
        alive_monsters = len([m for m in monsters if not m.is_dead])
        if alive_monsters == 0:
            print("VICTORY! Player defeated all monsters!")
        else:
            print(f"Player survived with {alive_monsters} monsters remaining.")
    else:
        print("DEFEAT! Player was killed by monsters.")


def demonstrate_hit_chances():
    """Demonstrate hit chance calculations"""
    print("\n" + "=" * 50)
    print("HIT CHANCE DEMONSTRATION")
    print("=" * 50)
    
    # Simulate 100 player attacks
    player_hits = 0
    player_total_damage = 0
    
    for _ in range(100):
        if random.random() < 0.8:  # 80% hit chance
            damage = random.randint(12, 20)
            player_hits += 1
            player_total_damage += damage
    
    print(f"Player attacks (100 attempts):")
    print(f"  Hits: {player_hits}/100 ({player_hits}%)")
    print(f"  Average damage per hit: {player_total_damage/max(1, player_hits):.1f}")
    print(f"  Total damage: {player_total_damage}")
    
    # Simulate 100 monster attacks
    monster_hits = 0
    monster_total_damage = 0
    
    for _ in range(100):
        if random.random() < 0.7:  # 70% hit chance
            damage = random.randint(8, 15)
            monster_hits += 1
            monster_total_damage += damage
    
    print(f"\nMonster attacks (100 attempts):")
    print(f"  Hits: {monster_hits}/100 ({monster_hits}%)")
    print(f"  Average damage per hit: {monster_total_damage/max(1, monster_hits):.1f}")
    print(f"  Total damage: {monster_total_damage}")
    
    # Calculate time to kill
    print(f"\nTime to kill calculations:")
    avg_player_damage_per_attack = (player_total_damage / 100) if player_total_damage > 0 else 0
    avg_monster_damage_per_attack = (monster_total_damage / 100) if monster_total_damage > 0 else 0
    
    if avg_player_damage_per_attack > 0:
        monster_kill_time = 25 / avg_player_damage_per_attack
        print(f"  Player kills monster in ~{monster_kill_time:.1f} attacks")
    
    if avg_monster_damage_per_attack > 0:
        player_kill_time = 100 / avg_monster_damage_per_attack
        print(f"  Monster kills player in ~{player_kill_time:.1f} attacks")


if __name__ == "__main__":
    simulate_combat()
    demonstrate_hit_chances()
