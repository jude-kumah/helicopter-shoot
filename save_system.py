"""
save_system.py - Professional Save/Load System

Features:
1. Save game progress
2. Track completed levels
3. Store high scores
4. Save player upgrades
5. Auto-save functionality
"""

import json
import os
from datetime import datetime

class SaveSystem:
    def __init__(self, save_file='savegame.json'):
        self.save_file = save_file
        self.data = self.load_or_create()
    
    def load_or_create(self):
        """Load existing save or create new one"""
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, 'r') as f:
                    data = json.load(f)
                    print(f"✅ Loaded save file: {self.save_file}")
                    return data
            except json.JSONDecodeError:
                print(f"⚠️  Corrupted save file, creating new one")
                return self.create_new_save()
        else:
            print(f"📝 No save file found, creating new one")
            return self.create_new_save()
    
    def create_new_save(self):
        """Create a fresh save file"""
        return {
            'version': '1.0',
            'created': datetime.now().isoformat(),
            'last_played': datetime.now().isoformat(),
            'player': {
                'name': 'Pilot',
                'total_playtime': 0,
                'deaths': 0,
                'kills': 0,
            },
            'campaign': {
                'current_level': 0,
                'completed_levels': [],
                'unlocked_levels': [0],  # First level always unlocked
            },
            'levels': {},  # Individual level data
            'upgrades': {
                'max_health': 100,
                'max_ammo': 20, # must be 20
                'max_iceballs': 90, # must be 3
                'damage_multiplier': 1.0,
                'speed_multiplier': 1.0,
            },
            'achievements': [],
            'settings': {
                'music_volume': 0.7,
                'sfx_volume': 0.8,
                'difficulty': 'normal',
            },
            'statistics': {
                'total_score': 0,
                'highest_score': 0,
                'enemies_killed': 0,
                'bullets_fired': 0,
                'accuracy': 0.0,
            }
        }
    
    def save(self):
        """Save current progress"""
        self.data['last_played'] = datetime.now().isoformat()
        
        try:
            with open(self.save_file, 'w') as f:
                json.dump(self.data, f, indent=2)
            print(f"💾 Game saved successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to save: {e}")
            return False
    
    def auto_save(self):
        """Auto-save (silent)"""
        self.save()
    
    # ============= CAMPAIGN PROGRESS =============
    
    def complete_level(self, level_index, score, time_taken, stats=None):
        """Mark level as completed and save stats"""
        # Add to completed levels
        if level_index not in self.data['campaign']['completed_levels']:
            self.data['campaign']['completed_levels'].append(level_index)
        
        # Unlock next level
        next_level = level_index + 1
        if next_level not in self.data['campaign']['unlocked_levels']:
            self.data['campaign']['unlocked_levels'].append(next_level)
        
        # Save level-specific data
        level_key = f'level_{level_index + 1}'
        if level_key not in self.data['levels']:
            self.data['levels'][level_key] = {
                'completed': True,
                'best_score': score,
                'best_time': time_taken,
                'attempts': 1,
                'stars': self.calculate_stars(score, time_taken),
            }
        else:
            # Update if better
            level_data = self.data['levels'][level_key]
            level_data['attempts'] += 1
            if score > level_data['best_score']:
                level_data['best_score'] = score
            if time_taken < level_data['best_time']:
                level_data['best_time'] = time_taken
            level_data['stars'] = max(level_data['stars'], 
                                     self.calculate_stars(score, time_taken))
        
        # Update statistics
        if stats:
            self.data['statistics']['enemies_killed'] += stats.get('kills', 0)
            self.data['statistics']['bullets_fired'] += stats.get('shots', 0)
        
        self.save()
    
    def calculate_stars(self, score, time_taken):
        """Calculate 1-3 star rating"""
        # Simple star system
        if score > 1000 and time_taken < 120:
            return 3
        elif score > 500:
            return 2
        else:
            return 1
    
    def is_level_unlocked(self, level_index):
        """Check if level is unlocked"""
        return level_index in self.data['campaign']['unlocked_levels']
    
    def is_level_completed(self, level_index):
        """Check if level is completed"""
        return level_index in self.data['campaign']['completed_levels']
    
    def get_level_stats(self, level_index):
        """Get stats for a specific level"""
        level_key = f'level_{level_index + 1}'
        return self.data['levels'].get(level_key, None)
    
    # ============= PLAYER UPGRADES =============
    
    def upgrade_stat(self, stat_name, amount):
        """Upgrade a player stat"""
        if stat_name in self.data['upgrades']:
            self.data['upgrades'][stat_name] += amount
            self.save()
            return True
        return False
    
    def get_upgrade_level(self, stat_name):
        """Get current upgrade level"""
        return self.data['upgrades'].get(stat_name, 0)
    
    def apply_upgrades_to_player(self, player):
        """Apply saved upgrades to player object"""
        upgrades = self.data['upgrades']
        player.max_health = upgrades['max_health']
        player.health = player.max_health
        player.max_ammo = upgrades['max_ammo']
        player.ammo = player.max_ammo
        player.max_iceball = upgrades['max_iceballs']
        player.iceball = player.max_iceball
        # Apply multipliers if you implement them
    
    # ============= ACHIEVEMENTS =============
    
    def unlock_achievement(self, achievement_id, title, description):
        """Unlock an achievement"""
        achievement = {
            'id': achievement_id,
            'title': title,
            'description': description,
            'unlocked_at': datetime.now().isoformat()
        }
        
        # Check if already unlocked
        if not any(a['id'] == achievement_id for a in self.data['achievements']):
            self.data['achievements'].append(achievement)
            self.save()
            return True
        return False
    
    def check_achievements(self, player, campaign):
        """Check and unlock achievements"""
        achievements = []
        
        # First level completed
        if len(self.data['campaign']['completed_levels']) == 1:
            if self.unlock_achievement('first_blood', 'First Blood', 
                                      'Complete your first level'):
                achievements.append('First Blood')
        
        # All levels completed
        if len(self.data['campaign']['completed_levels']) >= 3:
            if self.unlock_achievement('ace_pilot', 'Ace Pilot', 
                                      'Complete all levels'):
                achievements.append('Ace Pilot')
        
        # Kill count
        if self.data['statistics']['enemies_killed'] >= 100:
            if self.unlock_achievement('centurion', 'Centurion', 
                                      'Kill 100 enemies'):
                achievements.append('Centurion')
        
        # Perfect level (no damage)
        if hasattr(player, 'damage_taken_this_level') and player.damage_taken_this_level == 0:
            if self.unlock_achievement('untouchable', 'Untouchable', 
                                      'Complete a level without taking damage'):
                achievements.append('Untouchable')
        
        return achievements
    
    # ============= STATISTICS =============
    
    def update_statistics(self, **kwargs):
        """Update game statistics"""
        for key, value in kwargs.items():
            if key in self.data['statistics']:
                self.data['statistics'][key] += value
        self.save()
    
    def get_statistics(self):
        """Get all statistics"""
        return self.data['statistics']
    
    # ============= SETTINGS =============
    
    def update_setting(self, setting_name, value):
        """Update a game setting"""
        if setting_name in self.data['settings']:
            self.data['settings'][setting_name] = value
            self.save()
    
    def get_setting(self, setting_name):
        """Get a game setting"""
        return self.data['settings'].get(setting_name)
    
    # ============= UTILITY =============
    
    def reset_campaign(self):
        """Reset campaign progress (keep upgrades)"""
        self.data['campaign']['completed_levels'] = []
        self.data['campaign']['unlocked_levels'] = [0]
        self.data['campaign']['current_level'] = 0
        self.data['levels'] = {}
        self.save()
    
    def reset_all(self):
        """Complete reset"""
        self.data = self.create_new_save()
        self.save()
    
    def export_save(self, filename=None):
        """Export save to a backup file"""
        if filename is None:
            filename = f'savegame_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        with open(filename, 'w') as f:
            json.dump(self.data, f, indent=2)
        print(f"💾 Save exported to {filename}")


# Global save system instance
save_system = SaveSystem()


