

"""
Create this file: create_levels.py

Run this once to generate your level JSON files
Then you can edit them manually or with a level editor later
"""

import json
import os

def create_levels_directory():
    """Create the levels directory if it doesn't exist"""
    if not os.path.exists('./levels'):
        os.makedirs('./levels')
        print("Created ./levels/ directory")

def create_level_1():
    """Level 1: Tutorial - Easy introduction"""
    level_data = {
        "name": "Training Flight",
        "level_length": 6000,
        "difficulty": "easy",
        "sections": [
            {
                "name": "Introduction",
                "start": 0,
                "end": 2000,
                "enemies": [
                    {"id": "e1", "type": "basic", "x": 800, "y": 200},
                    {"id": "e2", "type": "basic", "x": 1200, "y": 350},
                    {"id": "e3", "type": "basic", "x": 1600, "y": 250},
                    {"id": "b1", "type": "boss", "x": 5500, "y": 250}
                ],
                "collectibles": [
                    {"id": "c1", "type": "ammo", "x": 1000, "y": 300},
                    {"id": "c2", "type": "health", "x": 1400, "y": 200}
                ]
            },
            {
                "name": "First Challenge",
                "start": 2000,
                "end": 4000,
                "enemies": [
                    {"id": "e4", "type": "basic", "x": 2300, "y": 150},
                    {"id": "e5", "type": "fast", "x": 2800, "y": 400},
                    {"id": "e6", "type": "basic", "x": 3200, "y": 250},
                    {"id": "e7", "type": "basic", "x": 3600, "y": 350}
                ],
                "collectibles": [
                    {"id": "c3", "type": "coin", "x": 2500, "y": 275},
                    {"id": "c4", "type": "ammo", "x": 3400, "y": 300}
                ]
            },
            {
                "name": "Final Test",
                "start": 4000,
                "end": 6000,
                "enemies": [
                    {"id": "e8", "type": "formation", "x": 4300, "y": 150},
                    {"id": "e9", "type": "formation", "x": 4300, "y": 250},
                    {"id": "e10", "type": "formation", "x": 4300, "y": 350},
                    {"id": "e11", "type": "tank", "x": 5200, "y": 250}
                ],
                "collectibles": [
                    {"id": "c5", "type": "health", "x": 4800, "y": 300},
                    {"id": "c6", "type": "iceball", "x": 5500, "y": 250}
                ]
            }
        ]
    }
    
    with open('./levels/level_1.json', 'w') as f:
        json.dump(level_data, f, indent=2)
    print("Created level_1.json - Training Flight")


def create_level_2():
    """Level 2: Desert Storm - Medium difficulty"""
    level_data = {
        "name": "Desert Storm",
        "level_length": 8000,
        "difficulty": "medium",
        "sections": [
            {
                "name": "Desert Entry",
                "start": 0,
                "end": 2500,
                "enemies": [
                    {"id": "e1", "type": "fast", "x": 600, "y": 150},
                    {"id": "e2", "type": "fast", "x": 900, "y": 400},
                    {"id": "e3", "type": "basic", "x": 1300, "y": 250},
                    {"id": "e4", "type": "tank", "x": 1800, "y": 300},
                    {"id": "e5", "type": "basic", "x": 2200, "y": 200}
                ],
                "collectibles": [
                    {"id": "c1", "type": "ammo", "x": 1000, "y": 275},
                    {"id": "c2", "type": "coin", "x": 1500, "y": 350},
                    {"id": "c3", "type": "health", "x": 2000, "y": 250}
                ]
            },
            {
                "name": "Enemy Squadron",
                "start": 2500,
                "end": 5000,
                "enemies": [
                    {"id": "e6", "type": "formation", "x": 2800, "y": 150},
                    {"id": "e7", "type": "formation", "x": 2800, "y": 250},
                    {"id": "e8", "type": "formation", "x": 2800, "y": 350},
                    {"id": "e9", "type": "fast", "x": 3300, "y": 100},
                    {"id": "e10", "type": "fast", "x": 3300, "y": 450},
                    {"id": "e11", "type": "tank", "x": 3900, "y": 250},
                    {"id": "e12", "type": "formation", "x": 4400, "y": 200},
                    {"id": "e13", "type": "formation", "x": 4400, "y": 350}
                ],
                "collectibles": [
                    {"id": "c4", "type": "iceball", "x": 3200, "y": 275},
                    {"id": "c5", "type": "ammo", "x": 3800, "y": 400},
                    {"id": "c6", "type": "coin", "x": 4200, "y": 300},
                    {"id": "c7", "type": "health", "x": 4700, "y": 250}
                ]
            },
            {
                "name": "Heavy Resistance",
                "start": 5000,
                "end": 8000,
                "enemies": [
                    {"id": "e14", "type": "tank", "x": 5300, "y": 150},
                    {"id": "e15", "type": "tank", "x": 5300, "y": 400},
                    {"id": "e16", "type": "formation", "x": 5900, "y": 200},
                    {"id": "e17", "type": "formation", "x": 6100, "y": 250},
                    {"id": "e18", "type": "formation", "x": 6300, "y": 300},
                    {"id": "e19", "type": "formation", "x": 6500, "y": 350},
                    {"id": "e20", "type": "tank", "x": 7000, "y": 275},
                    {"id": "e21", "type": "fast", "x": 7400, "y": 150},
                    {"id": "e22", "type": "fast", "x": 7400, "y": 400}
                ],
                "collectibles": [
                    {"id": "c8", "type": "health", "x": 5600, "y": 275},
                    {"id": "c9", "type": "ammo", "x": 6200, "y": 150},
                    {"id": "c10", "type": "iceball", "x": 6800, "y": 350},
                    {"id": "c11", "type": "coin", "x": 7200, "y": 275}
                ]
            }
        ]
    }
    
    with open('./levels/level_2.json', 'w') as f:
        json.dump(level_data, f, indent=2)
    print("Created level_2.json - Desert Storm")


