"""
Emotional Dedication to Mother & Ghanaian Culture

This is the HEART of Chopper Shoot.
Every bullet has meaning. Every mission is to come home.

Features:
- Slow fade-in with mother's Ewe lullaby
- Letter-by-letter text animation (cinematic)
- Ghana flag color glows (red, yellow, green)
- Black star (Ghana symbol)
- Adinkra symbol (Sankofa - learn from the past)
- Skip option with gentle fade-out
- Perfect emotional pacing
"""

import pygame
import math
import constants as c
from sound_manager import sound_manager

class DedicationScreen:
    """
    Emotional dedication screen featuring mother's Ewe lullaby
    
    Timeline:
    0-2s:    Black screen, lullaby fades in
    2-8s:    Text reveals letter-by-letter
    8-15s:   Full text visible, let emotion sink in
    15s+:    Player presses SPACE → fade out
    """
    
    def __init__(self, sound_manager):
        self.sound_manager = sound_manager
        
        # State management
        self.state = 'fade_in'  # 'fade_in', 'text_reveal', 'hold', 'fade_out', 'complete'
        self.timer = 0
        self.alpha = 0
        self.music_started = False
        
        # Timing (frames at 60 FPS)
        self.fade_in_duration = 120      # 2 seconds
        self.text_reveal_duration = 360  # 6 seconds (slow, emotional)
        self.hold_duration = 420         # 7 seconds minimum hold
        self.fade_out_duration = 120     # 2 seconds
        
        # Text reveal
        self.text_lines = [
            "",  # Empty line for spacing
            "For my mother",
            "who sang this lullaby in our village in the Volta Region, Ghana",
            "",
            '"It is because of my children that I am here"',
            "",
            "Every mission you fly,",
            "every enemy you fight,",
            "is to protect the ones waiting back home.",
            "",
            "Ewe lullaby performed by Mama D.D",
            "Anlo-Ewe, Ghana  🇬🇭",
            "",
            "Press SPACE when ready, pilot"
        ]
        
        self.revealed_chars = 0  # How many characters revealed
        self.total_chars = sum(len(line) for line in self.text_lines)
        self.char_reveal_speed = 2  # Characters per frame
        
        # Colors (Ghana flag: Red, Yellow, Green + Black Star)
        self.ghana_red = (206, 17, 38)
        self.ghana_yellow = (252, 209, 22)
        self.ghana_green = (0, 108, 71)
        self.ghana_black = (0, 0, 0)
        
        # Glow effect
        self.glow_phase = 0
        
        # Create text surfaces
        self.create_text_surfaces()
        
        # Stars for background (subtle night sky)
        self.create_stars()
    
    def create_stars(self):
        """Create subtle background stars (night sky)"""
        import random
        self.stars = []
        for _ in range(50):
            x = random.randint(0, c.SCREEN_WIDTH)
            y = random.randint(0, c.SCREEN_HEIGHT)
            size = random.randint(1, 2)
            brightness = random.randint(100, 200)
            twinkle_offset = random.random() * math.pi * 2
            self.stars.append({
                'x': x, 
                'y': y, 
                'size': size, 
                'brightness': brightness,
                'twinkle_offset': twinkle_offset
            })
    
    def create_text_surfaces(self):
        """Create text with different styles"""
        # Font styles
        self.fonts = {
            'title': pygame.font.SysFont('georgia', 42, italic=True),     # "For my mother"
            'quote': pygame.font.SysFont('georgia', 28, italic=True),     # The quote
            'body': pygame.font.SysFont('georgia', 24),                    # Main text
            'credit': pygame.font.SysFont('arial', 20, italic=True),      # Credits
            'prompt': pygame.font.SysFont('arial', 16)                     # Press SPACE
        }
        
        # Assign styles to each line
        self.line_styles = [
            None,           # Empty
            'title',        # For my mother
            'body',         # who sang...
            None,           # Empty
            'quote',        # Quote
            None,           # Empty
            'body',         # Every mission...
            'body',         # every enemy...
            'body',         # is to protect...
            None,           # Empty
            'credit',       # Ewe lullaby performed
            'credit',       # Anlo-Ewe, Ghana
            None,           # Empty
            'prompt'        # Press SPACE
        ]
        
        # Calculate positions (centered, with proper spacing)
        self.line_positions = []
        start_y = 120
        line_spacing = 35
        
        for i, line in enumerate(self.text_lines):
            style = self.line_styles[i]
            if style is None or line == "":
                self.line_positions.append(None)
            else:
                y = start_y + i * line_spacing
                self.line_positions.append(y)
    
    def draw_ghana_star(self, surface, x, y, size, alpha):
        """Draw Ghana's black star (5-pointed)"""
        points = []
        for i in range(10):
            angle = i * 36 - 90  # Start from top
            radius = size if i % 2 == 0 else size * 0.4
            px = x + radius * math.cos(math.radians(angle))
            py = y + radius * math.sin(math.radians(angle))
            points.append((px, py))
        
        # Create star surface with alpha
        star_surface = pygame.Surface((size * 3, size * 3), pygame.SRCALPHA)
        adjusted_points = [(p[0] - x + size * 1.5, p[1] - y + size * 1.5) for p in points]
        pygame.draw.polygon(star_surface, (*self.ghana_black, alpha), adjusted_points)
        
        surface.blit(star_surface, (x - size * 1.5, y - size * 1.5))
    
    def draw_sankofa_symbol(self, surface, x, y, size, alpha):
        """Draw simplified Sankofa bird (Adinkra symbol - learn from the past)"""
        # Simplified version: heart with a line through it
        symbol_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        
        color_with_alpha = (*self.ghana_yellow, alpha)
        
        # Draw stylized bird shape
        center_x, center_y = size, size
        
        # Body (circle)
        pygame.draw.circle(symbol_surface, color_with_alpha, (center_x, center_y), size // 3)
        
        # Head (small circle)
        pygame.draw.circle(symbol_surface, color_with_alpha, (center_x, center_y - size // 2), size // 5)
        
        # Tail going back (represents looking back)
        tail_points = [
            (center_x, center_y),
            (center_x - size // 2, center_y + size // 3),
            (center_x - size // 3, center_y + size // 2)
        ]
        pygame.draw.lines(symbol_surface, color_with_alpha, False, tail_points, 3)
        
        surface.blit(symbol_surface, (x - size, y - size))
    
    def draw_ghana_flag_glow(self, surface, x, y, text_width, text_height, alpha, glow_intensity):
        """Draw subtle Ghana flag color glow around text"""
        if alpha < 128:  # Only glow when text is visible enough
            return
        
        glow_offset = 3
        colors = [self.ghana_red, self.ghana_yellow, self.ghana_green]
        
        for i, color in enumerate(colors):
            angle = self.glow_phase + (i * 120)  # Spread colors evenly
            offset_x = math.cos(math.radians(angle)) * glow_offset
            offset_y = math.sin(math.radians(angle)) * glow_offset
            
            glow_alpha = int(glow_intensity * alpha / 255)
            glow_color = (*color, glow_alpha)
            
            # Create glow surface
            glow_surface = pygame.Surface((text_width + 20, text_height + 20), pygame.SRCALPHA)
            glow_rect = pygame.Rect(10, 10, text_width, text_height)
            
            # Draw soft glow
            for thickness in range(3, 0, -1):
                alpha_step = glow_alpha // (4 - thickness)
                pygame.draw.rect(glow_surface, (*color, alpha_step), 
                               glow_rect.inflate(thickness * 4, thickness * 4), 
                               thickness)
            
            surface.blit(glow_surface, (x + offset_x - 10, y + offset_y - 10))
    
    def update(self):
        """Update dedication screen state"""
        self.timer += 1
        self.glow_phase = (self.glow_phase + 1) % 360
        
        # STATE: FADE IN (black screen, music starts)
        if self.state == 'fade_in':
            # Start music once
            if not self.music_started:
                self.sound_manager.play_music(
                    './helicopter-shoot/sounds/mother_lullaby.wav',  # YOUR MOM'S LULLABY
                    loops=0  # Play once, don't loop
                )
                self.music_started = True
            
            # Fade in alpha
            progress = self.timer / self.fade_in_duration
            self.alpha = int(100 * progress)  # Start at low alpha
            
            if self.timer >= self.fade_in_duration:
                self.state = 'text_reveal'
                self.timer = 0
        
        # STATE: TEXT REVEAL (letter-by-letter like a typewriter)
        elif self.state == 'text_reveal':
            self.revealed_chars += self.char_reveal_speed
            
            # Fade in alpha during reveal
            progress = min(1.0, self.timer / self.text_reveal_duration)
            self.alpha = int(100 + (155 * progress))  # 100 -> 255
            
            if self.revealed_chars >= self.total_chars:
                self.state = 'hold'
                self.timer = 0
                self.alpha = 255
        
        # STATE: HOLD (let emotion sink in)
        elif self.state == 'hold':
            # Full brightness, gentle breathing effect
            breath = math.sin(self.timer / 30) * 10
            self.alpha = int(245 + breath)
            
            # Auto-advance after hold duration (optional)
            # if self.timer >= self.hold_duration:
            #     self.state = 'fade_out'
            #     self.timer = 0
        
        # STATE: FADE OUT (player pressed SPACE)
        elif self.state == 'fade_out':
            progress = self.timer / self.fade_out_duration
            self.alpha = int(255 * (1 - progress))
            
            # Fade out music
            current_volume = 0.7 * (1 - progress)
            self.sound_manager.set_music_volume(current_volume)
            
            if self.timer >= self.fade_out_duration:
                self.sound_manager.stop_music()
                self.sound_manager.set_music_volume(0.7)  # Reset volume
                self.state = 'complete'
                return True
        
        return False  # Not complete yet
    
    def draw(self, screen):
        """Draw the dedication screen"""
        # Black background
        screen.fill((5, 5, 15))  # Very dark blue-black (night sky)
        
        # Draw twinkling stars
        for star in self.stars:
            twinkle = math.sin(self.timer / 30 + star['twinkle_offset'])
            alpha = int(star['brightness'] + twinkle * 50)
            alpha = max(50, min(255, alpha))
            alpha = int(alpha * (self.alpha / 255))  # Match screen fade
            
            color = (255, 255, 255, alpha)
            star_surface = pygame.Surface((star['size'] * 2, star['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(star_surface, color, (star['size'], star['size']), star['size'])
            screen.blit(star_surface, (star['x'], star['y']))
        
        # Draw Ghana black star (top right corner)
        if self.alpha > 50:
            star_size = 25
            self.draw_ghana_star(screen, c.SCREEN_WIDTH - 60, 40, star_size, self.alpha)
        
        # Draw Sankofa symbol (bottom left corner)
        if self.alpha > 50:
            sankofa_size = 30
            self.draw_sankofa_symbol(screen, 50, c.SCREEN_HEIGHT - 50, sankofa_size, self.alpha)
        
        # Draw text with reveal effect
        char_count = 0
        
        for i, line in enumerate(self.text_lines):
            if self.line_positions[i] is None or line == "":
                continue
            
            style = self.line_styles[i]
            font = self.fonts[style]
            y_pos = self.line_positions[i]
            
            # Determine color based on line type
            if style == 'title':
                base_color = self.ghana_yellow
            elif style == 'quote':
                base_color = (255, 220, 220)  # Soft pink
            elif style == 'credit':
                base_color = self.ghana_green
            elif style == 'prompt':
                base_color = (150, 150, 150)  # Gray
            else:
                base_color = (240, 240, 240)  # Off-white
            
            # Calculate how much of this line to show
            revealed_in_this_line = max(0, self.revealed_chars - char_count)
            visible_text = line[:revealed_in_this_line]
            
            if visible_text:
                # Render text
                text_surface = font.render(visible_text, True, base_color)
                text_surface.set_alpha(self.alpha)
                text_rect = text_surface.get_rect(center=(c.SCREEN_WIDTH // 2, y_pos))
                
                # Draw Ghana flag glow for important lines
                if style in ['title', 'quote'] and self.alpha > 128:
                    glow_intensity = 60 + math.sin(self.glow_phase / 20) * 30
                    self.draw_ghana_flag_glow(
                        screen, 
                        text_rect.x, 
                        text_rect.y,
                        text_rect.width,
                        text_rect.height,
                        self.alpha,
                        glow_intensity
                    )
                
                # Draw text
                screen.blit(text_surface, text_rect)
            
            char_count += len(line)
        
        # Cursor effect (blinking underscore at end of revealed text)
        if self.state == 'text_reveal' and self.timer % 30 < 15:
            cursor_font = self.fonts['body']
            cursor = cursor_font.render('_', True, (200, 200, 200))
            cursor.set_alpha(self.alpha)
            
            # Find last revealed line position
            last_line_idx = min(len(self.text_lines) - 1, 
                               sum(len(line) for line in self.text_lines[:8]))
            
            # Draw cursor at a reasonable position
            cursor_y = 350
            cursor_x = c.SCREEN_WIDTH // 2 + 100
            screen.blit(cursor, (cursor_x, cursor_y))
    
    def skip(self):
        """Player presses SPACE to skip"""
        if self.state in ['fade_in', 'text_reveal', 'hold']:
            self.state = 'fade_out'
            self.timer = 0
    
    def reset(self):
        """Reset for replay"""
        self.state = 'fade_in'
        self.timer = 0
        self.alpha = 0
        self.revealed_chars = 0
        self.music_started = False

pygame.init()
screen = pygame.display.set_mode((1000, 600))
clock = pygame.time.Clock()
running = True

dedication = DedicationScreen(sound_manager)

while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        dedication.create_stars()
        dedication.update()
        dedication.draw(screen)

    pygame.display.update()
pygame.quit()