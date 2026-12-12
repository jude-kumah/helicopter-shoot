import pygame
import constants
from instances import hero
from groups import *

# LOAD COLLECTIVE IMAGES
health = pygame.image.load('assets/images/icons/health_box.png')
health = pygame.transform.scale(health, (15, 15))

ammo = pygame.image.load('assets/images/icons/ammo_box.png')
ammo = pygame.transform.scale(ammo, (15, 15))

# LOAD BULLET IMAGES
fireball = pygame.image.load('assets/images/icons/fireballs/fireball.gif')
fireball = pygame.transform.scale(fireball, (20, 20))

iceball = pygame.image.load('assets/images/icons/iceballs/iceball.gif')
bullet = pygame.image.load('assets/images/icons/bullet.png')

bullets = {
    'Fireball' : fireball,
    'Iceball'  : iceball,
    'Bullet'   : bullet
}

collectives = {
    'Health'  : health,
    'Ammo'    : ammo
}

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type, direction):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.item_type = item_type
        self.image = bullets[self.item_type] # a dictionary of bullets
        self.rect = self.image.get_rect()
        self.rect.center = (self.x, self.y)
        self.direction = direction
        self.speed = 20

    def update(self):
        # ensure you have created a group list and appended to it when you create an instance
        self.rect.x += (self.direction * self.speed)
        # delete bullet when off screen
        if self.rect.right < 0 or self.rect.left > constants.SCREEN_WIDTH:
            self.kill()


class HealthBar:
    def __init__(self, x, y, health, max_health):
        self.x = x
        self.y = y
        self.health = health
        self.max_health = max_health

    def draw(self, health, win):
        # update the health with a new health
        self.health = health

        # calculate % to use for deduction
        ratio = (self.health / self.max_health)
        pygame.draw.rect(win, constants.YELLOW, (self.x, self.y, 151, 11))
        pygame.draw.rect(win, constants.RED, (self.x, self.y, 150, 10))
        pygame.draw.rect(win, constants.GREEN, (self.x, self.y, 150 * ratio, 10))
        
class AnimativeCoin(pygame.sprite.Sprite):
    def __init__(self, x, y, target):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.target = target
        self.collected = 0
        self.direction = -1
        self.speed = 1
        self.images = []
        # we have 4 coin images
        for i in range(4):
            img = pygame.image.load(f'assets/items/coin_00{i + 1}.png')
            self.images.append(img)
        self.frame_index = 0
        self.image = self.images[self.frame_index] # pick first image
        self.rect = self.image.get_rect()
        self.rect.topleft = (self.x, self.y)
        
    def update(self):
            self.frame_index += 1
            # ensure that iteration starts over again 
            if self.frame_index >= len(self.images):
                self.frame_index = 0 
            else:
                self.image = self.images[self.frame_index]

            self.rect.x += (self.direction * self.speed)
           

class Collective(pygame.sprite.Sprite):
    def __init__(self, x, y, target, item_type):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.target = target
        self.item_type = item_type
        self.image = collectives[item_type]
        self.rect = self.image.get_rect()
        self.rect.midtop = (self.x, self.y)

    def update(self):
        self.rect.x -= 1

       