def create_level_3():
    """Level 3: Final Assault - Hard difficulty"""
    level_data = {
        "name": "Final Assault",
        "level_length": 10000,
        "difficulty": "hard",
        "sections": [
            {
                "name": "Hostile Territory",
                "start": 0,
                "end": 3000,
                "enemies": [
                    {"id": "e1", "type": "fast", "x": 500, "y": 150},
                    {"id": "e2", "type": "fast", "x": 700, "y": 400},
                    {"id": "e3", "type": "formation", "x": 1100, "y": 200},
                    {"id": "e4", "type": "formation", "x": 1100, "y": 350},
                    {"id": "e5", "type": "tank", "x": 1600, "y": 275},
                    {"id": "e6", "type": "formation", "x": 2000, "y": 150},
                    {"id": "e7", "type": "formation", "x": 2200, "y": 250},
                    {"id": "e8", "type": "formation", "x": 2400, "y": 350},
                    {"id": "e9", "type": "tank", "x": 2700, "y": 200}
                ],
                "collectibles": [
                    {"id": "c1", "type": "ammo", "x": 900, "y": 275},
                    {"id": "c2", "type": "health", "x": 1800, "y": 350},
                    {"id": "c3", "type": "iceball", "x": 2500, "y": 250}
                ]
            },
            {
                "name": "Overwhelming Force",
                "start": 3000,
                "end": 6500,
                "enemies": [
                    {"id": "e10", "type": "formation", "x": 3200, "y": 100},
                    {"id": "e11", "type": "formation", "x": 3200, "y": 200},
                    {"id": "e12", "type": "formation", "x": 3200, "y": 300},
                    {"id": "e13", "type": "formation", "x": 3200, "y": 400},
                    {"id": "e14", "type": "tank", "x": 3700, "y": 150},
                    {"id": "e15", "type": "tank", "x": 3700, "y": 400},
                    {"id": "e16", "type": "fast", "x": 4200, "y": 100},
                    {"id": "e17", "type": "fast", "x": 4400, "y": 450},
                    {"id": "e18", "type": "formation", "x": 4800, "y": 200},
                    {"id": "e19", "type": "formation", "x": 5000, "y": 275},
                    {"id": "e20", "type": "formation", "x": 5200, "y": 350},
                    {"id": "e21", "type": "tank", "x": 5600, "y": 250},
                    {"id": "e22", "type": "tank", "x": 6000, "y": 300}
                ],
                "collectibles": [
                    {"id": "c4", "type": "health", "x": 3500, "y": 275},
                    {"id": "c5", "type": "ammo", "x": 4000, "y": 250},
                    {"id": "c6", "type": "coin", "x": 4600, "y": 350},
                    {"id": "c7", "type": "iceball", "x": 5400, "y": 275},
                    {"id": "c8", "type": "health", "x": 6200, "y": 250}
                ]
            },
            {
                "name": "Last Stand",
                "start": 6500,
                "end": 10000,
                "enemies": [
                    {"id": "e23", "type": "formation", "x": 6700, "y": 150},
                    {"id": "e24", "type": "formation", "x": 6700, "y": 250},
                    {"id": "e25", "type": "formation", "x": 6700, "y": 350},
                    {"id": "e26", "type": "tank", "x": 7200, "y": 200},
                    {"id": "e27", "type": "tank", "x": 7200, "y": 350},
                    {"id": "e28", "type": "fast", "x": 7600, "y": 100},
                    {"id": "e29", "type": "fast", "x": 7800, "y": 450},
                    {"id": "e30", "type": "formation", "x": 8200, "y": 175},
                    {"id": "e31", "type": "formation", "x": 8400, "y": 275},
                    {"id": "e32", "type": "formation", "x": 8600, "y": 375},
                    {"id": "e33", "type": "tank", "x": 9000, "y": 250},
                    {"id": "e34", "type": "tank", "x": 9400, "y": 300}
                ],
                "collectibles": [
                    {"id": "c9", "type": "ammo", "x": 7000, "y": 275},
                    {"id": "c10", "type": "health", "x": 7500, "y": 250},
                    {"id": "c11", "type": "iceball", "x": 8000, "y": 275},
                    {"id": "c12", "type": "ammo", "x": 8500, "y": 300},
                    {"id": "c13", "type": "health", "x": 9200, "y": 275}
                ]
            }
        ]
    }
    
    with open('./levels/level_3.json', 'w') as f:
        json.dump(level_data, f, indent=2)
    print("Created level_3.json - Final Assault")


if __name__ == "__main__":
    print("Creating level files...")
    create_levels_directory()
    create_level_1()
    create_level_2()
    create_level_3()
    print("\nDone! You now have 3 levels in ./levels/ directory")
    print("\nLevel progression:")
    print("1. Training Flight (Easy) - 6000 units")
    print("2. Desert Storm (Medium) - 8000 units")
    print("3. Final Assault (Hard) - 10000 units")