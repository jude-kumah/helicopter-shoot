import pygame
import random
import constants as c
import groups as g
import characters as ch
import ui_elements as ui
import variables as v
import collectives as col
import boss_system as bs
from powerup_system import powerup_manager
from explosion_system import Explosion, ExplosionParticle

def screen_shake(camera_offset, intensity=5, duration=10):
    """
    Screen shake effect for big explosions
    
    TEACHING NOTES:
    ---------------
    Screen shake = camera wobble for impact.
    
    How it works:
    1. Offset camera position randomly
    2. Decrease offset each frame
    3. Return to normal after duration
    
    Apply to your draw calls:
        screen.blit(image, (x + shake_x, y + shake_y))
    
    USAGE:
    ------
    When boss explodes:
        shake_x, shake_y = screen_shake(0, intensity=10, duration=20)
    """

    if duration <= 0:
        return 0, 0
    
    shake_x = random.randint(-intensity, intensity)
    shake_y = random.randint(-intensity, intensity)

    return shake_x, shake_y


shake_x, shake_y = screen_shake(0, intensity=10, duration=20)

def draw_bg(sky, mount, win, scroll):
    sky_width = sky.get_width()
    mount_width = mount.get_width()

    # sky scroll (slower = further away)
    start_x_sky = int(-scroll * 0.5) % sky_width
    for x in range(-sky_width, c.SCREEN_WIDTH + sky_width, sky_width):
        win.blit(sky, (x + shake_x - start_x_sky, 0 + shake_y))
        
    start_x_mount = int(-scroll * 0.6) % mount_width
    mount_y = c.SCREEN_HEIGHT - mount.get_height() + 120
    for x in range(-mount_width, c.SCREEN_WIDTH + mount_width, mount_width):
        win.blit(mount, (x + shake_x - start_x_mount, mount_y + shake_y))

def draw_text(text, x, y, win):
    img = c.SYSTEM_FONT.render(text, True, c.NICEBLUE)
    win.blit(img, (x, y))

def update_score(x, y, win):
    time = int(pygame.time.get_ticks() / 1000)
    score = c.SYSTEM_FONT.render(f'Score : {time}', True, c.NICEBLUE)
    score_rect = score.get_rect(topleft=(x, y))
    win.blit(score, score_rect)

def draw_and_update(win):
    # draw and update sprite groups
    g.player_group.update()
    g.player_group.draw(win)

    g.enemy_group.update()

    # Use custom draw for enemies (shows health bars)
    for enemy in g.enemy_group:
        enemy.draw(win)

    g.boss_group.update()
    
    for boss in g.boss_group:
        boss.draw(win)

    g.bullet_group.update()
    g.bullet_group.draw(win)

    g.fireball_group.update()
    g.fireball_group.draw(win)

    g.iceball_group.update()
    g.iceball_group.draw(win)

    g.coins_group.update()
    g.coins_group.draw(win)

    g.collective_group.update()
    g.collective_group.draw(win)
    
    # handle bullet-enemy collisions
    handle_collisions()

    g.explosion_group.update()
    g.particle_group.update()
    
    g.explosion_group.draw(win)
    g.particle_group.draw(win)


