import pygame
import random
import collectives as c
import constants as con
import groups as g
from constants import SCREEN_WIDTH, SCREEN_HEIGHT
from save_system import save_system
from functions import create_explosion

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type='basic', target=None):
        """
        Docstring for __init__
        
        :param self: Description
        :param x: Position x
        :param y: Position y
        :param enemy_type: 'basic', 'fast', 'tank', 'formation'
        :param target: Reference to player (will be set if None)

        Create an enemy
        """

        pygame.sprite.Sprite.__init__(self)
        super().__init__()
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.direction = -1 # facing left

        # Load appropriate image based on type
        self.image = self.load_enemy_image(enemy_type)
        self.rect = self.image.get_rect()
        self.rect.topleft = (self.x, self.y)

        # Set stats based on enemy type
        self.speed, self.health, self.shoot_rate = self.get_enemy_stats(enemy_type)
        self.max_health = self.health

        self.alive = True
        self.dead = False
        self.shoot_cooldown = 0

        # Get reference to player
        if target is None:
            # import here to avoid circular import
            import characters as ch
            self.target = ch.hero
        else:
            self.target = target


    def load_enemy_image(self, enemy_type):
        """Load the correct image based on enemy type"""
        # You can customize these paths
        try:
            if enemy_type == 'fast':
                img = pygame.image.load('./helicopter-shoot/assets/images/enemy/fast_enemy.png')
                return pygame.transform.scale(img, (50, 25))

            elif enemy_type == 'tank':
                img = pygame.image.load('./helicopter-shoot/assets/images/enemy/tank_enemy.png')
                return pygame.transform.scale(img, (80, 40))
            
            elif enemy_type == 'formation':
                img = pygame.image.load('./helicopter-shoot/assets/images/enemy/formation_enemy.png')
                return pygame.transform.scale(img, (55, 28))

            else: # basic
                img = pygame.image.load('./helicopter-shoot/assets/images/enemy/rocket/0.png')
                return pygame.transform.scale(img, (60, 30))

        except Exception as e:
            print(f'Warning could not load enemy image for {enemy_type}: {e}')
            # Fallback if specific images don't exist
            try:
                img = pygame.image.load('./helicopter-shoot/assets/images/enemy/rocket/0.png')
                return pygame.transform.scale(img, (60, 30))
            except:
                # Ultimate fallback: colored rectangle
                surface = pygame.Surface((60, 30))
                colors = {
                    'fast': (255, 100, 100),
                    'tank': (100, 100, 255),
                    'formation': (100, 255, 100),
                    'basic': (200, 200, 200)
                }
                return surface

    def get_enemy_stats(self, enemy_type):
        """
        Return (speed, health, shoot_rate) based on enemy_type

        This is professional game design:
        - Basic: Balanced
        - Fast: Low health, high speed, shoots less
        - Tank: High health, slow, shoots more
        - Formation: Medium stats, moves in patterns
        """

        stats = {
            'basic': (2, 100, 100), # speed, health, shoot_rate
            'fast': (4, 50, 150), # faster, weaker, shoots less often
            'tank': (1, 250, 60), # slower, tankier, shoots more often
            'formation': (2, 120, 90), # balanced for group flying
        }
        return stats.get(enemy_type, (2, 100, 100))

    def update(self):
        """Update enemy behavior"""
        if self.alive:
            # Move left (toward player side)
            self.rect.x -= self.speed

            # Different AI based on type
            if self.enemy_type == 'fast':
                self.fast_ai()
            elif self.enemy_type == 'tank':
                self.tank_ai()
            elif self.enemy_type == 'formation':
                self.formation_ai()
            else: # basic
                self.basic_ai()

            # Remove if off screen (left side)
            if self.rect.right < 0:
                self.kill()

        # Update cooldown
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def basic_ai(self):
        """Basic enemy - shoots when aligned, slight tracking"""
        # Shoot when player is alighed vertically
        if abs(self.target.rect.centery - self.rect.centery) < 20:
            self.ai_and_shoot()

        # slight tracking toward player
        if self.target.rect.centery > self.rect.centery + 10:
            self.rect.y += 1
        elif self.target.rect.centery < self.rect.centery - 10:
            self.rect.y -= 1

    def fast_ai(self):
        """Fast enemy - aggressive tracking less shooting"""
        # Aggressive tracking
        if self.target.rect.centery > self.rect.centery:
            self.rect.y += 2
        elif self.rect.centery < self.rect.centery:
            self.rect.y -= 2

        # Only shoots when close
        distance_x = abs(self.target.rect.centerx - self.rect.centerx)
        if distance_x < 300:
            self.ai_and_shoot()

    def tank_ai(self):
        """Tank enemy - minimal movement, shoots more"""
        # Very minimal tracking
        if abs(self.target.rect.centery - self.rect.centery) > 100:
            if self.target.rect.centery > self.rect.centery:
                self.rect.y += 0.5
            else:
                self.rect.y -= 0.5

        # shoots frequently
        self.ai_and_shoot()

    def formation_ai(self):
        """Formation enemy - smooth sine wave movement"""
        # Sine wave pattern (looks professional)
        import math
        wave = math.sin(pygame.time.get_ticks() * 0.002) * 2
        self.rect.y += wave

        # Occasional shooting
        if random.randint(1, 100) < 3:
            self.ai_and_shoot()
            
    
    def draw(self, win):
        """Draw enemy and health bar"""
        win.blit(self.image, self.rect)

        # Draw health bar above enemy
        if self.health < self.max_health:
            bar_width = 40
            bar_height = 4
            bar_x = self.rect.centerx - bar_width // 2 # place on top
            bar_y = self.rect.top - 8

            # Background (red)
            pygame.draw.rect(win, (con.RED), (bar_x, bar_y, bar_width, bar_height))

            # Health (green)
            health_width = int((self.health / self.max_health) * bar_width)
            pygame.draw.rect(win, (con.GREEN), (bar_x, bar_y, health_width, bar_height))

    def check_and_reset(self):
        """Check if enemy is dead"""
        if self.health <= 0:
            self.health = 0
            self.speed = 0
            print("Creating explosion")
            create_explosion(
                self.rect.centerx,
                self.rect.centery,
                'medium',
                'normal',
                g.explosion_group,
                g.particle_group
            )
            self.alive = False
            self.kill()

    def ai_and_shoot(self):
        """Shooting logic"""
        if self.alive:
            # this will be checked for each enemy to avoid shooting in unison
            if self.shoot_cooldown == 0 and random.randint(1, self.shoot_rate) == 2:
                from sound_manager import sound_manager
                sound_manager.play_sound('enemy_shoot')
                fire = c.Bullet(
                    self.rect.centerx + (0.25 * self.rect.size[0] * self.direction),
                    self.rect.centery,
                    'Fireball',
                    self.direction
                )
                g.fireball_group.add(fire)
                self.shoot_cooldown = 30



