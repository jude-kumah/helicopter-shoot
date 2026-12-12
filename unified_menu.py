"""
unified_menu.py - Professional Menu System (touch + keyboard, web-safe)

Handles:
- Main Menu
- Pause Menu
- Settings
- Level Select hint

Changes for web/phone:
- Uses the bundled font (SysFont does not exist in browsers/phones)
- Fonts and text are created ONCE and cached (not every frame)
- Menu items and volume bars can be tapped (see handle_tap)
- Exit Game is hidden on web/Android (a browser tab can't "exit")
- Arrow glyphs are drawn as shapes (the font has no ► or emoji)
"""

import sys
import math
import random
import pygame
import constants as c

FONT_PATH = 'assets/fonts/game.ttf'
IS_WEB_OR_MOBILE = sys.platform in ('emscripten', 'android')


class UnifiedMenu:
    """
    One menu system to rule them all!

    Modes:
    - 'main' = Main menu
    - 'pause' = Pause menu
    - 'settings' = Settings submenu (works for both)
    """

    # Layout (shared by drawing AND tapping, so they always match)
    START_Y = 260
    SPACING = 70
    SETTINGS_START_Y = 260
    SETTINGS_SPACING = 120
    BAR_WIDTH = 400
    BAR_HEIGHT = 25

    def __init__(self):
        # Current mode
        self.mode = 'main'  # 'main', 'pause', 'settings'

        # Menu options (changes based on mode)
        self.main_options = [
            'Start Campaign',
            'Level Select',
            'Settings',
        ]
        if not IS_WEB_OR_MOBILE:
            self.main_options.append('Exit Game')

        self.pause_options = [
            'Resume',
            'Restart Level',
            'Settings',
            'Main Menu'
        ]

        self.current_options = self.main_options
        self.selected = 0

        # Fonts (created once)
        self.title_font = pygame.font.Font(FONT_PATH, 64)
        self.glow_font = pygame.font.Font(FONT_PATH, 66)
        self.option_font = pygame.font.Font(FONT_PATH, 32)
        self.option_font_big = pygame.font.Font(FONT_PATH, 36)
        self.hint_font = pygame.font.Font(FONT_PATH, 18)
        self.small_font = pygame.font.Font(FONT_PATH, 14)
        self._text_cache = {}

        # Colors
        self.selected_color = c.YELLOW
        self.normal_color = c.WHITE
        self.title_color = c.NICEBLUE
        self.bg_color = (10, 10, 30)  # Dark blue-black

        # Settings
        self.in_settings = False
        self.settings_selected = 0
        self.music_volume = 0.7
        self.sfx_volume = 0.8

        # Pause overlay (made once)
        self._overlay = pygame.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
        self._overlay.set_alpha(200)
        self._overlay.fill((5, 5, 15))

        # Animation
        self.pulse_timer = 0
        self.star_particles = self.create_stars()

    # ------------------------------------------------------------ helpers
    def _text(self, font, text, color):
        """Render text once, then reuse it (rendering every frame is slow on the web)"""
        key = (id(font), text, tuple(color))
        surf = self._text_cache.get(key)
        if surf is None:
            surf = font.render(text, True, color)
            self._text_cache[key] = surf
        return surf

    def _arrow(self, screen, cx, cy, size, color, flip=False):
        """Little triangle selector (replaces the ► character)"""
        if flip:
            points = [(cx + size, cy - size), (cx + size, cy + size), (cx - size, cy)]
        else:
            points = [(cx - size, cy - size), (cx - size, cy + size), (cx + size, cy)]
        pygame.draw.polygon(screen, color, points)

    def option_rect(self, i):
        """Tap area of menu option i (wide, so thumbs can hit it)"""
        rect = pygame.Rect(0, 0, 440, 60)
        rect.center = (c.SCREEN_WIDTH // 2, self.START_Y + i * self.SPACING)
        return rect

    def bar_rect(self, i):
        """Volume bar i in the settings screen"""
        y = self.SETTINGS_START_Y + i * self.SETTINGS_SPACING
        return pygame.Rect((c.SCREEN_WIDTH - self.BAR_WIDTH) // 2, y + 50,
                           self.BAR_WIDTH, self.BAR_HEIGHT)

    def create_stars(self):
        """Create animated background stars"""
        stars = []
        for _ in range(80):
            stars.append({
                'x': random.randint(0, c.SCREEN_WIDTH),
                'y': random.randint(0, c.SCREEN_HEIGHT),
                'size': random.randint(1, 3),
                'speed': random.uniform(0.1, 0.5),
                'brightness': random.randint(100, 255)
            })
        return stars

    def update_stars(self):
        """Animate background stars"""
        for star in self.star_particles:
            star['y'] += star['speed']
            if star['y'] > c.SCREEN_HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, c.SCREEN_WIDTH)

    def set_mode(self, mode):
        """Switch between main menu and pause menu"""
        self.mode = mode
        self.selected = 0
        self.in_settings = False

        if mode == 'main':
            self.current_options = self.main_options
        elif mode == 'pause':
            self.current_options = self.pause_options

    # ------------------------------------------------------------ input
    def handle_tap(self, pos):
        """
        Handle a tap/click at pos = (x, y).

        Returns:
          'select'        -> an option was tapped (self.selected is now that option;
                             the caller should then press ENTER to run it)
          'volume_change' -> a volume bar was tapped (volumes already updated)
          None            -> nothing was hit
        """
        if self.in_settings:
            for i in range(2):
                bar = self.bar_rect(i)
                zone = bar.inflate(40, 50)  # a taller target is easier with a thumb
                if zone.collidepoint(pos):
                    self.settings_selected = i
                    value = (pos[0] - bar.left) / bar.width
                    value = max(0.0, min(1.0, round(value * 10) / 10))
                    if i == 0:
                        self.music_volume = value
                    else:
                        self.sfx_volume = value
                    return 'volume_change'
            return None

        for i in range(len(self.current_options)):
            if self.option_rect(i).collidepoint(pos):
                self.selected = i
                return 'select'
        return None

    def handle_input(self, event):
        """
        Handle menu input

        Returns: action string or None
        Main Menu Actions: 'start', 'level_select', 'exit'
        Pause Menu Actions: 'resume', 'restart', 'menu'
        """
        if event.type != pygame.KEYDOWN:
            # if there is no keydown event
            return None

        # Settings submenu
        if self.in_settings:
            return self.handle_settings_input(event)

        # Navigation (UP/DOWN keys)
        if event.key == pygame.K_UP:
            # wrap the selection index around the list
            self.selected = (self.selected - 1) % len(self.current_options)
            return 'nav_sound'

        elif event.key == pygame.K_DOWN:
            self.selected = (self.selected + 1) % len(self.current_options)
            return 'nav_sound'

        # Selection
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            return self.activate_option()

        # Quick resume from pause (ESC or P)
        elif event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
            if self.mode == 'pause':
                return 'resume'

        return None

    def activate_option(self):
        """Activate selected menu option"""
        option = self.current_options[self.selected]

        # Main Menu Actions
        if option == 'Start Campaign':
            return 'start'
        elif option == 'Level Select':
            return 'level_select'
        elif option == 'Exit Game':
            return 'exit'

        # Pause Menu Actions
        elif option == 'Resume':
            return 'resume'
        elif option == 'Restart Level':
            return 'restart'
        elif option == 'Main Menu':
            return 'menu'

        # Settings (both menus)
        elif option == 'Settings':
            self.in_settings = True
            self.settings_selected = 0
            return None

        return None

    def handle_settings_input(self, event):
        """Handle settings submenu"""
        if event.key == pygame.K_ESCAPE:
            self.in_settings = False
            return None

        # Volume adjustment
        if event.key == pygame.K_LEFT:
            if self.settings_selected == 0:
                self.music_volume = max(0.0, self.music_volume - 0.1)
                return 'volume_change'
            elif self.settings_selected == 1:
                self.sfx_volume = max(0.0, self.sfx_volume - 0.1)
                return 'volume_change'

        elif event.key == pygame.K_RIGHT:
            if self.settings_selected == 0:
                self.music_volume = min(1.0, self.music_volume + 0.1)
                return 'volume_change'
            elif self.settings_selected == 1:
                self.sfx_volume = min(1.0, self.sfx_volume + 0.1)
                return 'volume_change'

        # Navigation in settings
        elif event.key == pygame.K_UP:
            self.settings_selected = (self.settings_selected - 1) % 2
            return 'nav_sound'

        elif event.key == pygame.K_DOWN:
            self.settings_selected = (self.settings_selected + 1) % 2
            return 'nav_sound'

        return None

    # ------------------------------------------------------------ drawing
    def draw(self, screen):
        """Draw the menu"""
        self.pulse_timer += 1

        if self.in_settings:
            self.draw_settings(screen)
        elif self.mode == 'main':
            self.draw_main_menu(screen)
        elif self.mode == 'pause':
            self.draw_pause_menu(screen)

    def draw_background(self, screen, transparent=False):
        """Draw animated background with stars"""
        if transparent:
            # Semi-transparent overlay for pause menu
            screen.blit(self._overlay, (0, 0))
        else:
            # Full background for main menu
            screen.fill(self.bg_color)

        # Draw animated stars
        self.update_stars()
        for star in self.star_particles:
            # Twinkling effect
            twinkle = math.sin(self.pulse_timer * 0.05 + star['x']) * 30
            level = int(max(50, min(255, star['brightness'] + twinkle)))
            pygame.draw.circle(screen, (level, level, level),
                               (int(star['x']), int(star['y'])), star['size'])

    def draw_main_menu(self, screen):
        """Draw main menu"""
        self.draw_background(screen, transparent=False)

        title_text = 'CHOPPER SHOOT'
        center_x = c.SCREEN_WIDTH // 2

        # Subtle pulsing glow
        pulse = math.sin(self.pulse_timer * 0.05) * 10 + 20
        glow = self._text(self.glow_font, title_text, self.title_color)
        glow.set_alpha(int(pulse))
        screen.blit(glow, glow.get_rect(center=(center_x, 120)))

        # Main title (crisp and clear)
        title = self._text(self.title_font, title_text, self.title_color)
        screen.blit(title, title.get_rect(center=(center_x, 120)))

        # Subtitle
        subtitle = self._text(self.hint_font, 'Defend the skies, protect your home', c.GRAY)
        screen.blit(subtitle, subtitle.get_rect(center=(center_x, 170)))

        # Menu options
        for i, option in enumerate(self.current_options):
            is_selected = i == self.selected

            if is_selected:
                selector_offset = math.sin(self.pulse_timer * 0.1) * 5
                color = self.selected_color
                font = self.option_font_big
            else:
                selector_offset = 0
                color = self.normal_color
                font = self.option_font

            text = self._text(font, option, color)
            rect = text.get_rect(center=(center_x, self.START_Y + i * self.SPACING))

            if is_selected:
                pygame.draw.rect(screen, self.selected_color, rect.inflate(40, 10), 3, border_radius=10)
                self._arrow(screen, rect.left - 35 + selector_offset, rect.centery, 12, self.selected_color)
                self._arrow(screen, rect.right + 35 - selector_offset, rect.centery, 12,
                            self.selected_color, flip=True)

            screen.blit(text, rect)

        # Controls hint at bottom
        hints = ['Tap an option to select', 'Keyboard: UP/DOWN + ENTER']
        y = c.SCREEN_HEIGHT - 70
        for hint in hints:
            hint_surf = self._text(self.small_font, hint, c.GRAY)
            screen.blit(hint_surf, hint_surf.get_rect(center=(center_x, y)))
            y += 20

        # Version number
        version = self._text(self.small_font, 'v1.0 - Made in Ghana', (80, 80, 80))
        screen.blit(version, (10, c.SCREEN_HEIGHT - 20))

    def draw_pause_menu(self, screen):
        """Draw pause menu (overlaid on game)"""
        self.draw_background(screen, transparent=True)
        center_x = c.SCREEN_WIDTH // 2

        title = self._text(self.title_font, 'PAUSED', self.title_color)
        screen.blit(title, title.get_rect(center=(center_x, 140)))

        for i, option in enumerate(self.current_options):
            is_selected = i == self.selected

            if is_selected:
                color = self.selected_color
                selector_offset = math.sin(self.pulse_timer * 0.1) * 5
            else:
                color = self.normal_color
                selector_offset = 0

            text = self._text(self.option_font, option, color)
            rect = text.get_rect(center=(center_x, self.START_Y + i * self.SPACING))

            if is_selected:
                self._arrow(screen, rect.left - 35 + selector_offset, rect.centery, 12, self.selected_color)

            screen.blit(text, rect)

        hint = self._text(self.hint_font, 'Tap an option  |  BACK or P: Resume', c.GRAY)
        screen.blit(hint, hint.get_rect(center=(center_x, c.SCREEN_HEIGHT - 40)))

    def draw_settings(self, screen):
        """Draw settings submenu"""
        self.draw_background(screen, transparent=(self.mode == 'pause'))
        center_x = c.SCREEN_WIDTH // 2

        title = self._text(self.title_font, 'SETTINGS', self.title_color)
        screen.blit(title, title.get_rect(center=(center_x, 140)))

        settings = [
            ('Music Volume', self.music_volume),
            ('SFX Volume', self.sfx_volume)
        ]

        for i, (label, volume) in enumerate(settings):
            y = self.SETTINGS_START_Y + i * self.SETTINGS_SPACING
            is_selected = i == self.settings_selected

            # Label
            color = self.selected_color if is_selected else self.normal_color
            text = self._text(self.option_font, label, color)
            screen.blit(text, text.get_rect(center=(center_x, y)))

            # Volume bar
            bar = self.bar_rect(i)
            pygame.draw.rect(screen, (50, 50, 50), bar, border_radius=12)

            fill_width = int(bar.width * volume)
            if fill_width > 0:
                fill_color = c.GREEN if volume > 0.3 else c.RED
                pygame.draw.rect(screen, fill_color,
                                 (bar.x, bar.y, fill_width, bar.height), border_radius=12)

            border_color = self.selected_color if is_selected else c.WHITE
            pygame.draw.rect(screen, border_color, bar, 3 if is_selected else 2, border_radius=12)

            # Percentage
            percent = self._text(self.option_font, f'{int(volume * 100)}%', c.WHITE)
            screen.blit(percent, percent.get_rect(center=(center_x - 160, bar.bottom + 30)))

        hint = self._text(self.hint_font, 'Tap a bar to set the volume  |  BACK: Return', c.GRAY)
        screen.blit(hint, hint.get_rect(center=(center_x, c.SCREEN_HEIGHT - 40)))

    def reset_selection(self):
        """Reset selection to first option"""
        self.selected = 0
        self.settings_selected = 0