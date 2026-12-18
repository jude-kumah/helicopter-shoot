"""
level_manager.py - Professional Level Management System

This system handles:
1. Level progression and completion
2. Structured enemy spawning in waves/sections
3. Progress tracking
4. Win conditions
"""



import pygame
import random
import constants as c

# Load enemies
basic = pygame.image.load('assets/images/enemy/rocket/0.png')
# add more later

class LevelManager:
    def __init__(self):
        # Level configuration
        self.level_length = 10000 # total scroll distance for level
        self.current_progress = 0 # how far player has traveled
        self.level_complete = False

        # spawn sections - divide level into manageable chunks
        self.sections = self.create_level_sections()
        self.current_section = 0
        self.spawned_in_section = set() # track what's been spawned

    def create_level_sections(self):
        """
        Professional approach: Define level as sections with specific spawns
        Each has a distance range and spawn configurations
        """
        sections = [
            # sections 0: easy start (0-2000 units)
            {
                'start': 0,
                'end': 2000,
                'enemies': [
                    {'type': basic, 'x': 500, 'y': 150, 'id': 'e1'},
                    {'type': basic, 'x': 800, 'y': 300, 'id': 'e2'},
                    {'type': basic, 'x': 1200, 'y': 200, 'id': 'e3'},
                ],
                'collectibles': [
                    {'type': 'ammo', 'x': 600, 'y': 250, 'id': 'c1'},
                    {'type': 'health', 'x': 1000, 'y': 350, 'id': 'c1'},
                ]
            }, 
        ]
        return sections
    
    def update(self, scroll_distance):
        """
        Docstring for update
        
        :param self: Description
        :param scroll_distance: Absolute value of your negative scroll

        Update level progress based on how far the player has scrolled
        """

        self.current_progress = abs(scroll_distance)

        # check for level completion
        if self.current_progress >= self.level_length:
            self.level_complete = True

        # update current section
        for i, section in enumerate(self.sections):
            if section['start'] <= self.current_progress < section['end']:
                if i != self.current_section:
                    self.current_section = i
                    self.spawned_in_section.clear() # reset spawned items
                break

    def get_spawnable_objects(self, screen_right_edge):
        """
        Docstring for get_spawnable_objects
        
        :param self: Description
        :param screen_right_edge: The world position of the right edge of screen: this is calculated as -> abs(scroll) + SCREEN_WIDTH

        Returns objects that should be spawned based on current progress
        """
        spawnable = {'enemies': [], 'collectibles': [], 'powerups': []}

        if self.level_complete:
            return spawnable
        
        section = self.sections[self.current_section]

        # check enemies that should spawn
        for enemy in section['enemies']:
            spawn_world_x = enemy['x']
            obj_id = enemy['id']

            # spawn if:
            # 1. Not already spawned
            # 2. Object is near the right edge of screen (about to come into view)

            if obj_id not in self.spawned_in_section:
                if screen_right_edge >= spawn_world_x - 200: # 200px buffer
                    spawnable['enemies'].append(enemy)
                    self.spawned_in_section.add(obj_id) # add an object to a set

        # check collectibles that should spawn
        for collectible in section['collectibles']:
            spawn_world_x = collectible['x']
            obj_id = collectible['id']

            if obj_id not in self.spawned_in_section:
                if screen_right_edge >= spawn_world_x - 200:
                    spawnable['collectibles'].append(collectible)
                    self.spawned_in_section.add(obj_id)

        # check powerups that should spawn
        for powerup in section.get('powerups', []):
            spawn_world_x = powerup['x']
            obj_id = powerup['id']
        
            if obj_id not in self.spawned_in_section:
                if screen_right_edge >= spawn_world_x - 200:
                    spawnable['powerups'].append(powerup)
                    self.spawned_in_section.add(obj_id)
    
    def get_progress_percentage(self):
        """
        Docstring for get_progress_percentage
        
        :param self: Description

        Returns completion percentage for UI display
        """
        return (self.current_progress / self.level_length) * 100
    
    def is_level_complete(self):
        """
        Docstring for is_level_complete
        
        :param self: Description

        Check if level is finished
        """
        return self.level_complete
    
    def reset(self):
        """
        Docstring for reset
        
        :param self: Description

        Reset level for replay
        """
        self.current_progress = 0
        self.level_complete = False
        self.current_section = 0
        self.spawned_in_section.clear()

        
# Progress bar UI element
class ProgressBar:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def draw(self, win, percentage):
        """
        Docstring for draw
        
        :param self: Description
        :param win: Description
        :param percentage: Description

        Draw progress bar showing level completion
        """
        # Background
        pygame.draw.rect(win, c.GRAY, (self.x, self.y, self.width, self.height))

        # Progress fill
        fill_width = int((percentage / 100) * self.width)
        pygame.draw.rect(win, c.LIGHTGREEN, (self.x, self.y, fill_width, self.height))

        # Border
        pygame.draw.rect(win, c.WHITE, (self.x, self.y, self.width, self.height), 2)

        # Percentage text
        font = c.SYSTEM_FONT
        text = font.render(f'{int(percentage)}%', True, c.WHITE)
        text_rect = text.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        win.blit(text, text_rect)