class Player(pygame.sprite.Sprite):
    def __init__(self, image, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.speed = 10
        self.direction = 1 # facing to the right
        self.image = image
        self.image = pygame.transform.scale(self.image, (120, 70))
        self.rect = self.image.get_rect()
        self.rect.center = (self.x, self.y)
        self.alive = True
        self.dead = False
        self.gravity = 1
        self.high_gravity = 5
        self.shoot_cooldown = 0
        self.ammo = 15 # 15
        self.max_ammo = 20 # supposed to be 20
        self.iceball = 20
        self.max_iceball = 20 # supposed to be 3
        self.health = 100
        self.max_health = 100
        self.coins_collected = 0

        # Power up state variables
        self.rapid_fire_timer = 0
        self.shield_timer = 0
        self.double_damage_timer =0
        self.spread_shot_timer = 0
        self.speed_boost_timer = 0
        self.shoot_cooldown_modifier = 1.0
        self.damage_multipler = 1
        self.invincible = False
        self.spread_shot = False


    def update(self):
        if self.alive:
            # checking keyboard events and updating player
            key = pygame.key.get_pressed()
            if key[pygame.K_RIGHT]:
                self.rect.x += self.gravity
            if key[pygame.K_LEFT]:
                self.rect.x -= self.gravity
            if key[pygame.K_DOWN]:
                self.rect.y += self.gravity
            if key[pygame.K_UP]:
                self.rect.y -= self.gravity
                
            else:
                self.rect.y += self.gravity

            # ensuring player stays on the screen
            if self.rect.x < 0:
                self.rect.x = 0
            if self.rect.x > SCREEN_WIDTH - self.rect.width:
                self.rect.x = SCREEN_WIDTH - self.rect.width
            if self.rect.y < 0:
                self.rect.y = 0
            if self.rect.y > SCREEN_HEIGHT - self.rect.height:
                self.rect.y = SCREEN_HEIGHT - self.rect.height

            # shoot_cooldown is updated here but incremented in the player's shoot method
            if self.shoot_cooldown > 0:
                self.shoot_cooldown -= 1

            # check for player collision with enemy
            for enemy in g.enemy_group:
                if pygame.sprite.collide_rect(self, enemy):
                    self.health -= 5
                self.check_and_reset()

    def check_and_reset(self):
        if self.health <= 0:
            self.health = 0
            self.speed = 0
            self.alive = False
            self.dead = True

    def reset(self):
        """Reset player to starting state - needed for level system"""
        self.rect.center = (100, con.SCREEN_HEIGHT // 2)
        self.alive = True
        self.dead = False
        self.health = self.max_health
        self.ammo = self.max_ammo
        self.iceball = self.max_iceball
        self.shoot_cooldown = 0

    def shoot_bullets(self):
        cool_down = int(20 * self.shoot_cooldown_modifier)
        if self.shoot_cooldown == 0 and self.ammo > 0:
            from sound_manager import sound_manager
            sound_manager.play_sound('shot')
            self.shoot_cooldown = cool_down
            if self.spread_shot:
                # Shoot 3 bullets
                for offset in [-20, 0, 20]:
                    bullet = c.Bullet(
                        self.rect.centerx + (0.25 * self.rect.size[0] * self.direction),
                        self.rect.centery + offset,
                        'Bullet',
                        self.direction
                    )
                    g.bullet_group.add(bullet)
            else: 
                bullet = c.Bullet(
                    self.rect.centerx + (0.25 * self.rect.size[0] * self.direction),
                    self.rect.centery,
                    'Bullet',
                    self.direction
                )
                g.bullet_group.add(bullet)
            self.ammo -= 1

    def shoot_iceball(self):
        if self.shoot_cooldown == 0 and self.iceball > 0:
            self.shoot_cooldown = 20
            iceball = c.Bullet(
                self.rect.centerx + (0.25 * self.rect.size[0] * self.direction),
                self.rect.centery,
                'Iceball',
                self.direction
            )
            g.iceball_group.add(iceball)
            self.iceball -= 1

    def draw(self, win):
        win.blit(self.image, self.rect)




player = pygame.image.load('assets/images/player/idle/heli_right.png')

hero = Player(player, 100, con.SCREEN_HEIGHT // 2)
save_system.apply_upgrades_to_player(hero)
player_health = c.HealthBar(65, 16, hero.health, hero.health)
g.player_group.add(hero)



