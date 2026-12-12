import pygame 
import random
import math
import collectives as c
import constants as con
import groups as g

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y, target):
        """
        Create a boss enemy

        Bosses have:
        - Multiple health phases
        - Different attack patterns
        - More complex AI
        - Special abilities
        """
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.direction = -1

        # Boss stats
        self.speed = 1
        self.health = 1000 # Much more than regular enemies
        self.max_health = 1000
        self.alive = True
        self.phase = 1 # Bosses have 3 phases

        # Load boss image (make it bigger)
        try:
            img = pygame.image.load('./helicopter-shoot/assets/images/enemy/boss.png')
            self.image = pygame.transform.scale(img, (150, 100))
        except:
            # Fallback: big red rectangle
            self.image = pygame.Surface((150, 100))
            self.image.fill((200, 50, 50))
        
        self.rect = self.image.get_rect()
        self.rect.topleft = (self.x, self.y)

        # Attack variables
        self.shoot_cooldown = 0
        self.special_cooldown = 0 
        self.attack_pattern = 0

        # Movement patterns
        self.movement_timer = 0
        self.vertical_direction = 1

        # Target (player)
        self.target = target

        # Boss entry animation
        self.entering = True
        self.entry_target_x = con.SCREEN_WIDTH - 250 # Stop here (stop point)

        # Introduction text
        self.intro_timer = 180 # 3 Seconds at 60 FPS
        self.show_intro = True

    def update(self):
        """Boss AI and behavior"""
        if not self.alive:
            return 
        
        # Entry animation
        if self.entering:
            # if enemy has not reached that stop point
            if self.rect.x > self.entry_target_x:
                self.rect.x -= 2 # continue moving (animation)
            else:
                self.entering = False
            return
        
        # Intro timer countdown
        if self.intro_timer > 0:
            self.intro_timer -= 1
            if self.intro_timer == 0:
                self.show_intro = False

        # Update health phase
        health_percent = (self.health / self.max_health) * 100
        if health_percent > 66:
            self.phase = 1
        elif health_percent > 33:
            if self.phase == 1:
                print("Boss Phase 2!")
                self.phase = 2
        else:
            if self.phase == 2:
                print("Boss Phase 3 - Final Stand!")

        # Movement pattern (figure-8 or sine wave)
        self.movement_timer += 1

        if self.phase == 1:
            # Phase 1: Gentle up/down movement (sine wave)
            wave = math.sin(self.movement_timer * 0.02) * 2
            self.rect.y += wave

        elif self.phase == 2:
            # Phase 2: More aggressive movement
            wave = math.sin(self.movement_timer * 0.03) * 3
            self.rect.y += wave
            # Slight horizontal movement
            if self.movement_timer % 120 < 60:
                self.rect.x -= 0.5
            else:
                # move right (off-screen)
                self.rect.x += random.choice([0.5, -0.5])

        else:
            # Phase 3: Erractic movement
            if self.movement_timer % 60 == 0:
                self.vertical_direction *= -1
            self.rect.y += self.vertical_direction * 2

            # Occasional charge toward player
            if self.movement_timer % 300 == 0:
                self.rect.x -= 20
            else:
                self.rect.x += 0.1

        # Keep boss on screen
        if self.rect.top < 50:
            self.rect.top = 50

        if self.rect.bottom > con.SCREEN_HEIGHT - 50:
            self.rect.bottom = con.SCREEN_HEIGHT - 50

        if self.rect.x < con.SCREEN_WIDTH - 400:
            self.rect.x = con.SCREEN_WIDTH - 400

        # Attack patterns based on phase
        if self.phase == 1:
            self.phase1_attacks()
        elif self.phase == 2:
            self.phase2_attacks()
        else:
            self.phase3_attacks()

        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.special_cooldown > 0:
            self.special_cooldown -= 1

    def phase1_attacks(self):
        """Phase 1: Simple single shots"""
        if self.shoot_cooldown == 0:
            self.shoot_single()
            self.shoot_cooldown = 60 # shoot every second

    def phase2_attacks(self):
        """Phase 2: Triple shot spread"""
        if self.shoot_cooldown == 0:
            self.shoot_tripple()
            self.shoot_cooldown = 45 # Faster shooting

    def phase3_attacks(self):
        """Phase 3: Rapid fire + special attacks"""
        # Rapid
        if self.shoot_cooldown == 0:
            self.shoot_triple()
            self.shoot_cooldown = 30 # Very fast shooting

        # Special attack: Spread shot
        if self.special_cooldown == 0:
            self.shoot_spread()
            self.special_cooldown = 120 # Every 2 seconds

    def shoot_single(self):
        """Shoot single bullet at player"""
        bullet = c.Bullet(
            self.rect.left, self.rect.centery,
            'Fireball',
            -1
        )
        g.fireball_group.add(bullet)

    def shoot_tripple(self):
        """Shoot 3 bullets in spread pattern"""
        for angle in [-15, 0, 15]:
            bullet = c.Bullet(
                self.rect.left,
                self.rect.centery,
                'Fireball',
                -1
            )
            # Add angle variation (you'd need to modify Bullet class for this)
            g.fireball_group.add(bullet)

    def shoot_spread(self):
        """Shoot 5 bullets in wide spread"""
        for i in range(5):
            y_offset = (i - 2) * 30 # spread vertically
            bullet = c.Bullet(
                self.rect.left,
                self.rect.centery + y_offset,
                'Fireball',
                -1
            )
            g.fireball_group.add(bullet)

    def draw(self, win):
        """Draw boss with health bar and intro text"""
        # Draw sprite
        win.blit(self.image, self.rect)

        # Draw large heath bar at top of screen
        bar_width = 150
        bar_height = 11
        bar_x = (con.SCREEN_WIDTH - bar_width) - 65 # 65 is offset
        bar_y = 20

        # Background
        pygame.draw.rect(win, (100, 0, 0), (bar_x, bar_y, bar_width, bar_height))

        # Health 
        health_width = int((self.health / self.max_health) * bar_width)

        # Color changes based on phase
        if self.phase == 3:
            health_color  = con.RED 
        elif self.phase == 2:
            health_color = (255, 165, 0) # Orange
        else:
            health_color = con.GREEN

        pygame.draw.rect(win, health_color, (bar_x, bar_y, health_width, bar_height))

        # Border
        pygame.draw.rect(win, (con.WHITE), (bar_x, bar_y, bar_width, bar_height), 1)

        # Boss name
        font = pygame.font.SysFont('arialblack', 16)
        name_text = con.SYSTEM_FONT.render(f'Boss - Phase {self.phase}', True, (con.NICEBLUE))
        win.blit(name_text, (bar_x, bar_y -25))

        # Health number
        health_text = font.render(f'{int(self.health)}/{self.max_health}', True, (con.WHITE))
        text_rect = health_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        win.blit(health_text, text_rect)

        # Introduction text
        if self.show_intro and self.intro_timer > 0:
            intro_font = pygame.font.SysFont('arialblack', 32)
            intro_text = intro_font.render('BOSS APPROACHING!', True, (con.RED))
            intro_rect = intro_text.get_rect(center=(con.SCREEN_WIDTH // 2, con.SCREEN_HEIGHT // 2))

            # Pulsing effect
            alpha = int(128 + 127 * math.sin(self.intro_timer * 0.1))
            intro_surface = pygame.Surface((intro_text.get_width() + 20, intro_text.get_height() + 20))
            intro_surface.set_alpha(alpha)
            intro_surface.fill(con.BLACK)
            win.blit(intro_surface, (intro_rect.x - 10, intro_rect.y - 10))
            win.blit(intro_text, intro_rect)

    def check_and_reset(self):
        """Check if boss is defeated"""
        if self.health <= 0:
            print("Creating boss animation")
            from functions import create_explosion
            create_explosion(
                self.rect.centerx,
                self.rect.centery,
                'large',
                'boss',
                g.explosion_group,
                g.particle_group
            )
            self.health = 0
            self.alive = False
            self.kill()
            return True
        return False
    
