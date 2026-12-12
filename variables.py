import pygame
import constants as c

# GAME VARIABLES
scroll = 0
scroll_speed = 5
scroll_time = pygame.time.get_ticks() / 1000 # time in seconds

game_started = False
game_paused = False

current_screen = c.SPLASH
splash_music_started = False

spawn_timer = 0
difficulty_level = 1

level_saved = False