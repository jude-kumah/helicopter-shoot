import pygame
import constants
from instances import hero
from groups import *

# LOAD COLLECTIVE IMAGES
health = pygame.image.load('assets/images/icons/health_box.png')
health = pygame.transform.scale(health, (15, 15))

ammo_box = pygame.image.load('assets/images/icons/ammo_box.png')
ammo_box = pygame.transform.scale(ammo_box, (15, 15))

# LOAD BULLET IMAGES
fireball = pygame.image.load('assets/images/icons/fireballs/fireball.gif')
fireball = pygame.transform.scale(fireball, (20, 20))

bullet = pygame.image.load('assets/images/icons/bullet.png')
ammo = pygame.image.load('assets/images/icons/ammo.png')

bullets = {
    'Fireball' : fireball,
    'Bullet'  : bullet,
    'Ammo'   : ammo
}

collectives = {
    'HealthBox'  : health,
    'AmmoBox'    : ammo_box
}

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type, direction, char_type=None):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.item_type = item_type
        self.boss_bul_size = 25
        self.image = bullets[self.item_type] # a dictionary of bullets
        if char_type and char_type == 'Boss':
            self.image = pygame.transform.scale(self.image, (self.boss_bul_size, self.boss_bul_size))
        self.rect = self.image.get_rect()
        self.rect.center = (self.x, self.y)
        self.direction = direction
        self.speed = 20
        self.damage = 2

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