def spawn_objects_from_level(level_manager, scroll, hero):
    """
    Docstring for spawn_objects_from_level
    
    :param level_manager: Professional spawning system using LevelManager
    :param scroll: Description
    :param hero: Description

    How this works:
    1. Calculate the right edge of the screen in world coordinates
    2. Ask level_manager what should spawn based on this position
    3. Spawn those objects at their designated positions

    This ensures:
    - Predicatable design enemy placement
    - No random chaos
    - Level progression that feels intentional
    """

    # World position of screen's right edge
    # If scroll is -1000, and screen width is 800, right edge is at 1800

    screen_right_edge = abs(scroll) + c.SCREEN_WIDTH

    #  Get objects that should spawn
    spawnable = level_manager.get_spawnable_objects(screen_right_edge)

    # spawn enemies
    for enemy_data in spawnable['enemies']:
        # Caculate screen position
        # Objects's world X minus current scroll gives screen X
        screen_x = enemy_data['x'] + scroll # scroll is negative, so this moves it left
        screen_y = enemy_data['y']

        # The enemy class will load images based on enemy_type (default type is 'basic')
        if enemy_data['type'] == 'boss':
            boss = spawn_boss(screen_x, screen_y, ch.hero)
            print("BOSS IS ADDED TO GROUP")
            g.boss_group.add(boss)
            #g.enemy_group.add(boss) # Also add to enemy group for collisions
        else:
            enemy = create_enemy(screen_x, screen_y, enemy_data['type'])
            print("ENEMEY IS ADDED TO GROUP")
            g.enemy_group.add(enemy)

        

    # Spawn collectibles
    for col_data in spawnable['collectibles']:
            screen_x = col_data['x'] + scroll
            screen_y = col_data['y']

            # Create appropriate collectible based on type
            if col_data['type'] == 'health':
                collectible = col.Collective(screen_x, screen_y, ch.hero, 'Health')
                g.collective_group.add(collectible)

            elif col_data['type'] == 'ammo':
                ammo = col.Bullet(screen_x, screen_y, 'Fireball', -1)
                g.bullet_group.add(ammo)

            elif col_data['type'] == 'coin':
                coin = col.AnimativeCoin(screen_x, screen_y, ch.hero)
                g.coins_group.add(coin)

            elif col_data['type'] == 'iceball':
                iceball = col.Bullet(screen_x, screen_y, 'Iceball', -1)
                g.iceball_group.add(iceball)
    

def check_level_completion(level_manager, hero):
    """
    Docstring for check_level_completion
    
    :param level_manager: Description
    :param hero: Description

    Check if player has completed the level
    
    Conditions for completion:
    1. Player reached the end (level_manager.is_level_complete())
    2. Player is still alive

    Returns: True if level complete, False otherwise
    """

    if level_manager.is_level_complete() and hero.alive:
        return True
    return False

