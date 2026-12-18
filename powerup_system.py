"""
Professional Power-Up System

Features:
1. Collectible power-ups
2. Temporary and permanent upgrades
3. Visual effects
4. Power-up shop between levels
"""

import pygame
import constants as con
import groups as g

class PowerUp(pygame.sprite.Sprite):
    """
    Docstring for PowerUp

    Power-up types:
        - rapid_fire: Faster shooting
        - shield: Temporary invincibility
        - double damage: 2x damage
        - spread_shot: Shoot 3 bullets at once
        - health_boost: Max health increase
    """

    def __init__(self, x, y, powerup_type):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.powerup_type = powerup_type
        self.duration = 600 # 10 seconds aat 60 FPS

        # Load image or create colored box
        self.image = self.create_powerup_image(powerup_type)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        # Animation 
        self.float_offset = 0
        self.float_speed = 0.1
        self.rotation = 0

    def create_powerup_image(self, powerup_type):
        """Create visual for power-up"""
        size = 30
        surface = pygame.Surface((size, size), pygame.SRCALPHA)

        colors = {
            'rapid_fire': (255, 165, 0), # Orange
            'shield': (0, 191, 255), # Blue
            'double_damage': (255, 0, 0), # Red
            'spread_shot': (138, 43, 226), # Purple
            'health_boost': (0, 255, 0), # Green
            'speed_boost': (255, 255, 0), # Yellow
        }

        # Return the value of key if key is in dictionary
        color = colors.get(powerup_type, (255, 255, 255))

        # Draw circle
        pygame.draw.circle(surface, color, (size // 2, size // 2), size // 2)
        pygame.draw.circle(surface, (255, 255, 255), (size // 2, size // 2), size // 2, 2)

        # Draw icon (letter)
        font = pygame.font.SysFont('arialblack', 16)
        icons = {
            'rapid_fire': 'R',
            'shield': 'S',
            'double_damage': 'D',
            'spread_shot': 'M', # Multi-shot
            'health_boost': '+',
            'speed_boost': '>',
        }

        text = font.render(icons.get(powerup_type, '?'), True, (0, 0, 0))
        text_rect = text.get_rect(center=(size // 2, size // 2))
        surface.blit(text, text_rect)

        return surface
    
    def update(self):
        """Animate power-up"""
        # FLoating animation
        self.float_offset += self.float_speed
        self.rect.y = self.y + (pygame.math.Vector2(0, 5).rotate(self.float_offset * 10).y)

        # Rotation
        self.rotation += 2
        if self.rotation >= 360:
            self.rotation = 0

        # Move with scroll
        self.rect.x -= 2 # Match scroll speed

        # Remove if off screen
        if self.rect.right < 0:
            self.kill()

    def apply(self, player):
        """Apply power-up effect to player"""
        if self.powerup_type == 'rapid_fire':
            player.rapid_fire_timer = self.duration
            player.shoot_cooldown_modifier = 0.5 # Shoot twice as fast
            return "RAPID FIRE!"
        
        elif self.powerup_type == 'shield':
            player.shield_timer = self.duration
            player.invincible = True
            return "SHIELD ACTIVE!"
        
        elif self.powerup_type == 'double_damage':
            player.double_damage_timer = self.duration
            player.damage_multiplier = 2
            return "DOUBLE DAMAGE!"

        elif self.powerup_type == 'spread_shot':
            player.spread_shot_timer = self.duration
            player.spread_shot = True
            return "SPREAD_SHOT!"

        elif self.powerup_type == 'health_boost':
            player.max_health += 25
            player.health = min(player.health + 50, player.max_health)
            return "MAX HEALTH +25!"
        
        elif self.powerup_type == 'speed_boost':
            player.speed_boost_timer = self.duration
            player.speed += 3
            return "SPEED BOOST!"
        
        return "POWER UP!"
    

class PowerUpManager:
    """Manages active power-ups and their timers"""

    def __init__(self):
        self.active_powerups = {}
        self.notifications = []

    def update(self, player):
        """Update all active power-up timers"""
        # Rapid Fire
        if hasattr(player, 'rapid_fire_timer') and player.rapid_fire_timer > 0:
            player.rapid_fire_timer -= 1
            if player.rapid_fire_timer == 0:
                player.shoot_cooldown_modifier = 1.0
                self.add_notification("Rapid Fire Ended")

        # Shield
        if hasattr(player, 'shield_timer') and player.shield_timer > 0:
            player.shield_timer -= 1
            if player.shield_timer == 0:
                player.invincible = False
                self.add_notification("Shield Ended")

        # Double Damage
        if hasattr(player, 'double_damage_timer') and player.double_damage_timer > 0:
            player.double_damage_timer -= 1
            if player.double_damage_timer == 0:
                player.damage_multiplier = 1
                self.add_notification("Double Damage Ended")

        # Spread Shot
        if hasattr(player, 'spread_shot_timer') and player.spread_shot_timer > 0:
            player.spread_shot_timer -= 1
            if player.spread_shot_timer == 0:
                player.spread_shot = False
                self.add_notification("Spread Shot Ended")

        if hasattr(player, 'speed_boost_timer') and player.speed_boost_timer > 0:
            player.speed_boost_timer -= 1
            if player.speed_boost_timer == 0:
                player.speed += 3
                player.speed_boost_timer = self.duration
                self.add_notification("Speed Boost Ended")

        # Update notifications
        self.notifications = [(text, timer -1) for text, timer in self.notifications if timer > 1]

    def add_notification(self, text):
        """Add a notification message"""
        self.notifications.append((text, 120)) # Show for 2 seconds

    def draw_hud(self, screen, player):
        """Draw active power-ups HUD"""
        hud_x = con.SCREEN_WIDTH - 150
        hud_y = 100

        font = pygame.font.SysFont('arial', 12)
        # Active power-ups
        if hasattr(player, 'rapid_fire_timer') and player.rapid_fire_timer > 0:
            self.draw_powerup_icon(screen, 'Rapid Fire', player.rapid_fire_timer, hud_x, hud_y, (255, 165, 0))
            hud_y += 30

        if hasattr(player, 'shield_timer') and player.shield_timer > 0:
            self.draw_powerup_icon(screen, 'Shield', player.shield_timer, hud_x, hud_y, (0, 191, 255))
            hud_y += 30

        if hasattr(player, 'double_damage_timer') and player.double_damage_timer > 0:
            self.draw_powerup_icon(screen, 'Double DMG', player.double_damage_timer, hud_x, hud_y, (255, 0, 0))
            hud_y += 30

        if hasattr(player, 'spread_shot_timer') and player.spread_shot_timer > 0:
            self.draw_powerup_icon(screen, 'Spread', player.spread_shot_timer, hud_x, hud_y, (138, 43, 226))
            hud_y += 30

        # Notifications
        notif_y = con.SCREEN_HEIGHT // 2
        for text, timer in self.notifications:
            alpha = min(255, timer * 2)
            notif_font = pygame.font.SysFont('arialblack', 18)
            notif_text = notif_font.render(text, True, (255, 255, 0))
            notif_surface = pygame.Surface((notif_text.get_width() + 20, notif_text.get_height() + 10))
            notif_surface.set_alpha(alpha)
            notif_surface.fill((0, 0, 0))
            screen.blit(notif_surface, (con.SCREEN_WIDTH // 2 - notif_text.get_width() // 2 - 10, notif_y))
            screen.blit(notif_text, (con.SCREEN_WIDTH // 2 - notif_text.get_width() // 2, notif_y + 5))
            notif_y += 30

    def draw_powerup_icon(self, screen, name, timer, x, y, color):
        """Draw single power-up icon with timer"""
        # Background
        pygame.draw.rect(screen, (0, 0, 0, 180), (x, y, 140, 25))
        pygame.draw.rect(screen, color, (x, y, 140, 25), 2)

        # Text 
        font = pygame.font.SysFont('arial', 12)
        text = font.render(f'{name}: {timer // 60}s', True, color)
        screen.blit(text, (x + 5, y + 5))

        # Timer bar
        bar_width = int((timer / 600) * 130)
        pygame.draw.rect(screen, color, (x + 5, y + 20, bar_width, 3))



# Initialize global power-up manger
powerup_manager = PowerUpManager()

