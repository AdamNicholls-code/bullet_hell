"""
Bullet Hell Game - A turn-based battle game with bullet hell mechanics

This game features:
- A player with an angry face that can move around
- A bean enemy with 40 HP
- Turn-based combat where player does 10 damage
- Bullet hell mechanics with projectiles from corners
- Health bar that depletes and triggers restart
- Healing items for the player

Created for beginners - heavily commented for learning
"""

import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors (RGB values)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
DARK_RED = (139, 0, 0)
GRAY = (128, 128, 128)

# Player Constants
PLAYER_SIZE = 40
PLAYER_SPEED = 5
PLAYER_MAX_HEALTH = 100

# Enemy Constants
ENEMY_SIZE = 50
ENEMY_MAX_HEALTH = 40
PLAYER_DAMAGE = 10

# Bullet Constants
BULLET_SIZE = 8
BULLET_SPEED = 3
BULLET_SPAWN_RATE = 0.02  # Probability per frame

# Healing Constants
HEAL_AMOUNT = 20
HEAL_SPAWN_RATE = 0.005  # Lower probability than bullets


class Player:
    """
    Player class represents the character controlled by the user
    The player has an angry face and can move around the screen
    """
    
    def __init__(self, x, y):
        # Position on screen
        self.x = x
        self.y = y
        # Health system
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        # Size for collision detection
        self.size = PLAYER_SIZE
        
    def update(self, keys_pressed):
        """
        Update player position based on keyboard input
        keys_pressed: dictionary of which keys are currently held down
        """
        # Move left (A key or Left arrow)
        if (keys_pressed[pygame.K_a] or keys_pressed[pygame.K_LEFT]) and self.x > 0:
            self.x -= PLAYER_SPEED
            
        # Move right (D key or Right arrow)
        if (keys_pressed[pygame.K_d] or keys_pressed[pygame.K_RIGHT]) and self.x < SCREEN_WIDTH - self.size:
            self.x += PLAYER_SPEED
            
        # Move up (W key or Up arrow)
        if (keys_pressed[pygame.K_w] or keys_pressed[pygame.K_UP]) and self.y > 0:
            self.y -= PLAYER_SPEED
            
        # Move down (S key or Down arrow)
        if (keys_pressed[pygame.K_s] or keys_pressed[pygame.K_DOWN]) and self.y < SCREEN_HEIGHT - self.size:
            self.y += PLAYER_SPEED
    
    def draw(self, screen):
        """
        Draw the player as an angry face on the screen
        screen: pygame surface to draw on
        """
        # Draw face (circle)
        pygame.draw.circle(screen, YELLOW, (int(self.x + self.size//2), int(self.y + self.size//2)), self.size//2)
        
        # Draw angry eyes (small black circles)
        eye_y = self.y + self.size//3
        left_eye_x = self.x + self.size//3
        right_eye_x = self.x + 2*self.size//3
        pygame.draw.circle(screen, BLACK, (int(left_eye_x), int(eye_y)), 3)
        pygame.draw.circle(screen, BLACK, (int(right_eye_x), int(eye_y)), 3)
        
        # Draw angry eyebrows (small lines above eyes)
        pygame.draw.line(screen, BLACK, 
                        (left_eye_x - 5, eye_y - 8), 
                        (left_eye_x + 5, eye_y - 5), 2)
        pygame.draw.line(screen, BLACK, 
                        (right_eye_x - 5, eye_y - 5), 
                        (right_eye_x + 5, eye_y - 8), 2)
        
        # Draw angry mouth (downward arc)
        mouth_y = self.y + 2*self.size//3
        mouth_x = self.x + self.size//2
        pygame.draw.arc(screen, BLACK, 
                       (mouth_x - 8, mouth_y - 5, 16, 10), 
                       0, math.pi, 2)
    
    def take_damage(self, damage):
        """
        Reduce player health by damage amount
        damage: amount of health to remove
        """
        self.health -= damage
        if self.health < 0:
            self.health = 0
    
    def heal(self, amount):
        """
        Increase player health by heal amount (up to maximum)
        amount: amount of health to restore
        """
        self.health += amount
        if self.health > self.max_health:
            self.health = self.max_health
    
    def is_alive(self):
        """
        Check if player still has health remaining
        Returns: True if health > 0, False otherwise
        """
        return self.health > 0
    
    def get_rect(self):
        """
        Get rectangle representing player position for collision detection
        Returns: pygame.Rect object
        """
        return pygame.Rect(self.x, self.y, self.size, self.size)


class Enemy:
    """
    Enemy class represents the bean that the player fights
    The bean has 40 HP and stays in the center of the screen
    """
    
    def __init__(self, x, y):
        # Position on screen (center)
        self.x = x
        self.y = y
        # Health system
        self.health = ENEMY_MAX_HEALTH
        self.max_health = ENEMY_MAX_HEALTH
        # Size for drawing
        self.size = ENEMY_SIZE
        
    def draw(self, screen):
        """
        Draw the enemy as a bean shape
        screen: pygame surface to draw on
        """
        # Draw bean body (oval shape)
        bean_rect = pygame.Rect(self.x, self.y, self.size, self.size * 1.5)
        pygame.draw.ellipse(screen, BROWN, bean_rect)
        
        # Draw bean highlight (smaller oval)
        highlight_rect = pygame.Rect(self.x + 10, self.y + 10, self.size - 20, self.size)
        pygame.draw.ellipse(screen, (160, 82, 45), highlight_rect)  # Lighter brown
        
        # Draw simple face on bean
        eye_y = self.y + self.size//2
        left_eye_x = self.x + self.size//3
        right_eye_x = self.x + 2*self.size//3
        pygame.draw.circle(screen, BLACK, (int(left_eye_x), int(eye_y)), 2)
        pygame.draw.circle(screen, BLACK, (int(right_eye_x), int(eye_y)), 2)
    
    def take_damage(self, damage):
        """
        Reduce enemy health by damage amount
        damage: amount of health to remove
        """
        self.health -= damage
        if self.health < 0:
            self.health = 0
    
    def is_alive(self):
        """
        Check if enemy still has health remaining
        Returns: True if health > 0, False otherwise
        """
        return self.health > 0


class Bullet:
    """
    Bullet class represents projectiles that spawn from corners
    and move toward the player's position
    """
    
    def __init__(self, start_x, start_y, target_x, target_y):
        # Starting position
        self.x = start_x
        self.y = start_y
        
        # Calculate direction to move toward target
        distance = math.sqrt((target_x - start_x)**2 + (target_y - start_y)**2)
        
        # Avoid division by zero
        if distance == 0:
            self.dx = 0
            self.dy = 0
        else:
            # Normalize direction and multiply by speed
            self.dx = (target_x - start_x) / distance * BULLET_SPEED
            self.dy = (target_y - start_y) / distance * BULLET_SPEED
        
        self.size = BULLET_SIZE
    
    def update(self):
        """
        Move bullet in its direction
        """
        self.x += self.dx
        self.y += self.dy
    
    def draw(self, screen):
        """
        Draw bullet as a red circle
        screen: pygame surface to draw on
        """
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.size//2)
    
    def is_off_screen(self):
        """
        Check if bullet has moved off the screen
        Returns: True if bullet is outside screen bounds
        """
        return (self.x < -self.size or self.x > SCREEN_WIDTH + self.size or
                self.y < -self.size or self.y > SCREEN_HEIGHT + self.size)
    
    def get_rect(self):
        """
        Get rectangle representing bullet position for collision detection
        Returns: pygame.Rect object
        """
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2, 
                          self.size, self.size)


class HealingItem:
    """
    HealingItem class represents items that restore player health
    """
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 20
        self.collected = False
    
    def draw(self, screen):
        """
        Draw healing item as a green cross
        screen: pygame surface to draw on
        """
        # Draw green circle background
        pygame.draw.circle(screen, GREEN, (int(self.x), int(self.y)), self.size//2)
        
        # Draw white cross
        cross_size = self.size//3
        # Horizontal line of cross
        pygame.draw.line(screen, WHITE,
                        (self.x - cross_size, self.y),
                        (self.x + cross_size, self.y), 3)
        # Vertical line of cross
        pygame.draw.line(screen, WHITE,
                        (self.x, self.y - cross_size),
                        (self.x, self.y + cross_size), 3)
    
    def get_rect(self):
        """
        Get rectangle representing healing item for collision detection
        Returns: pygame.Rect object
        """
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2,
                          self.size, self.size)


class Game:
    """
    Main game class that handles all game logic, rendering, and state
    """
    
    def __init__(self):
        # Create game window
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Bullet Hell Game")
        
        # Game timing
        self.clock = pygame.time.Clock()
        
        # Game state
        self.running = True
        self.game_over = False
        self.turn_based_mode = False  # Switch between bullet hell and turn-based
        
        # Initialize game objects
        self.reset_game()
    
    def reset_game(self):
        """
        Reset all game objects to starting state
        Called when starting new game or restarting after game over
        """
        # Create player in center-left of screen
        self.player = Player(100, SCREEN_HEIGHT // 2)
        
        # Create enemy bean in center-right of screen
        self.enemy = Enemy(SCREEN_WIDTH - 150, SCREEN_HEIGHT // 2 - 50)
        
        # Lists to hold all bullets and healing items
        self.bullets = []
        self.healing_items = []
        
        # Reset game state
        self.game_over = False
        self.turn_based_mode = False
    
    def spawn_bullet(self):
        """
        Randomly spawn a bullet from one of the four corners
        Bullet aims toward player's current position
        """
        # Choose random corner to spawn from
        corner = random.randint(0, 3)
        
        if corner == 0:  # Top-left corner
            start_x, start_y = 0, 0
        elif corner == 1:  # Top-right corner
            start_x, start_y = SCREEN_WIDTH, 0
        elif corner == 2:  # Bottom-left corner
            start_x, start_y = 0, SCREEN_HEIGHT
        else:  # Bottom-right corner
            start_x, start_y = SCREEN_WIDTH, SCREEN_HEIGHT
        
        # Target is player's center position
        target_x = self.player.x + self.player.size // 2
        target_y = self.player.y + self.player.size // 2
        
        # Create and add bullet to list
        bullet = Bullet(start_x, start_y, target_x, target_y)
        self.bullets.append(bullet)
    
    def spawn_healing_item(self):
        """
        Randomly spawn a healing item on the screen
        """
        # Random position on screen (not too close to edges)
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = random.randint(50, SCREEN_HEIGHT - 50)
        
        healing_item = HealingItem(x, y)
        self.healing_items.append(healing_item)
    
    def update_bullets(self):
        """
        Update all bullets and remove ones that are off-screen
        """
        # Update each bullet's position
        for bullet in self.bullets[:]:  # Use slice copy to modify list while iterating
            bullet.update()
            
            # Remove bullets that have gone off-screen
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
    
    def check_collisions(self):
        """
        Check for collisions between player and bullets/healing items
        """
        player_rect = self.player.get_rect()
        
        # Check bullet collisions
        for bullet in self.bullets[:]:
            if player_rect.colliderect(bullet.get_rect()):
                # Player hit by bullet - take damage and remove bullet
                self.player.take_damage(10)
                self.bullets.remove(bullet)
        
        # Check healing item collisions
        for healing_item in self.healing_items[:]:
            if player_rect.colliderect(healing_item.get_rect()):
                # Player collected healing item
                self.player.heal(HEAL_AMOUNT)
                self.healing_items.remove(healing_item)
    
    def draw_health_bar(self, entity, x, y, width, height, max_health):
        """
        Draw a health bar for any entity (player or enemy)
        entity: object with health and max_health attributes
        x, y: position to draw health bar
        width, height: size of health bar
        max_health: maximum health value for percentage calculation
        """
        # Calculate health percentage
        if max_health > 0:
            health_percentage = entity.health / max_health
        else:
            health_percentage = 0
        
        # Draw background (gray rectangle)
        pygame.draw.rect(self.screen, GRAY, (x, y, width, height))
        
        # Draw health (red rectangle, width based on health percentage)
        health_width = int(width * health_percentage)
        if health_width > 0:
            pygame.draw.rect(self.screen, RED, (x, y, health_width, height))
        
        # Draw border around health bar
        pygame.draw.rect(self.screen, BLACK, (x, y, width, height), 2)
    
    def draw_turn_based_ui(self):
        """
        Draw the turn-based combat interface
        """
        # Draw semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Draw combat options
        font = pygame.font.Font(None, 36)
        
        # Title
        title_text = font.render("TURN-BASED COMBAT", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Instructions
        font_small = pygame.font.Font(None, 24)
        instructions = [
            "Press SPACE to attack (10 damage)",
            "Press H to heal (20 HP)",
            "Press ESC to return to bullet hell"
        ]
        
        for i, instruction in enumerate(instructions):
            text = font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH//2, 200 + i * 30))
            self.screen.blit(text, text_rect)
    
    def handle_turn_based_input(self, keys_pressed):
        """
        Handle input during turn-based mode
        """
        # Attack enemy
        if keys_pressed[pygame.K_SPACE]:
            if self.enemy.is_alive():
                self.enemy.take_damage(PLAYER_DAMAGE)
                pygame.time.wait(200)  # Small delay to prevent rapid-fire
        
        # Heal player
        if keys_pressed[pygame.K_h]:
            self.player.heal(HEAL_AMOUNT)
            pygame.time.wait(200)  # Small delay to prevent rapid-fire
        
        # Exit turn-based mode
        if keys_pressed[pygame.K_ESCAPE]:
            self.turn_based_mode = False
    
    def draw(self):
        """
        Draw all game objects on the screen
        """
        # Clear screen with white background
        self.screen.fill(WHITE)
        
        # Draw game objects
        self.player.draw(self.screen)
        self.enemy.draw(self.screen)
        
        # Draw all bullets
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        # Draw all healing items
        for healing_item in self.healing_items:
            healing_item.draw(self.screen)
        
        # Draw health bars
        # Player health bar (top-left)
        self.draw_health_bar(self.player, 10, 10, 200, 20, PLAYER_MAX_HEALTH)
        
        # Enemy health bar (top-right)
        self.draw_health_bar(self.enemy, SCREEN_WIDTH - 210, 10, 200, 20, ENEMY_MAX_HEALTH)
        
        # Draw health bar labels
        font = pygame.font.Font(None, 24)
        player_label = font.render("Player Health", True, BLACK)
        self.screen.blit(player_label, (10, 35))
        
        enemy_label = font.render("Bean Health", True, BLACK)
        enemy_rect = enemy_label.get_rect()
        enemy_rect.topright = (SCREEN_WIDTH - 10, 35)
        self.screen.blit(enemy_label, enemy_rect)
        
        # Draw instructions
        font_small = pygame.font.Font(None, 20)
        instructions = [
            "WASD or Arrow Keys to move",
            "TAB to enter turn-based combat"
        ]
        
        for i, instruction in enumerate(instructions):
            text = font_small.render(instruction, True, BLACK)
            self.screen.blit(text, (10, SCREEN_HEIGHT - 60 + i * 25))
        
        # Draw turn-based UI if in that mode
        if self.turn_based_mode:
            self.draw_turn_based_ui()
        
        # Draw game over screen
        if self.game_over:
            self.draw_game_over()
    
    def draw_game_over(self):
        """
        Draw game over screen with restart instructions
        """
        # Draw semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Draw game over text
        font_large = pygame.font.Font(None, 72)
        font_medium = pygame.font.Font(None, 36)
        
        # Determine game over message
        if not self.player.is_alive():
            game_over_text = font_large.render("GAME OVER", True, RED)
            subtitle_text = font_medium.render("Your health reached zero!", True, WHITE)
        elif not self.enemy.is_alive():
            game_over_text = font_large.render("VICTORY!", True, GREEN)
            subtitle_text = font_medium.render("You defeated the bean!", True, WHITE)
        else:
            game_over_text = font_large.render("GAME OVER", True, RED)
            subtitle_text = font_medium.render("Game ended!", True, WHITE)
        
        # Center the text
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        
        self.screen.blit(game_over_text, game_over_rect)
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # Draw restart instruction
        restart_text = font_medium.render("Press R to restart or Q to quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
        self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        """
        Main game loop - handles events, updates game state, and draws everything
        """
        while self.running:
            # Handle events (keyboard input, window closing, etc.)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Handle key presses
                elif event.type == pygame.KEYDOWN:
                    if self.game_over:
                        # Game over screen controls
                        if event.key == pygame.K_r:
                            # Restart game
                            self.reset_game()
                        elif event.key == pygame.K_q:
                            # Quit game
                            self.running = False
                    else:
                        # In-game controls
                        if event.key == pygame.K_TAB:
                            # Toggle turn-based mode
                            self.turn_based_mode = not self.turn_based_mode
            
            # Only update game if not game over
            if not self.game_over:
                # Get currently pressed keys
                keys_pressed = pygame.key.get_pressed()
                
                if self.turn_based_mode:
                    # Handle turn-based combat
                    self.handle_turn_based_input(keys_pressed)
                else:
                    # Handle bullet hell mode
                    # Update player position
                    self.player.update(keys_pressed)
                    
                    # Randomly spawn bullets
                    if random.random() < BULLET_SPAWN_RATE:
                        self.spawn_bullet()
                    
                    # Randomly spawn healing items
                    if random.random() < HEAL_SPAWN_RATE:
                        self.spawn_healing_item()
                    
                    # Update all bullets
                    self.update_bullets()
                    
                    # Check for collisions
                    self.check_collisions()
                
                # Check for game over conditions
                if not self.player.is_alive() or not self.enemy.is_alive():
                    self.game_over = True
            
            # Draw everything
            self.draw()
            
            # Update display
            pygame.display.flip()
            
            # Control frame rate
            self.clock.tick(FPS)
        
        # Clean up and exit
        pygame.quit()
        sys.exit()


# Main execution
if __name__ == "__main__":
    """
    This is where the program starts when you run the file
    """
    # Create and run the game
    game = Game()
    game.run()