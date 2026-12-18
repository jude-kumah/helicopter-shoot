"""
touch_controls.py - on-screen controls for phones (web / Android)

What this file does:
  * IN GAME: draws a d-pad, FIRE, ICE and PAUSE buttons. They pretend to be
    keyboard keys, so characters.py does not need to change.
  * IN MENUS: draws BACK / arrows / OK buttons that send the matching key press
    to your existing menu code.
  * Tracks several fingers at once (move + shoot together).
  * Asks the browser for fullscreen + landscape on the first tap.
  * Shows a "rotate your phone" bar while the phone is held upright.

Desktop testing: press T to show/hide the buttons and click them with the mouse.
"""

import pygame
import time
import os
from pygame.locals import *
import constants as c
import variables as v
import characters as ch
import collectives as col
from unified_menu import UnifiedMenu
import functions as f
import groups as g
from level_manager import *
from advanced_level_manager import AdvancedLevelManager, LevelSelectManager
from powerup_system import powerup_manager
from save_system import save_system
from splash_screen import SplashScreen, CreditsScreen
from sound_manager import sound_manager
from touch_controls import TouchControls, install_key_patch
import asyncio
import sys
# HIDE Exit on web/Android. Browsers can't "exit". Add at the top
IS_MOBILE_OR_WEB = sys.platform == "emscripten" or "ANDROID_ARGUMENT" in os.environ

pygame.init()


splash = SplashScreen()
credit_screen = CreditsScreen()

touch = TouchControls()
install_key_patch(touch)   # pygame.key.get_pressed() now also sees the on-screen buttons


c.init_constants()  # initialize fonts after pygame.init()
FONT_PATH = 'assets/fonts/game.ttf'
font_title = pygame.font.Font(FONT_PATH, 36)
font_huge = pygame.font.Font(FONT_PATH, 56)
font_big = pygame.font.Font(FONT_PATH, 48)
font_medium = pygame.font.Font(FONT_PATH, 24)
font_button = pygame.font.Font(FONT_PATH, 20)
font_small = pygame.font.Font(FONT_PATH, 18)
font_inst = pygame.font.Font(FONT_PATH, 14)
font_logo = pygame.font.Font(FONT_PATH, 30)

# NEW UNIFIED MENU SYSTEM
menu = UnifiedMenu()

# Add screen scaling for phones
screen = pygame.display.set_mode((c.SCREEN_WIDTH, c.SCREEN_HEIGHT), pygame.SCALED)
pygame.display.set_caption('Helicopter Shoot')
clock = pygame.time.Clock()

SHOW_PERF = False # set to False when you're done measuring
perf = {}

def mark(name, t0):
    """Remember (smoothed) how many milliseconds a part of the frame took"""
    ms = (time.perf_counter() - t0) * 1000
    perf[name] = perf.get(name, ms) * 0.9 + ms * 0.1

def show_perf(screen):
    if not SHOW_PERF:
        return
    lines = [f'FPS {clock.get_fps():.0f}'] + [f'{k} {ms:.1f}ms' for k, ms in perf.items()]
    y = 70
    for line in lines:
        screen.blit(font_inst.render(line, True, c.YELLOW), (c.SCREEN_WIDTH - 150, y))
        y += 16


# load background images
sky_cloud = pygame.image.load('assets/images/backgrounds/sky_cloud.png').convert_alpha()
sky_cloud = pygame.transform.scale(sky_cloud, ((c.SCREEN_WIDTH + 90, c.SCREEN_HEIGHT)))

""" mountain = pygame.image.load('assets/images/backgrounds/mountain.png').convert_alpha()
mountain = pygame.transform.scale(mountain, ((c.SCREEN_WIDTH + 90, c.SCREEN_HEIGHT))) """

def load_background(path):
    """Fully opaque images draw faster without an alpha channel (safe: images with transparency keep it)"""
    img = pygame.image.load(path)
    img = pygame.transform.scale(img, (c.SCREEN_WIDTH + 90, c.SCREEN_HEIGHT))
    has_alpha = img.get_masks()[3] != 0
    if (not has_alpha) or pygame.transform.average_color(img)[3] == 255:
        return img.convert()
    return img.convert_alpha()

sky_cloud = load_background('assets/images/backgrounds/sky_cloud.png')
mountain = load_background('assets/images/backgrounds/mountain.png')


# Load logo for logo screen
logo = pygame.image.load('assets/images/backgrounds/logo_alone.png')
logo = pygame.transform.scale(logo, (300, 300))

