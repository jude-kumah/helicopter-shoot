import pygame

# SCREEN DIMENSIONS
SCREEN_WIDTH, SCREEN_HEIGHT = (1000, 600)
FPS = 60
SCROLL_SPEED = 2

SYSTEM_FONT = None

def init_constants():
    global SYSTEM_FONT
    pygame.font.init()
    SYSTEM_FONT = pygame.font.SysFont('arialblack', 12)
    

# SCREENS
MAIN_MENU = "menu"
IN_GAME = "in_game"
GAME_OVER = "game_over"
LOGO_SCREEN = "logo"
LEVEL_COMPLETE = "level_complete"
LEVEL_SELECT = "level_select"
CAMPAIGN_SELECT = "campaign_select"
CAMPAIGN_COMPLETE = "compaign_complete"

# COLORS
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
LIGHTGREEN = (80, 255, 50)
BLUE = (0, 0, 255)
LIGHTBLUE = (0, 0, 105)
NICEBLUE = (0, 255, 255)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
BLACK = (0, 0, 0)
HELI_ARMY = (62, 68, 54)
HELI_RED = (164, 31, 36)
SKY_BLUE = (115, 169, 205)

SPLASH = "splash"
CREDITS = "credits"
PAUSED = "paused"






