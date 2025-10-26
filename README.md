# Bullet Hell Game

A Python-based bullet hell game with turn-based combat mechanics, created with pygame.

## Game Description

This is a bullet hell style game where:
- You play as a character with an angry face
- You face off against a bean enemy with 40 HP
- You can switch between bullet hell mode and turn-based combat
- The goal is to defeat the bean while avoiding projectiles

## Features

- **Player Character**: Yellow angry face that moves with WASD or arrow keys
- **Enemy**: Brown bean with 40 HP that you need to defeat
- **Bullet Hell Mode**: Projectiles spawn from corners and target your position
- **Turn-Based Combat**: Press TAB to enter combat mode where you can attack or heal
- **Health System**: Visual health bars for both player and enemy
- **Healing Items**: Green cross items that restore 20 HP when collected
- **Game Over/Victory**: Automatic restart when health is depleted or enemy is defeated

## Controls

### Movement (Bullet Hell Mode)
- `W` or `↑` - Move up
- `A` or `←` - Move left  
- `S` or `↓` - Move down
- `D` or `→` - Move right

### Combat
- `TAB` - Toggle turn-based combat mode
- `SPACE` - Attack enemy (10 damage) - only in turn-based mode
- `H` - Heal yourself (20 HP) - only in turn-based mode
- `ESC` - Exit turn-based mode

### Game Management
- `R` - Restart game (when game over)
- `Q` - Quit game (when game over)

## Installation

1. Make sure you have Python installed
2. Install pygame:
   ```
   pip install pygame
   ```
3. Run the game:
   ```
   python bullet_hell_game.py
   ```

## Game Strategy

1. **Bullet Hell Mode**: Move around to avoid red projectiles coming from the corners
2. **Collect Healing**: Pick up green cross items to restore health
3. **Enter Combat**: Press TAB to enter turn-based mode and attack the bean
4. **Balance**: Switch between modes - use bullet hell to collect healing items, use combat to damage the enemy
5. **Victory**: Reduce the bean's health to 0 while keeping your own health above 0

## Code Structure

The code is heavily commented for beginners and includes:

- `Player` class: Handles player movement, health, and drawing
- `Enemy` class: Represents the bean enemy
- `Bullet` class: Projectiles that spawn from corners
- `HealingItem` class: Health restoration items
- `Game` class: Main game loop and state management

## Game Mechanics

- **Player Health**: 100 HP (shown in red health bar)
- **Enemy Health**: 40 HP (shown in red health bar)
- **Player Damage**: 10 damage per attack in turn-based mode
- **Bullet Damage**: 10 damage when hit by projectiles
- **Healing Amount**: 20 HP per healing item or heal action
- **Game Speed**: 60 FPS for smooth gameplay

The game combines real-time bullet hell mechanics with strategic turn-based combat, requiring both reflexes and tactical thinking to succeed!