# apply .convert_alpha to surfaces
player = ch.player_img.convert_alpha()
ammo = col.ammo.convert_alpha()
bullet = col.bullet.convert_alpha()

# col.ammo.convert_alpha()
# col.bullet.convert_alpha()

# CAMPAIGN MODE SETUP
campaign = LevelSelectManager()
campaign.completed_levels = set(save_system.data['campaign']['completed_levels'])
campaign.load_campaign('levels/')

# start with first level (use advanced_level_manager)
current_level_file = campaign.get_current_level()
if current_level_file:
    level_manager = AdvancedLevelManager(current_level_file)
else:
    # use level_manager if advanced_level_manager couldn't load the level file
    from level_manager import LevelManager, ProgressBar
    level_manager = LevelManager()

# Progress bar for UI
from level_manager import ProgressBar
progress_bar = ProgressBar(x=20, y=c.SCREEN_HEIGHT - 30, width=300, height=20)

bg_scroll = 0
running = True
selected_level_index = 0  # for level select screen
frame_count = 0

# Snapshot for pause screen
paused_screen_snapshot = None


def reset_game():
    """Reset game state for new level or restart"""
    level_manager.reset()
    v.scroll = 0
    v.game_started = False

    # Clear all sprite groups
    g.enemy_group.empty()
    g.ammo_group.empty()
    g.fireball_group.empty()
    g.bullet_group.empty()
    g.boss_group.empty()
    g.powerup_group.empty()
    if hasattr(g, 'collective_group'):
        g.collective_group.empty()

    # Reset player
    ch.hero.reset()

    # Reset all power-up timers
    ch.hero.rapid_fire_timer = 0
    ch.hero.shield_timer = 0
    ch.hero.double_damage_timer = 0
    ch.hero.spread_shot_timer = 0
    ch.hero.speed_boost_timer = 0

    # Restore normal player abilities
    ch.hero.shoot_cooldown_modifier = 1.0
    ch.hero.damage_multiplier = 1
    ch.hero.invincible = False
    ch.hero.spread_shot = False
    ch.hero.speed = 1

    # Reset score when game restarts
    f.reset_score_timer()
    
def load_next_level():
    """Load the next level in campaign"""
    global level_manager
    v.level_saved = False  # flag for next level

    next_level_file = campaign.advance_to_next_level()

    if next_level_file:
        level_manager = AdvancedLevelManager(next_level_file)
        reset_game()
        v.current_screen = c.IN_GAME
        return True
    else:
        v.current_screen = c.CAMPAIGN_COMPLETE
        return False

def level_button_rect(i):
    """Position of level button number i (used for drawing AND for tapping)"""
    button_width, button_height, button_spacing, start_y = 200, 60, 20, 150
    x = c.SCREEN_WIDTH // 2 - button_width // 2
    y = start_y + i * (button_height + button_spacing)
    return pygame.Rect(x, y, button_width, button_height)

def start_selected_level(index):
    global level_manager
    campaign.select_level(index)
    level_file = campaign.get_current_level()
    level_manager = AdvancedLevelManager(level_file)
    reset_game()
    v.current_screen = c.IN_GAME

def handle_tap(pos):
    """Handle screen taps and on-screen menu controls."""
    global selected_level_index

    touch.request_landscape()

    if touch.is_on_button(pos):
        return

    # LOGO SCREEN
    if v.current_screen == c.LOGO_SCREEN:
        v.current_screen = c.MAIN_MENU
        menu.set_mode('main')
        return

    # MAIN MENU / PAUSE MENU
    if v.current_screen in (c.MAIN_MENU, c.PAUSED):
        result = menu.handle_tap(pos)

        if result == 'select':
            touch.post_key(K_RETURN)

        elif result == 'volume_change':
            sound_manager.set_music_volume(menu.music_volume)
            sound_manager.set_sfx_volume(menu.sfx_volume)

        return

    # LEVEL SELECT
    elif v.current_screen == c.LEVEL_SELECT:
        for i in range(len(campaign.levels)):
            if level_button_rect(i).collidepoint(pos):
                selected_level_index = i

                if i <= len(campaign.completed_levels):
                    start_selected_level(i)

                break

    # LEVEL COMPLETE
    elif v.current_screen == c.LEVEL_COMPLETE:
        if not load_next_level():
            print("NEXT LEVEL NOT LOADED OR FOUND...")

    # CAMPAIGN COMPLETE
    elif v.current_screen == c.CAMPAIGN_COMPLETE:
        v.current_screen = c.MAIN_MENU
        menu.set_mode('main')

    # GAME OVER
    elif v.current_screen == c.GAME_OVER:
        reset_game()
        v.current_screen = c.IN_GAME

