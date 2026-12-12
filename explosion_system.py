import pygame
import random
import math
from constants import SCREEN_WIDTH, SCREEN_HEIGHT

class Explosion(pygame.sprite.Sprite):
    """
    Animated explosion effect
    
    TEACHING NOTES:
    ---------------
    This is a "temporary sprite" - it exists briefly, plays animation, then deletes itself.
    
    Animation Process:
    1. Load all frames (images)
    2. Display frame 0
    3. Wait X milliseconds
    4. Display frame 1
    5. Repeat until last frame
    6. Delete sprite (self.kill())
    
    This is how ALL game animations work (walking, attacking, etc.)
    """
    
    def __init__(self, x, y, size='medium', explosion_type='normal'):
        """
        Create an explosion animation
        
        PARAMETERS:
        -----------
        x, y: Position on screen
        size: 'small', 'medium', 'large' (affects scale)
        explosion_type: 'normal', 'boss', 'player' (affects color/style)
        
        LEARNING: Constructor (__init__) is called ONCE when explosion is created
        """
        pygame.sprite.Sprite.__init__(self)
        
        self.x = x
        self.y = y
        self.size = size
        self.explosion_type = explosion_type
        
        # ANIMATION VARIABLES
        # -------------------
        # frame_index: Which frame we're currently showing (0, 1, 2, 3...)
        # animation_speed: How fast to play (lower = faster)
        # frame_counter: Counts frames before switching to next image
        
        self.frame_index = 0
        self.animation_speed = 3  # Change frame every 3 game frames
        self.frame_counter = 0
        
        # Load explosion frames (images)
        self.frames = self.load_explosion_frames()
        
        # Start with first frame
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        
        # Play explosion sound
        self.play_explosion_sound()
    
    def load_explosion_frames(self):
        """
        Load explosion animation frames
        
        TEACHING NOTES:
        ---------------
        Option 1: Load from sprite sheet (multiple frames in one image)
        Option 2: Load individual images (explosion_0.png, explosion_1.png...)
        Option 3: Generate programmatically (circles that grow/fade)
        
        We'll use Option 3 (procedural) so your game works without image files!
        Real games use Option 1 for better quality.
        """
        frames = []
        
        # Size mapping
        sizes = {
            'small': 30,
            'medium': 50,
            'large': 80
        }
        base_size = sizes.get(self.size, 50)
        
        # Color based on type
        if self.explosion_type == 'boss':
            colors = [(255, 100, 0), (255, 150, 0), (255, 200, 0), (255, 255, 100)]  # Orange to yellow
        elif self.explosion_type == 'player':
            colors = [(255, 0, 0), (255, 100, 100), (200, 200, 200), (100, 100, 100)]  # Red to gray
        else:  # normal
            colors = [(255, 150, 0), (255, 200, 50), (255, 255, 150), (200, 200, 200)]  # Fire colors
        
        # PROCEDURAL ANIMATION: Create 8 frames
        # Frame 0: Small and bright (impact)
        # Frame 7: Large and faded (dissipating)
        num_frames = 8
        
        for i in range(num_frames):
            # Calculate size (grows then shrinks slightly)
            if i < 4:
                size = base_size + (i * 10)  # Expanding
            else:
                size = base_size + 40 - ((i - 4) * 8)  # Contracting
            
            # Create surface with transparency
            frame = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            
            # Calculate alpha (transparency) - fades out over time
            alpha = int(255 * (1 - i / num_frames))
            
            # Pick color based on frame
            color_index = min(i // 2, len(colors) - 1)
            color = colors[color_index]
            
            # Draw multiple circles for "layered" effect
            # Outer circle (darker)
            outer_color = (*color, alpha // 2)
            pygame.draw.circle(frame, outer_color, (size, size), size)
            
            # Middle circle
            mid_color = (*color, alpha)
            pygame.draw.circle(frame, mid_color, (size, size), int(size * 0.7))
            
            # Inner circle (brightest)
            inner_color = (255, 255, 255, alpha)
            pygame.draw.circle(frame, inner_color, (size, size), int(size * 0.3))
            
            frames.append(frame)
        
        return frames
    
    def play_explosion_sound(self):
        """
        Play explosion sound effect
        
        TEACHING NOTES:
        ---------------
        Sound design matters! Different explosions should sound different:
        - Small: Light "pop"
        - Medium: Standard explosion
        - Large/Boss: Deep "boom" with reverb
        """
        try:
            from sound_manager import sound_manager
            sound_manager.play_sound('explosion')
        except:
            pass  # Sound not loaded yet
    
    def update(self):
        """
        Update animation every frame
        
        TEACHING NOTES:
        ---------------
        This is called 60 times per second (60 FPS).
        
        Animation Logic:
        1. Increment frame_counter
        2. When counter reaches animation_speed, switch to next frame
        3. When we reach last frame, delete sprite
        
        This is the STANDARD animation pattern used in all games!
        """
        self.frame_counter += 1
        
        # Time to switch to next frame?
        if self.frame_counter >= self.animation_speed:
            self.frame_counter = 0
            self.frame_index += 1
            
            # Animation finished?
            if self.frame_index >= len(self.frames):
                self.kill()  # Remove sprite from all groups
            else:
                # Update to next frame
                old_center = self.rect.center
                self.image = self.frames[self.frame_index]
                self.rect = self.image.get_rect()
                self.rect.center = old_center  # Keep centered


class ExplosionParticle(pygame.sprite.Sprite):
    """
    Individual particle/spark for explosion
    
    TEACHING NOTES:
    ---------------
    Particles add "juice" to explosions:
    - Sparks flying out
    - Smoke trailing
    - Debris pieces
    
    Each particle:
    - Spawns at explosion center
    - Flies outward in random direction
    - Fades out over time
    - Falls with gravity
    
    Pro games spawn 20-50 particles per explosion!
    """
    
    def __init__(self, x, y, color, speed, angle):
        """
        Create a flying particle
        
        PARAMETERS:
        -----------
        x, y: Starting position
        color: RGB tuple
        speed: How fast it flies
        angle: Direction in degrees (0 = right, 90 = up, etc.)
        """
        pygame.sprite.Sprite.__init__(self)
        
        self.x = float(x)
        self.y = float(y)
        self.color = color
        
        # Calculate velocity from angle and speed
        # MATH LESSON: Convert polar coordinates (angle, speed) to Cartesian (vx, vy)
        self.vx = speed * math.cos(math.radians(angle))
        self.vy = speed * math.sin(math.radians(angle))
        
        # Physics
        self.gravity = 0.2  # Particles fall
        self.friction = 0.98  # Slow down over time
        
        # Visual
        self.size = random.randint(2, 4)
        self.lifetime = random.randint(20, 40)  # Frames until death
        self.age = 0
        
        # Create image
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (self.size, self.size), self.size)
        
        self.rect = self.image.get_rect()
        self.rect.center = (int(self.x), int(self.y))
    
    def update(self):
        """
        Update particle physics
        
        TEACHING NOTES:
        ---------------
        Simple physics simulation:
        1. Apply gravity to vertical velocity
        2. Apply friction to both velocities (air resistance)
        3. Update position
        4. Fade out over time
        5. Die when lifetime expires
        """
        # Age the particle
        self.age += 1
        
        if self.age >= self.lifetime:
            self.kill()
            return
        
        # Physics
        self.vy += self.gravity  # Gravity pulls down
        self.vx *= self.friction  # Friction slows down
        self.vy *= self.friction
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (int(self.x), int(self.y))
        
        # Fade out (alpha decreases over time)
        alpha = int(255 * (1 - self.age / self.lifetime))
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        particle_color = (*self.color, alpha)
        pygame.draw.circle(self.image, particle_color, (self.size, self.size), self.size)