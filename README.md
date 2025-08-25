# Dungeon Map Generator

A procedural dungeon generator with an interactive mini-game built using Python and Pygame.

## Features

- **Procedural Dungeon Generation**: Creates random dungeons with rooms connected by corridors
- **Interactive Gameplay**: Control a player character to explore the generated dungeons
- **Intelligent Monsters**: AI-controlled monsters that roam their rooms and chase players
- **Combat System**: Strategic turn-based combat with health, damage, and adjacency rules
- **Health Potions**: Find health potions to restore HP during your adventure
- **Real-time Generation**: Press 'R' to generate new dungeons on the fly
- **Visual Interface**: Clean pygame-based graphics with multiple themes
- **Collectible System**: Find treasures scattered throughout the dungeon

## Installation

1. Make sure you have Python 3.13+ installed
2. Install uv (if not already installed):
   ```bash
   pip install uv
   ```
3. Install the project dependencies:
   ```bash
   uv sync
   ```

## Usage

Run the dungeon generator game:
```bash
uv run python monster_game.py
```

Alternatively, activate the virtual environment and run directly:
```bash
uv shell
python monster_game.py
```

## Controls

- **WASD** or **Arrow Keys**: Move the player character
- **F**: Attack adjacent monsters (auto-targets single monster, use arrow keys for direction if multiple)
- **R**: Generate a new random dungeon
- **T**: Change visual theme
- **ESC**: Quit the game

## Game Elements

- **Gray tiles**: Walls (impassable)
- **White tiles**: Floor (walkable)
- **Brown tiles**: Doors (walkable)
- **Blue circle with red border**: Player character
- **Golden circles**: Collectible treasures
- **Red plus signs**: Health potions (restore 20-40 HP)
- **Colored squares**: Monsters (different colors for different types)
  - **Green**: Goblins
  - **Dark Red**: Orcs
  - **Light Gray**: Skeletons
  - **Purple**: Spiders

## Monster AI Behavior

### Normal Behavior
- Monsters roam randomly within their starting room
- They prefer to stay in their assigned room
- Move every 8-15 game frames for natural movement

### Aggressive Behavior
- When a player enters the same room as a monster, it becomes aggressive
- Aggressive monsters move directly toward the player
- Red indicator appears on aggressive monsters
- Monsters return to normal behavior when the player leaves their room

### Combat System
- Monsters deal 8-15 damage with 70% hit chance when adjacent to player
- Player deals 10-20 damage with 80% hit chance when attacking with F key
- Player starts with 100 health, monsters start with 25 health each
- Combat only works when player and monster are adjacent (no overlapping)
- Attack cooldowns prevent rapid-fire attacks
- Health potions provide 20-40 HP healing when collected

## How It Works

### Dungeon Generation Algorithm

1. **Room Placement**: Randomly places rectangular rooms without overlapping
2. **Corridor Creation**: Connects all rooms using L-shaped corridors
3. **Monster Spawning**: Places monsters in rooms based on density setting
4. **Collectible Placement**: Distributes treasures and health potions throughout rooms
5. **Theme Application**: Applies visual styling based on selected theme

### Monster AI System

The AI uses a simple but effective behavior system:
- **Patrol Phase**: Random movement within assigned room
- **Detection Phase**: Activates when player enters the same room
- **Chase Phase**: Direct pathfinding toward player position
- **Cooldown System**: Prevents jerky movement with frame-based delays

### Game Loop

1. Handle player input for movement and commands
2. Update monster AI and positions
3. Check for collisions (monster-player, player-treasure)
4. Update health and game state
5. Render the dungeon map, entities, and UI

## Code Structure

- `dungeon_generator.py`: Core dungeon generation and Monster AI classes
- `monster_game.py`: Complete game implementation with all features
- `tests/`: Test files for validation and debugging
- `docs/`: Documentation and implementation notes
- `pyproject.toml`: Project configuration and dependencies

## Customization

You can modify various parameters in the code:

### Dungeon Parameters
- Dungeon size: Change `width` and `height` parameters
- Room count: Modify `max_rooms` parameter  
- Room sizes: Adjust `min_room_size` and `max_room_size`
- Monster density: Change `monster_density` (0.0 to 1.0)

### Visual Settings
- Tile size: Change `TILE_SIZE` for larger/smaller visual tiles
- Colors: Modify theme dictionaries in the game class
- Themes: Add new theme configurations with different color schemes

### Gameplay Mechanics
- Monster damage: Adjust damage ranges in monster attack methods
- Player health: Modify starting health and maximum health values
- Monster movement speed: Change cooldown ranges in AI update methods
- Health potion healing: Adjust healing amounts in collectible system
- Combat hit chances: Modify probability values for attacks

## Game Features

The dungeon generator includes a complete tactical combat system with:
- **Strategic Movement**: Position yourself to avoid being surrounded by monsters
- **Adjacency-Based Combat**: You can only attack monsters in adjacent cells
- **Health Management**: Use health potions strategically to survive encounters
- **Monster AI**: Each monster type has unique behavior patterns
- **Visual Themes**: Multiple color schemes for different dungeon atmospheres
- **Procedural Generation**: Every playthrough offers a unique dungeon layout

## Educational Value

This project demonstrates:
- **Procedural Generation**: Algorithm design for creating random but playable content
- **Game AI**: Monster behavior systems and state management
- **Game Development**: Complete game loop implementation with pygame
- **Data Structures**: Efficient map representation and spatial algorithms
- **Object-Oriented Programming**: Clean class design and inheritance
- **User Interface Design**: Creating informative and intuitive game UIs

## Example Gameplay

When you run the game, you'll see:
1. A randomly generated dungeon with interconnected rooms
2. Monsters (colored squares) patrolling their assigned rooms
3. Golden treasures and red health potions scattered throughout
4. Your player character (blue circle) that you control
5. Health bar and game statistics in the UI
6. Theme-based visual styling

**Strategy Tips:**
- Plan your route to avoid monster rooms when possible
- Monsters only chase you within their own room
- Use doorways to escape aggressive monsters
- Collect health potions before engaging in combat
- Use the F key to attack when adjacent to monsters
- Monitor your health - death ends the game!

## Testing

Run the test suite to validate game mechanics:
```bash
uv run python -m pytest tests/
```

The tests cover:
- Dungeon generation algorithms
- Monster AI behavior
- Combat system mechanics
- Health potion functionality
- Player movement and positioning

## Potential Extensions

The project could be extended with:
- **Advanced Combat**: Weapons, armor, and special abilities
- **Multiple Levels**: Stairs leading to deeper dungeon floors
- **Character Progression**: Experience points and leveling system
- **Save/Load System**: Persistent game progress
- **Sound Design**: Audio effects and background music
- **Enhanced Graphics**: Sprite animations and particle effects
- **Dungeon Varieties**: Different themes (caves, castles, crypts)
- **Boss Encounters**: Special rooms with powerful enemies
- **Inventory System**: Equipment and item management
- **Multiplayer Mode**: Cooperative or competitive gameplay