def draw_level_select_screen(screen):
    screen.fill(c.BLACK)

    title = font_title.render('SELECT LEVEL', True, c.NICEBLUE)
    screen.blit(title, (c.SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

    for i in range(len(campaign.levels)):
        rect = level_button_rect(i)
        is_unlocked = i <= len(campaign.completed_levels)
        is_completed = i in campaign.completed_levels

        if is_completed:
            color = c.LIGHTGREEN
            text = f'Level {i + 1} [DONE]'
        elif is_unlocked:
            color = c.NICEBLUE
            text = f'Level {i + 1}'
        else:
            color = c.GRAY
            text = f'Level {i + 1} [LOCKED]'

        if i == selected_level_index:
            pygame.draw.rect(screen, c.YELLOW, rect.inflate(10, 10), 3)

        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, c.WHITE, rect, 2)

        text_surf = font_button.render(text, True, c.BLACK if is_unlocked else c.WHITE)
        screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    instructions = ['Tap a level to start', 'BACK / ESC - Menu']
    inst_y = c.SCREEN_HEIGHT - 100
    for inst in instructions:
        inst_surf = font_inst.render(inst, True, c.WHITE)
        screen.blit(inst_surf, (50, inst_y))
        inst_y += 25

def draw_campaign_complete_screen(screen):
    """Screen shown when all levels are completed"""
    overlay = pygame.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(c.BLACK)
    screen.blit(overlay, (0, 0))

    # Victory text
    victory_text = font_huge.render('CAMPAIGN COMPLETE!', True, c.YELLOW)
    victory_rect = victory_text.get_rect(center=(c.SCREEN_WIDTH // 2, 150))
    screen.blit(victory_text, victory_rect)

    # Stats
    stats = [
        f'Levels Completed: {len(campaign.completed_levels)}',
        f'Total Score: {pygame.time.get_ticks() // 1000}',
        '',
        'Congratulations, Pilot!',
        'You have mastered all missions!'
    ]

    y = 250
    for stat in stats:
        text = font_medium.render(stat, True, c.WHITE)
        text_rect = text.get_rect(center=(c.SCREEN_WIDTH // 2, y))
        screen.blit(text, text_rect)
        y += 40

    # Continue instruction
    inst = font_small.render('Tap or Press SPACE to return to menu', True, c.NICEBLUE)
    inst_rect = inst.get_rect(center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT - 80))
    screen.blit(inst, inst_rect)


async def main():
    global running, level_manager, selected_level_index, frame_count, paused_screen_snapshot
    while running:
        delta_time = clock.tick(c.FPS) / 1000.0
        screen.fill(c.BLACK)

        for event in pygame.event.get():
            touch.handle_event(event) # tracks fingers for the on-screen buttons
            tap = touch.get_tap(event) # a tap or click 
            if tap:
                handle_tap(tap)
            if event.type == QUIT:
                running = False

            # KEYBOARD INPUT HANDLING
            if event.type == KEYDOWN:
                # UNIFIED MENU INPUT HANDLING
                if v.current_screen in [c.MAIN_MENU, c.PAUSED]:
                    action = menu.handle_input(event)

                    # Main Menu Actions
                    if action == 'start':
                        campaign.current_level_index = 0
                        level_file = campaign.get_current_level()
                        level_manager = AdvancedLevelManager(level_file)
                        reset_game()
                        v.current_screen = c.IN_GAME

                        # Play In-Game music
                        level_music = level_manager.get_level_info()
                        sound_manager.play_music(level_music['music'])

                    elif action == 'level_select':
                        # switch to level select screen
                        v.current_screen = c.LEVEL_SELECT
                        # add sound for level sound here

                    elif action == 'exit':
                        if not IS_MOBILE_OR_WEB:
                            running = False

                    # Pause Menu Actions
                    elif action == 'resume':
                        v.current_screen = c.IN_GAME
                        sound_manager.unpause_music()

                    elif action == 'restart':
                        reset_game()
                        v.current_screen = c.IN_GAME

                        # Play level music
                        level_music = level_manager.get_level_info()
                        sound_manager.play_music(level_music['music'])

                    elif action == 'menu':
                        v.current_screen = c.MAIN_MENU
                        menu.set_mode('main')
                        sound_manager.stop_music()

                    # Volume changes from settings
                    elif action == 'volume_change':
                        sound_manager.set_music_volume(menu.music_volume)
                        sound_manager.set_sfx_volume(menu.sfx_volume)
        
                # GLOBAL KEY HANDLERS
                # ESC to menu (but not when paused or already in menu)
                if event.key == K_ESCAPE and v.current_screen not in [c.MAIN_MENU, c.PAUSED]:
                    v.current_screen = c.MAIN_MENU

                    # Display main menu
                    menu.set_mode('main')
                    v.game_started = False

                # Pause game with P
                if event.key == K_p and v.current_screen == c.IN_GAME:
                    # Take a snapshot of the current screen
                    paused_screen_snapshot = screen.copy()
                    v.current_screen = c.PAUSED
                    
                    # Display pause menu 
                    menu.set_mode('pause')
                    sound_manager.pause_music()

                # Space to start from logo
                if event.key == K_SPACE and v.current_screen == c.LOGO_SCREEN:
                    v.current_screen = c.MAIN_MENU
                    menu.set_mode('main')

                # Continue from level complete screen
                if event.key == K_SPACE and v.current_screen == c.LEVEL_COMPLETE:
                    if not load_next_level():
                        print("NEXT LEVEL NOT LOADED OR FOUND...")

                # From campaign complete, go to menu
                if event.key == K_SPACE and v.current_screen == c.CAMPAIGN_COMPLETE:
                    v.current_screen = c.MAIN_MENU
                    menu.set_mode('main')

                # Level select navigation
                if v.current_screen == c.LEVEL_SELECT:
                    if event.key == K_UP:
                        selected_level_index = max(0, selected_level_index - 1)
                    elif event.key == K_DOWN:
                        selected_level_index = min(len(campaign.levels) - 1, selected_level_index + 1)
                    elif event.key == K_RETURN:
                        if selected_level_index <= len(campaign.completed_levels):
                            campaign.select_level(selected_level_index)
                            level_file = campaign.get_current_level()
                            level_manager = AdvancedLevelManager(level_file)
                            reset_game()
                            v.current_screen = c.IN_GAME

                # Restart from game over
                if v.current_screen == c.GAME_OVER:
                    if event.key == K_r:
                        reset_game()
                        v.current_screen = c.IN_GAME

        touch.update(v.current_screen)

        # SCREEN RENDERING
        if v.current_screen == c.SPLASH:
            if not v.splash_music_started:
                sound_manager.play_music('assets/sounds/splash.ogg', loops=0) # play with no repeat
                v.splash_music_started = True

            # check if splash screen has completed or still running
            is_complete = splash.update()
            splash.draw(screen)

            key = pygame.key.get_pressed()
            if key[K_SPACE] or pygame.mouse.get_pressed()[0]:
                is_complete = True

            if is_complete:
                sound_manager.stop_music()
                v.splash_music_started = False
                v.current_screen = c.LOGO_SCREEN

                # Play menu music
                print(f"Playing level music: {'sounds/mother_lullaby.ogg'}")
                sound_manager.play_music('assets/sounds/mother_lullaby.ogg', loops=-1) # inifinity loop

        elif v.current_screen == c.LOGO_SCREEN:
            screen.fill(c.WHITE)

            # Draw logo image
            screen.blit(logo, (c.SCREEN_WIDTH // 2 - logo.get_width() // 2, 150))

            # Draw text on logo screen
            inst_text = font_logo.render('Tap or Press SPACE To Continue', True, c.BLUE)
            inst_text_rect = inst_text.get_rect(center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT - 100))
            screen.blit(inst_text, inst_text_rect)

        elif v.current_screen == c.MAIN_MENU:
            # Only set mode once when entering menu, not every frame!
            if menu.mode != 'main':
                menu.set_mode('main')
            menu.draw(screen)

        elif v.current_screen == c.LEVEL_SELECT:
            draw_level_select_screen(screen)

        elif v.current_screen == c.IN_GAME:
            if 'pause' in touch.just_pressed:
                touch.post_key(K_p)
            v.game_started = True
            frame_count += 1

            # Auto-save game at every 30 seconds
            if frame_count % (30 * 60) == 0:
                save_system.auto_save()

            # LOGIC (only while the pilot is alive)
            t0 = time.perf_counter()
            boss_active = len(g.boss_group) > 0 and any(boss.alive for boss in g.boss_group)
            if ch.hero.alive:
                death_time = None
                if not boss_active:
                    v.scroll -= v.scroll_speed
                level_manager.update(v.scroll)
                powerup_manager.update(ch.hero)
                if f.check_level_completion(level_manager, ch.hero) and not boss_active:
                    v.current_screen = c.LEVEL_COMPLETE
            mark('logic', t0)

            # DRAWING (always, so explosions keep playing after you die)
            t0 = time.perf_counter()
            f.draw_bg(sky_cloud, mountain, screen, v.scroll)
            mark('bg', t0)

            t0 = time.perf_counter()
            f.draw_and_update(screen)
            f.spawn_objects_from_level(level_manager, v.scroll, ch.hero)
            f.shake.update()          # new random wobble for this frame
            f.shake.apply(screen)     # shift the world (HUD is drawn after this, so it stays still)
            mark('objects', t0)

            t0 = time.perf_counter()
            f.update_score(450, 10, screen)
            f.draw_text('Health: ', 10, 13, screen)
            ch.player_health.draw(ch.hero.health, screen)

            f.draw_text('Ammo: ', 10, 40, screen)
            for i in range(ch.hero.ammo):
                screen.blit(ammo, (65 + (i * 10), 46))

            f.draw_text('Bullet: ', 10, 60, screen)
            for i in range(ch.hero.bullet):
                screen.blit(bullet, (65 + (i * 20), 64))

            level_info = level_manager.get_level_info()
            f.draw_text(f"Level: {level_info['name']}", 10, c.SCREEN_HEIGHT - 60, screen)

            progress_bar.draw(screen, level_manager.get_progress_percentage())
            mark('hud', t0)

            # SHOOTING (alive) or GAME OVER after a short pause (dead)
            if ch.hero.alive:
                key = pygame.key.get_pressed()
                if key[K_LCTRL]:
                    ch.hero.shoot_ammo()
                if key[K_b]:
                    ch.hero.shoot_bullets()
            else:
                if death_time is None:
                    death_time = pygame.time.get_ticks()
                elif pygame.time.get_ticks() - death_time > 1200:
                    death_time = None
                    v.current_screen = c.GAME_OVER
            
        elif v.current_screen == c.PAUSED:
            # Draw the FROZEN snapshot (game doesn't update!)
            if paused_screen_snapshot:
                screen.blit(paused_screen_snapshot, (0, 0))
            
            # Only set mode once, not every frame!
            if menu.mode != 'pause':
                menu.set_mode('pause')
            menu.draw(screen)

        elif v.current_screen == c.LEVEL_COMPLETE:
            if not v.level_saved:
                level_time = (pygame.time.get_ticks() - f.score_start_time) // 1000
                current_score = level_time
                save_system.complete_level(
                    level_index=campaign.current_level_index,
                    score=current_score,
                    time_taken=level_time
                )
                v.level_saved = True

            # Draw the final frame underneath
            f.draw_bg(sky_cloud, mountain, screen, v.scroll)
            g.player_group.draw(screen)
            for enemy in g.enemy_group:
                enemy.draw(screen)
            # Draw completion screen on top
            f.handle_level_complete_screen(screen)

            # Show which level completed and what's next
            current_level_num = campaign.current_level_index + 1
            next_level_num = current_level_num + 1

            if next_level_num <= len(campaign.levels):
                text = f'Tap for Level {next_level_num}'
            else:
                text = 'Tap to see final results'

            text_surf = font_small.render(text, True, c.WHITE)
            text_rect = text_surf.get_rect(center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT - 100))
            screen.blit(text_surf, text_rect)

        elif v.current_screen == c.CAMPAIGN_COMPLETE:
            draw_campaign_complete_screen(screen)

        elif v.current_screen == c.GAME_OVER:
            screen.fill(c.BLACK)

            game_over_text = font_big.render('GAME OVER', True, c.RED)
            screen.blit(game_over_text, (c.SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 200))

            restart_text = font_small.render('Tap or Press R to Restart Level', True, c.WHITE)
            menu_text = font_small.render('Press ESC for Menu', True, c.WHITE)

            screen.blit(restart_text, (c.SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 300))
            screen.blit(menu_text, (c.SCREEN_WIDTH // 2 - menu_text.get_width() // 2, 340))
        touch.draw(screen, v.current_screen, font_small)
        show_perf(screen) # temporay FPS meter defined below

        pygame.display.update()
        # The browser has to take a small pause after every frame to do other things(like listen to events and so on to prevent the browser from sleeping)
        await asyncio.sleep(0) # every frame, no exceptions

    pygame.quit()
asyncio.run(main())