def handle_level_complete_screen(win):
    """
    Docstring for handle_level_complete_screen
    
    :param win: Game screen

    Display level complete scree with options
    """

    # Semi-transparent overlay
    overlay = pygame.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(c.BLACK)
    win.blit(overlay, (0, 0))

    # Victory text
    font_big = pygame.font.SysFont('arialblack', 48)
    victory_text = font_big.render('LEVEL COMPLETE!', True, c.LIGHTGREEN)
    victory_rect = victory_text.get_rect(center=(c.SCREEN_WIDTH // 2, 200))
    win.blit(victory_text, victory_rect)

    # Stats (you can add score, time, etc.)
    font_medium = pygame.font.SysFont('arialblack', 24)
    time = int(pygame.time.get_ticks() / 1000)
    stats_text = font_medium.render(f'Time: {time}s', True, c.WHITE)
    starts_rect = stats_text.get_rect(center=(c.SCREEN_WIDTH // 2, 2800))
    win.blit(stats_text, starts_rect)


# Buttons would go here (Continue, Restat, Menu)
# You can resuse your existing button system

# Factory function for creating enemies (professional approach)
def create_enemy(x, y, enemy_type='basic'):
    """
    Docstring for create_enemy
    
    :param x: Description
    :param y: Description
    :param enemy_type: Description

    Factory function to create enemies
    This is cleaner than calling Enemy() directly everywhere
    """
    enemy = ch.Enemy(x, y, enemy_type, ch.hero)
    return enemy

def spawn_boss(x, y, target):
    """
    Spawn a boss enemy

    Usage:
        boss = spawn_boss(SCREEN_WIDTH + 100, SCREEN_HEIGHT // 2, hero)
        boss_group.add(boss)
    """
    return bs.Boss(x, y, target)

def handle_collisions():
    """
    Docstring for handle_collisions

    Handle all game collisions
    - Player bullets vs enemies
    - Enemy fireballs vs player
    - Collectible vs player
    """

    # Player bullets hit enemies
    for bullet in g.bullet_group:
        # return a list of all sprites that collided
        hit_enemies = pygame.sprite.spritecollide(bullet, g.enemy_group, False)
        hit_boss = pygame.sprite.spritecollide(bullet, g.boss_group, False)
        # only process first hit (to avoid being triggered multiple times in the game loop)
        if hit_enemies: 
            enemy = hit_enemies[0]
            enemy.health -= 25 # Damage per bullet
            enemy.check_and_reset()
            bullet.kill()
            break # Bullet can only hit one enemy

        if hit_boss:
            print("BOSS HIT")
            boss = hit_boss[0]
            boss.health -=  15
            boss.check_and_reset()
            bullet.kill()
            break

    # Player iceballs hit enemies (more damage)
    for iceball in g.iceball_group:
        hit_enemies = pygame.sprite.spritecollide(iceball, g.enemy_group, False)
        hit_boss = pygame.sprite.spritecollide(iceball, g.boss_group, False)
        if hit_enemies:
            enemy = hit_enemies[0]
            enemy.health -= 50
            enemy.check_and_reset()
            enemy.dead = True
            iceball.kill()
            break

        if hit_boss:
            boss = hit_boss[0]
            boss.health -= 100 # supposed to be 30
            boss.check_and_reset()
            iceball.kill()
            break

    # Enemy fireballs hit player
    # for fireball in g.fireball_group:
    #     if pygame.sprite.collide_rect(fireball, ch.hero):
    #         if not ch.hero.invincible:
    #             ch.hero.health -= 10
    #             ch.hero.check_and_reset()
    #         fireball.kill()

    # Collectible hit player (only once)
    hit_collectibles = pygame.sprite.spritecollide(ch.hero, g.collective_group, True,)
    for collectible in hit_collectibles:
        # Check which type of collectible was picked
        if collectible.item_type == 'Health':
            ch.hero.health += 20
        if collectible.item_type == 'Ammo':
            ch.hero.ammo += 5
        collectible.kill()

    # Coins hit player
    hit_coins = pygame.sprite.spritecollide(ch.hero, g.coins_group, True)
    for coin in hit_coins:
        ch.hero.coins_collected += 1
        print("Updated self.collected with 1") # only prints once now
        coin.kill()

    # Check power-up collisions
    for powerup in g.powerup_group:
        if pygame.sprite.collide_rect(powerup, ch.hero):
            message = powerup.apply(ch.hero)
            powerup_manager.add_notification(message)
            powerup.kill()



def create_explosion(x, y, size='medium', explosion_type='normal', explosion_group=None, particle_group=None):
    """
    Spawn a complete explosion effect (explosion + particles)
    
    USAGE:
    ------
    When enemy dies:
        create_explosion(enemy.rect.centerx, enemy.rect.centery, 'medium', 'normal', explosion_group, particle_group)
    
    When boss dies:
        create_explosion(boss.rect.centerx, boss.rect.centery, 'large', 'boss', explosion_group, particle_group)
    
    TEACHING NOTES:
    ---------------
    This is a "factory function" - creates multiple related objects at once.
    Pro games use this pattern for:
    - Explosions
    - Powerups
    - Enemy spawning
    - Projectiles
    
    It's cleaner than creating objects manually everywhere.
    """
    
    # Create main explosion
    explosion = Explosion(x, y, size, explosion_type)
    if explosion_group:
        explosion_group.add(explosion)
    
    # Create particles (more for bigger explosions)
    if particle_group:
        particle_counts = {
            'small': 10,
            'medium': 20,
            'large': 40
        }
        num_particles = particle_counts.get(size, 20)
        
        # Particle colors based on explosion type
        if explosion_type == 'boss':
            colors = [(255, 150, 0), (255, 200, 0), (255, 100, 0)]
        elif explosion_type == 'player':
            colors = [(255, 50, 50), (200, 50, 50), (150, 50, 50)]
        else:
            colors = [(255, 200, 100), (255, 150, 50), (255, 100, 0)]
        
        # Spawn particles in all directions
        for _ in range(num_particles):
            angle = random.uniform(0, 360)  # Random direction
            speed = random.uniform(2, 6)  # Random speed
            color = random.choice(colors)
            
            particle = ExplosionParticle(x, y, color, speed, angle)
            particle_group.add(particle)
    
    return explosion

