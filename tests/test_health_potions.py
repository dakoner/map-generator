#!/usr/bin/env python3
"""
Test script to verify health potion functionality:
1. Health potions are generated correctly
2. Health potions have different visual appearance
3. Health potions heal the player properly
4. Victory condition only counts treasures, not health potions
"""

from dungeon_generator import DungeonGenerator, Room
from monster_game import MonsterDungeonGame, EnhancedPlayer, Collectible
import random

def test_health_potion_generation():
    """Test that health potions are generated correctly"""
    
    print("=== Testing Health Potion Generation ===")
    
    # Create a game instance
    game = MonsterDungeonGame(30, 30)
    
    # Count different types of collectibles
    treasure_count = sum(1 for c in game.collectibles if c.item_type == "treasure")
    potion_count = sum(1 for c in game.collectibles if c.item_type == "health_potion")
    
    print(f"Generated {treasure_count} treasures")
    print(f"Generated {potion_count} health potions")
    print(f"Total collectibles: {len(game.collectibles)}")
    
    # Verify we have both types
    assert treasure_count > 0, "Should have at least one treasure"
    assert potion_count > 0, "Should have at least one health potion"
    
    # Check that they're placed at different locations
    positions = [(c.x, c.y) for c in game.collectibles]
    assert len(positions) == len(set(positions)), "All collectibles should be at unique positions"
    
    print("✓ Health potion generation working correctly")

def test_health_potion_healing():
    """Test that health potions heal the player correctly"""
    
    print("\n=== Testing Health Potion Healing ===")
    
    player = EnhancedPlayer(10, 10)
    
    # Test healing when not at full health
    player.health = 50  # Reduce health
    original_health = player.health
    
    heal_amount = 30
    actual_healed = player.heal(heal_amount)
    
    print(f"Player health: {original_health} -> {player.health}")
    print(f"Heal amount requested: {heal_amount}")
    print(f"Actual healed: {actual_healed}")
    
    assert player.health == original_health + heal_amount, "Health should increase by heal amount"
    assert actual_healed == heal_amount, "Should return actual amount healed"
    
    # Test healing when at full health
    player.health = player.max_health
    actual_healed = player.heal(20)
    
    print(f"Healing at full health: {actual_healed} (should be 0)")
    assert actual_healed == 0, "Should not heal when at full health"
    assert player.health == player.max_health, "Health should stay at max"
    
    # Test healing beyond max health
    player.health = 90
    actual_healed = player.heal(20)  # Should only heal 10 to reach max
    
    print(f"Healing beyond max: requested 20, actual {actual_healed}")
    assert actual_healed == 10, "Should only heal to max health"
    assert player.health == player.max_health, "Health should be at max"
    
    print("✓ Health potion healing working correctly")

def test_collectible_handling():
    """Test that different collectible types are handled correctly"""
    
    print("\n=== Testing Collectible Handling ===")
    
    # Create a simple game setup
    game = MonsterDungeonGame(20, 20)
    
    # Manually create collectibles for testing
    treasure = Collectible(5, 5, "treasure")
    potion = Collectible(6, 6, "health_potion")
    
    game.collectibles = [treasure, potion]
    game.player.x, game.player.y = 5, 5  # Move to treasure
    game.player.health = 60  # Reduce health for potion testing
    
    # Test treasure collection
    original_treasures = game.player.treasures_collected
    game.check_collectibles()
    
    print(f"Treasure collected: {game.player.treasures_collected > original_treasures}")
    assert game.player.treasures_collected > original_treasures, "Should collect treasure"
    assert treasure.collected, "Treasure should be marked as collected"
    
    # Test health potion collection
    game.player.x, game.player.y = 6, 6  # Move to potion
    original_health = game.player.health
    game.check_collectibles()
    
    print(f"Health potion used: {game.player.health > original_health}")
    assert game.player.health > original_health, "Should heal from potion"
    assert potion.collected, "Potion should be marked as collected"
    
    print("✓ Collectible handling working correctly")

def test_victory_condition():
    """Test that victory requires only treasures, not health potions"""
    
    print("\n=== Testing Victory Condition ===")
    
    # Create a small game
    game = MonsterDungeonGame(15, 15)
    
    # Count treasures
    treasure_count = sum(1 for c in game.collectibles if c.item_type == "treasure")
    
    # Simulate collecting all treasures
    game.player.treasures_collected = treasure_count
    
    # Create a fake treasure to trigger victory check
    fake_treasure = Collectible(game.player.x, game.player.y, "treasure")
    fake_treasure.collected = False
    game.collectibles.append(fake_treasure)
    
    # This should trigger victory
    game.check_collectibles()
    
    print(f"Victory triggered: {game.victory}")
    print(f"Game over: {game.game_over}")
    
    # Victory should be triggered even if health potions remain
    assert game.victory, "Should achieve victory when all treasures collected"
    assert game.game_over, "Game should end on victory"
    
    print("✓ Victory condition working correctly")

def test_visual_differences():
    """Test that different collectible types have different visual representations"""
    
    print("\n=== Testing Visual Differences ===")
    
    game = MonsterDungeonGame(10, 10)
    
    # Check that health potion color is defined in themes
    for theme_name, theme in game.themes.items():
        assert "health_potion" in theme, f"Theme {theme_name} should have health_potion color"
        assert "treasure" in theme, f"Theme {theme_name} should have treasure color"
        
        # Colors should be different
        potion_color = theme["health_potion"]
        treasure_color = theme["treasure"]
        assert potion_color != treasure_color, f"Health potion and treasure should have different colors in {theme_name}"
    
    print(f"✓ All {len(game.themes)} themes have distinct colors for treasures and health potions")

if __name__ == "__main__":
    test_health_potion_generation()
    test_health_potion_healing() 
    test_collectible_handling()
    test_victory_condition()
    test_visual_differences()
    
    print("\n🎉 All health potion tests passed!")
    print("\nHealth Potion Features:")
    print("• Generated alongside treasures in each dungeon")
    print("• Heal 20-40 HP when collected")
    print("• Have distinct pink/magenta color")
    print("• Don't count toward victory condition")
    print("• Show remaining count in UI")
    print("• Visible on minimap with different color")
