"""
Professional Sound System

Teaches:
1. pygame.mixer for audio
2. Sound effect management
3. Volume control
4. Music vs sound effects

Industry Standard:
- Separate music and SFX
- Volume controls
- Mute option
- Sound pooling (play multiple at once)
"""

import pygame
import os

class SoundManager:
    """
    Manages all game audio

    Features:
    - Background music looping
    - Sound effects
    - Volume control
    - Mute functionality
    """


    def __init__(self):
        # Initialize pygame mixer
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

        # Volume settings (0.0 to 1.0)
        self.music_volume = 0.2
        self.sfx_volume = 0.8
        self.muted = False

        # Sound effects dictionary
        self.sounds = {}

        # Music
        self.current_music = None

        # Load sounds
        self.load_sounds()

    def load_sounds(self):
        """
        Load all sound effects

       File Structure:
        ./sounds/
          ├── shoot.wav
          ├── explosion.wav
          ├── hit.wav
          ├── collect.wav
          ├── powerup.wav
          └── boss_warning.wav/
        """

        sound_files = {
            'shot': './helicopter-shoot/sounds/player_shoot.wav',
            'enemy_shoot': './helicopter-shoot/sounds/enemy_shoot.mp3',
            'explosion': './helicopter-shoot/sounds/explosion.wav',
            'hit': './helicopter-shoot/sounds/hit.wav',
            'collect': './helicopter-shoot/sounds/collect.wav',
            'powerup': './helicopter-shoot/sounds/powerup.wav',
            'boss_warning': './helicopter-shoot/sounds/boss_warning.wav',
            'level_complete': './helicopter-shoot/sounds/level_complete.wav',
            'game_over': './helicopter-shoot/sounds/game_over.wav',
        }

        for name, path in sound_files.items():
            try:
                sound = pygame.mixer.Sound(path)
                sound.set_volume(self.sfx_volume)
                self.sounds[name] = sound
                print(f'Loaded sound: {name}')
            except:
                print(f'Could not load: {path}')
                # Create placeholder (silent sound)
                self.sounds[name] = None

    def play_sound(self, sound_name):
        """
        Play a sound effect

        Usage:
        sound_manager.play_sound('shoot')
        """

        if self.muted:
            return
        
        if sound_name in self.sounds and self.sounds[sound_name]:
            self.sounds[sound_name].play()

    def play_music(self, music_file, loops=-1):
        """
        Play background music
         
        Args:
            music_file: Path to music file
            loops: -1 for infinit loop, 0 for once
        """
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(loops)
            self.current_music = music_file
            print(f'Playing music: {music_file}')
        except:
            print(f'Could not load music: {music_file}')

    def stop_music(self):
        """Stop background music"""
        pygame.mixer.music.stop()

    def pause_music(self):
        """Pause background music"""
        pygame.mixer.music.pause()

    def unpause_music(self):
        """Resume pased music"""
        pygame.mixer.music.unpause()

    def set_music_volume(self, volume):
        """Set music volume (0.0 to 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, volume):
        """Set sound effects volume (0.0 to 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            if sound:
                sound.set_volume(self.sfx_volume)

    def toggle_mute(self):
        """Toggle mute on/off"""
        self.muted = not self.muted
        if self.muted:
            pygame.mixer.music.set_volume(0)
            for sound in self.sounds.values():
                if sound:
                    sound.set_volume(0)
        else:
            pygame.mixer.music.set_volume(self.music_volume)
            for sound in self.sounds.values():
                if sound:
                    sound.set_volume(self.sfx_volume)


# Global sound manager instance
sound_manager = SoundManager()