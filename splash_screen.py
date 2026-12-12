"""
splash_screen.py - Professional Credits & Splash Screen System

Teaches:
1. Fade-in/fade-out effects
2. Timed screen transitions
3. Professional presentation
4. Industry-standard credits flow

Usage:
    Add SPLASH screen state before LOGO_SCREEN
"""

import pygame
import constants as c

class SplashScreen:
    """
    Handles the opening splash screen with credits
    
    Flow:
    1. Studio/Developer name fades in
    2. Holds for 2 seconds
    3. Fades out
    4. Game logo appears
    """
    
    def __init__(self):
        # Timing (in frames at 60 FPS)
        self.fade_in_duration = 60      # 1 second
        self.hold_duration = 120        # 2 seconds
        self.fade_out_duration = 60     # 1 second
        
        # State tracking
        self.state = 'fade_in'  # 'fade_in', 'hold', 'fade_out', 'complete'
        self.timer = 0
        self.alpha = 0  # Transparency: 0 = invisible, 255 = fully visible
        
        # Credits data 
        self.credits = {
            'studio': 'Sako Studios',
            'developer': 'Made by: Jude Makafui Kumah',
            'team': [
                'Programming: Jude Makafui Kumah',
                'Art: Gidimadjor Jerry John',
                'Music: Mama D.D'
            ]
        }
        
        # Create text surfaces
        self.create_text_surfaces()
    
    def create_text_surfaces(self):
        """Create all text surfaces for the splash screen"""
        # Main developer text (big and bold)
        font_large = pygame.font.SysFont('arialblack', 48)
        font_medium = pygame.font.SysFont('arial', 24)
        font_small = pygame.font.SysFont('arial', 18)
        
        # Studio name (biggest)
        self.studio_text = font_large.render(
            self.credits['studio'], 
            True, 
            c.WHITE
        )
        self.studio_rect = self.studio_text.get_rect(
            center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT // 2 - 50)
        )
        
        # Developer credit
        self.dev_text = font_medium.render(
            self.credits['developer'],
            True,
            c.NICEBLUE
        )
        self.dev_rect = self.dev_text.get_rect(
            center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT // 2 + 30)
        )
        
        # Team credits (smaller, at bottom)
        self.team_surfaces = []
        y_offset = c.SCREEN_HEIGHT - 150
        for credit in self.credits['team']:
            text = font_small.render(credit, True, c.GRAY)
            rect = text.get_rect(center=(c.SCREEN_WIDTH // 2, y_offset))
            self.team_surfaces.append((text, rect))
            y_offset += 25
    
    def update(self):
        """
        Update the splash screen state
        
        Returns: True if splash is complete, False otherwise
        """
        self.timer += 1
        
        if self.state == 'fade_in':
            # Gradually increase alpha (fade in)
            progress = self.timer / self.fade_in_duration
            self.alpha = int(255 * progress)
            
            if self.timer >= self.fade_in_duration:
                self.state = 'hold'
                self.timer = 0
                self.alpha = 255
        
        elif self.state == 'hold':
            # Hold at full visibility
            if self.timer >= self.hold_duration:
                self.state = 'fade_out'
                self.timer = 0
        
        elif self.state == 'fade_out':
            # Gradually decrease alpha (fade out)
            progress = self.timer / self.fade_out_duration
            self.alpha = int(255 * (1 - progress))
            
            if self.timer >= self.fade_out_duration:
                self.state = 'complete'
                return True  # Splash complete!
        
        return False  # Splash still running
    
    def draw(self, screen):
        """Draw the splash screen"""
        # Black background
        screen.fill(c.BLACK)
        
        # Create copies with alpha applied
        studio_copy = self.studio_text.copy()
        studio_copy.set_alpha(self.alpha)
        
        dev_copy = self.dev_text.copy()
        dev_copy.set_alpha(self.alpha)
        
        # Draw main texts
        screen.blit(studio_copy, self.studio_rect)
        screen.blit(dev_copy, self.dev_rect)
        
        # Draw team credits (only during hold and fade_out)
        if self.state in ['hold', 'fade_out']:
            for text, rect in self.team_surfaces:
                text_copy = text.copy()
                text_copy.set_alpha(self.alpha)
                screen.blit(text_copy, rect)
        
        # Skip hint (small text at bottom)
        if self.state != 'complete':
            skip_font = pygame.font.SysFont('arial', 12)
            skip_text = skip_font.render(
                'Press SPACE to skip', 
                True, 
                (100, 100, 100)
            )
            skip_rect = skip_text.get_rect(
                center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT - 30)
            )
            screen.blit(skip_text, skip_rect)
    
    def skip(self):
        """Allow player to skip the splash screen"""
        self.state = 'complete'


class CreditsScreen:
    """
    Full credits screen (accessible from main menu)
    Shows all contributors in a scrolling format
    """
    
    def __init__(self):
        self.scroll_speed = 1
        self.scroll_y = c.SCREEN_HEIGHT
        
        # Full credits
        self.credits_data = [
            ('CHOPPER SHOOT', 'title'),
            ('', 'space'),
            ('Game Design & Programming', 'header'),
            ('Jude Makafui Kumah', 'name'),
            ('', 'space'),
            ('Art & Graphics', 'header'),
            ('Gidimadjor Jerry John', 'name'),
            ('', 'space'),
            ('Music & Sound', 'header'),
            ('Mama D.D', 'name'),
            ('', 'space'),
            ('Special Thanks', 'header'),
            ('Beta Testers', 'name'),
            ('Community', 'name'),
            ('', 'space'),
            ('Built with Python & Pygame', 'small'),
            (f'© {pygame.time.get_ticks() // 1000 // 31536000 + 1970} Your Studio', 'small'),
        ]
        
        self.create_credit_surfaces()
    
    def create_credit_surfaces(self):
        """Create text surfaces for credits"""
        fonts = {
            'title': pygame.font.SysFont('arialblack', 64),
            'header': pygame.font.SysFont('arialblack', 32),
            'name': pygame.font.SysFont('arial', 24),
            'small': pygame.font.SysFont('arial', 16),
        }
        
        colors = {
            'title': c.YELLOW,
            'header': c.NICEBLUE,
            'name': c.WHITE,
            'small': c.GRAY,
        }
        
        self.surfaces = []
        y_pos = 0
        
        for text, style in self.credits_data:
            if style == 'space':
                y_pos += 40
                continue
            
            font = fonts[style]
            color = colors[style]
            surface = font.render(text, True, color)
            rect = surface.get_rect(center=(c.SCREEN_WIDTH // 2, y_pos))
            
            self.surfaces.append((surface, rect))
            y_pos += surface.get_height() + 20
        
        self.total_height = y_pos
    
    def update(self):
        """Scroll credits upward"""
        self.scroll_y -= self.scroll_speed
        
        # Reset if scrolled past end
        if self.scroll_y < -self.total_height:
            self.scroll_y = c.SCREEN_HEIGHT
    
    def draw(self, screen):
        """Draw scrolling credits"""
        screen.fill(c.BLACK)
        
        for surface, rect in self.surfaces:
            # Apply scroll offset
            draw_rect = rect.copy()
            draw_rect.y += int(self.scroll_y)
            
            # Only draw if on screen
            if -50 < draw_rect.y < c.SCREEN_HEIGHT + 50:
                screen.blit(surface, draw_rect)
        
        # ESC to exit hint
        hint_font = pygame.font.SysFont('arial', 14)
        hint = hint_font.render('Press ESC to return', True, c.WHITE)
        screen.blit(hint, (10, c.SCREEN_HEIGHT - 30))
    
    def reset(self):
        """Reset scroll position"""
        self.scroll_y = c.SCREEN_HEIGHT