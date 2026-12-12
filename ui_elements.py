import pygame
import constants as c

class Button:
    def __init__(self, x, y, image, scale):
        width = image.get_width() + 200
        height = image.get_height()
        self.image = pygame.transform.smoothscale(image, (int(width * scale), (height * scale)))
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.clicked = False


    def draw(self, win):
        action = False
        # get mouse position
        pos = pygame.mouse.get_pos()

        # check mouse hover and click conditions
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
                self.clicked = True
                action = True

        # if mouse click is released
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        win.blit(self.image, (self.rect.x, self.rect.y))
        return action
    
menu_screen = pygame.image.load('assets/images/backgrounds/MainMenu.jpg')
menu_screen = pygame.transform.scale(menu_screen, (c.SCREEN_WIDTH, c.SCREEN_HEIGHT))

logo = pygame.image.load('assets/images/backgrounds/logo_alone.png')
logo = pygame.transform.scale(logo, (300, 300))

start_btn = pygame.image.load('assets/images/Buttons/start.png')

#restart_btn = pygame.image.load('./helicopter-shoot/assets/images/Buttons/restart.png')

exit_btn = pygame.image.load('assets/images/Buttons/exit.png')


start = Button(c.SCREEN_WIDTH * 0.5, 200, start_btn, 0.7)
#restart = Button(c.SCREEN_WIDTH * 0.5, 250, restart_btn, 0.7)
exit = Button(c.SCREEN_WIDTH * 0.5, 300, exit_btn, 0.7)