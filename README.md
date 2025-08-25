# Dungeon Map Generator

A procedural dungeon generator with an interactive mini-game built using Python and Pygame.

## Features

- **Procedural Dungeon Generation**: Creates random dungeons with rooms connected by corridors
- **Interactive Gameplay**: Control a player character to explore the generated dungeons
- **Intelligent Monsters**: AI-controlled monsters that roam their rooms and chase players
- **Real-time Generation**: Press 'R' to generate new dungeons on the fly
- **Visual Interface**: Clean pygame-based graphics with themes and minimap
- **Collectible System**: Find treasures scattered throughout the dungeon
- **Health System**: Take damage from monsters and try to survive

## Installation

1. Make sure you have Python 3.12+ installed
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Game (no monsters)
```bash
python game.py
```

### Enhanced Game (with themes and collectibles)
```bash
python enhanced_game.py
```

### Monster Game (full features with AI monsters and combat)
```bash
python monster_game.py
```

### Text-based Demos
```bash
python test_generator.py    # Basic dungeon generation
python test_monsters.py     # Monster AI behavior demonstration
python test_combat.py       # Combat system simulation
```

## Controls

- **WASD** or **Arrow Keys**: Move the player character
- **SPACEBAR then direction**: Attack in the specified direction
- **R**: Generate a new random dungeon
- **T**: Change visual theme (enhanced versions)
- **ESC**: Quit the game

## Game Elements

- **Gray tiles**: Walls (impassable)
- **White tiles**: Floor (walkable)
- **Brown tiles**: Doors (walkable)
- **Blue circle with red border**: Player character
- **Golden circles**: Collectible treasures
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
- Player deals 12-20 damage with 80% hit chance when attacking
- Player starts with 100 health, monsters start with 25 health each
- Attack cooldowns prevent rapid-fire attacks
- Visual indicators show attack mode and cooldowns

## How It Works

### Dungeon Generation Algorithm

1. **Room Placement**: Randomly places rectangular rooms without overlapping
2. **Corridor Creation**: Connects all rooms using L-shaped corridors
3. **Door Addition**: Places doors at room entrances for visual appeal
4. **Monster Spawning**: Places monsters in rooms based on density setting
5. **Collectible Placement**: Distributes treasures avoiding player/monster spawn points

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

- `dungeon_generator.py`: Core dungeon generation and Monster AI class
- `game.py`: Basic pygame implementation (no monsters)
- `enhanced_game.py`: Advanced version with themes and collectibles
- `monster_game.py`: Full-featured game with monsters and combat
- `test_generator.py`: Text-based dungeon visualization
- `test_monsters.py`: Monster AI behavior demonstration
- `requirements.txt`: Python dependencies

## Customization

You can modify various parameters in the code:

### Dungeon Parameters
- Dungeon size: Change `width` and `height` parameters
- Room count: Modify `max_rooms` parameter  
- Room sizes: Adjust `min_room_size` and `max_room_size`
- Monster density: Change `monster_density` (0.0 to 1.0)

### Visual Settings
- Tile size: Change `tile_size` for larger/smaller visual tiles
- Colors: Modify color constants in the game classes
- Themes: Add new theme dictionaries

### Gameplay Mechanics
- Monster damage: Adjust damage values in collision detection
- Player health: Modify `max_health` and starting health
- Monster movement speed: Change cooldown ranges
- Treasure count: Adjust treasure generation parameters

## Game Types

### 1. Basic Game (`game.py`)
- Simple player movement
- Basic dungeon visualization
- No monsters or complex features
- Good for understanding the core mechanics

### 2. Enhanced Game (`enhanced_game.py`)
- Multiple visual themes
- Collectible treasure system
- Minimap display
- Enhanced UI and statistics
- No monsters (peaceful exploration)

### 3. Monster Game (`monster_game.py`)
- Complete feature set
- AI-controlled monsters with room-based behavior
- Health and combat system
- Victory/defeat conditions
- Advanced monster AI with aggression states

## Educational Value

This project demonstrates:
- **Procedural Generation**: Algorithm design for creating random but playable content
- **Game AI**: Monster behavior systems and state management
- **Game Development**: Complete game loop implementation with pygame
- **Data Structures**: Efficient map representation and spatial algorithms
- **Object-Oriented Programming**: Clean class design and inheritance
- **User Interface Design**: Creating informative and intuitive game UIs

## Example Gameplay

When you run the monster game, you'll see:
1. A randomly generated dungeon with interconnected rooms
2. Monsters (colored squares) patrolling their assigned rooms
3. Golden treasures scattered throughout the dungeon
4. Your player character (blue circle) that you control
5. A minimap showing the overall layout
6. Health bar and statistics

**Strategy Tips:**
- Plan your route to avoid monster rooms when possible
- Monsters only chase you within their own room
- Use doorways to escape aggressive monsters
- Collect all treasures to win the game
- Monitor your health - touching monsters deals damage!

## Potential Extensions

The project could be extended with:
- Different monster types with unique behaviors
- Weapons and combat mechanics
- Multiple dungeon levels with increasing difficulty
- Save/load functionality
- Multiplayer capabilities
- Sound effects and music
- More sophisticated graphics and animations
- Different dungeon themes (cave systems, castles, etc.)
- Boss monsters and special rooms
