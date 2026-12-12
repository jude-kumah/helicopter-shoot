"""
Docstring for helicopter-shoot.advanced_level_manager

Professional JSON-based level system

This takes our system to the next level:
- Levels stored in JSON files
- Easy for non-programmers to create levels
- Industry-standard approach
"""

import json 
import constants as c
import os

class AdvancedLevelManager:
    def __init__(self, level_file):
        """
        Load level from JSON file

        Args:
            level_file: Path to JSON level definition
        """

        # Level Information
        self.level_data = self.load_level(level_file)
        self.level_length = self.level_data['level_length']
        self.level_name = self.level_data['name']
        self.sections = self.level_data['sections']
        self.level_music = self.level_data['music']
        self.bg_speed = self.level_data['background_speed']

        # Progress tracking
        self.current_progress = 0
        self. current_section = 0
        self.spawned_in_section = set() # tracked spawned objects
        self.level_complete = False

    def load_level(self, filepath):
        """
        Load level data from JSON file
        """
        try:
            with open(filepath, 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            print(f'Level file {filepath} not found!')
            return self.get_default_level()
        except json.JSONDecodeError:
            print(f'Error parsing {filepath}!')
            return self.get_default_level()

    def get_default_level(self):
        """Fallback level if file loading fails"""
        return {
            'name': 'Default Level',
            'level_length' : 5000,
            'sections': [
                {
                    'start': 0,
                    'end': 5000,
                    'enemies': [],
                    'collectibles': []
                }
            ]
        }
    
    def update(self, scroll_distance):
        """Update level progress"""
        self.current_progress = abs(scroll_distance)

        if self.current_progress >= self.level_length:
            self.level_complete = True
            return

        # Update current section
        for i, section in enumerate(self.sections):
            # check if progress has not reached end of level
            if section['start'] <= self.current_progress < section['end']:
                if i != self.current_section:
                    self.current_section = i
                    self.spawned_in_section.clear()   
                break

    def get_spawnable_objects(self, screen_right_edge):
        """Get objects to spawn based on screen position"""
        spawnable = {'enemies': [], 'collectibles': [], 'powerups': []}

        # Return spawnable if level and section has ended
        if self.level_complete or self.current_section >= len(self.sections):
            return spawnable
        
        # Get current section
        section = self.sections[self.current_section]

        # Spawn enemies
        for enemy in section.get('enemies', []):
            obj_id = enemy['id']
            spawn_x = enemy['x']

            if obj_id not in self.spawned_in_section:
                if screen_right_edge >= spawn_x - 200:
                    spawnable['enemies'].append(enemy)
                    self.spawned_in_section.add(obj_id)


        # Spawn collectibles
        for collectible in section.get('collectibles', []):
            obj_id = collectible['id']
            spawn_x = collectible['x']

            if obj_id not in self.spawned_in_section:
                if screen_right_edge >= spawn_x - 200:
                    spawnable['collectibles'].append(collectible)
                    self.spawned_in_section.add(obj_id)

        # Spawn power-ups 
        for powerup in section.get('powerups', []):
            obj_id = powerup['id']
            spawn_x = powerup['x']

            if obj_id not in self.spawned_in_section:
                if screen_right_edge >= spawn_x - 200:
                    spawnable['powerups'].append(powerup)
                    self.spawned_in_section.add(obj_id)

        return spawnable
    
    def get_progress_percentage(self):
        """Get completion percentage"""
        return min(100, (self.current_progress / self.level_length) * 100)
    
    def is_level_complete(self):
        """Check if level is complete"""
        return self.level_complete
    
    def reset(self):
        """Reset level state"""
        self.current_progress = 0
        self.level_complete = False
        self.current_section = 0
        self.spawned_in_section.clear()

    def get_level_info(self):
        """Get level metadata"""
        return {
            'name': self.level_name,
            'length': self.level_length,
            'sections': len(self.sections),
            'music': self.level_music,
            'background_speed': self.bg_speed
        }
        

class LevelSelectManager:
    """
    Manages mutiple levels
    Professional games have level selection screens
    """
    def __init__(self):
        self.levels = []
        self.current_level_index = 0
        self.completed_levels = set() # store completed levels

    def load_campaign(self, levels_directory):
        """
        Load all levels from a directory
        
        Structure:
        levels/
            level_1.json
            level_2.json
            level_3.json
        """

        if not os.path.exists(levels_directory):
            print(f'Levels directory {levels_directory} not found!')
            return
        
        # Get all JSON files
        # Return sorted list (ascending order)
        level_files = sorted([
            f for f in os.listdir(levels_directory)
            if f.endswith('.json')
        ])

        # Join the paths in levels_directory
        self.levels = [
            os.path.join(levels_directory, f)
            for f in level_files
        ]

    def get_current_level(self):
        """Get current level file path"""
        if self.current_level_index < len(self.levels):
            return self.levels[self.current_level_index]
        return None
    
    def advance_to_next_level(self):
        """Move to next level"""
        self.completed_levels.add(self.current_level_index)
        self.current_level_index += 1
        return self.get_current_level()
    
    def is_campaign_complete(self):
        """Check if all levels completed"""
        return self.current_level_index >= len(self.levels)
    
    def select_level(self, index):
        """Select a specific level (for level select screen)"""
        if 0 <= index < len(self.levels):
            self.current_level_index = index
            return True
        return False

    def get_level_info(self, index):
        """Get info about a specific level for UI display"""
        if 0 <= index < len(self.levels):
            level_mgr = AdvancedLevelManager(self.levels[index])
            return level_mgr.get_level_info()
        return None
    

