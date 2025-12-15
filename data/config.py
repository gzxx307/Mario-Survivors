# This file configures various parameters for the entire game,
# including initial values and numerical adjustments.
# You can freely modify these parameters to adjust or debug this program.
# It is also recommended to add your own parameters here for more convenient development.


# Weapon Buff System Configurations
BUFF_TYPES = {
    # Add New Weapon
    'tracking_fireball': {
        'name': 'Tracking Fireball',
        'description': 'Fire a homing fireball every 8s',
        'type': 'weapon',
        'color': (255, 100, 0),  # orange
        'icon_color': (255, 150, 50)  # light orange
    },
    'parabolic_particle': {
        'name': 'Holy Water',
        'description': 'Throw 2 particles upward every 3s',
        'type': 'weapon',
        'color': (100, 100, 255),  # blue
        'icon_color': (150, 150, 255)  # light blue
    },

    # TrackingFireball
    'tracking_speed_up': {
        'name': 'Swift Tracker',
        'description': 'Tracking fireball flies 25% faster',
        'type': 'weapon_upgrade',
        'weapon': 'tracking_fireball',
        'color': (255, 140, 0),  # orange
        'icon_color': (255, 180, 50),  # light orange
        'effect': {'tracking_speed': 0.25}
    },
    'tracking_explosion_up': {
        'name': 'Big Bang',
        'description': 'Explosion radius +25%',
        'type': 'weapon_upgrade',
        'weapon': 'tracking_fireball',
        'color': (255, 80, 0),  # red-orange
        'icon_color': (255, 120, 50),  # orange
        'effect': {'explosion_radius': 0.25}
    },
    'tracking_cooldown_down': {
        'name': 'Rapid Tracker',
        'description': 'Tracking fireball cooldown -15%',
        'type': 'weapon_upgrade',
        'weapon': 'tracking_fireball',
        'color': (255, 160, 60),  # soft orange
        'icon_color': (255, 200, 100),  # pale orange
        'effect': {'tracking_cooldown': 0.15}
    },
    'tracking_multi': {
        'name': 'Double Tracker',
        'description': 'Fire 1 more tracking fireball',
        'type': 'weapon_upgrade',
        'weapon': 'tracking_fireball',
        'color': (255, 120, 30),  # orange
        'icon_color': (255, 160, 80),  # light orange
        'effect': {'tracking_count': 1}
    },

    # ParabolicParticle (Holy Water/Holy Shower)
    'parabolic_count_up': {
        'name': 'Holy Shower',
        'description': 'Throw 1 more particle each time',
        'type': 'weapon_upgrade',
        'weapon': 'parabolic_particle',
        'color': (80, 80, 255),  # bright blue
        'icon_color': (130, 130, 255),  # soft blue
        'effect': {'parabolic_count': 1}
    },
    'parabolic_cooldown_down': {
        'name': 'Blessing Speed',
        'description': 'Holy Water cooldown -20%',
        'type': 'weapon_upgrade',
        'weapon': 'parabolic_particle',
        'color': (120, 120, 255),  # light blue
        'icon_color': (170, 170, 255),  # pale blue
        'effect': {'parabolic_cooldown': 0.2}
    },
    'parabolic_speed_up': {
        'name': 'Power Throw',
        'description': 'Particles fly 30% further',
        'type': 'weapon_upgrade',
        'weapon': 'parabolic_particle',
        'color': (60, 60, 200),  # deep blue
        'icon_color': (110, 110, 230),  # medium blue
        'effect': {'parabolic_speed': 0.3}
    },
    'parabolic_spread': {
        'name': 'Wide Spray',
        'description': 'Particles spread wider angle',
        'type': 'weapon_upgrade',
        'weapon': 'parabolic_particle',
        'color': (100, 150, 255),  # sky blue
        'icon_color': (150, 200, 255),  # light sky blue
        'effect': {'parabolic_spread': 1}
    },

    # Mario's buffs
    'speed_up': {
        'name': 'Speed Boost',
        'description': 'Increase movement speed by 15%',
        'type': 'stat',
        'color': (0, 255, 100),  # green
        'icon_color': (100, 255, 150),  # light green
        'effect': {'speed_multiplier': 0.15}
    },
    'extra_life': {
        'name': 'Extra Life',
        'description': 'Gain 1 extra life',
        'type': 'stat',
        'color': (255, 0, 100),  # pink
        'icon_color': (255, 100, 150),  # light pink
        'effect': {'lives': 1}
    },
    'jump_boost': {
        'name': 'Jump Boost',
        'description': 'Increase jump height by 20%',
        'type': 'stat',
        'color': (255, 255, 0),  # yellow
        'icon_color': (255, 255, 100),  # light yellow
        'effect': {'jump_multiplier': 0.2}
    },
    'exp_boost': {
        'name': 'EXP Boost',
        'description': 'Gain 25% more experience',
        'type': 'stat',
        'color': (200, 0, 255),  # purple
        'icon_color': (220, 100, 255),  # light purple
        'effect': {'exp_multiplier': 0.25}
    },
    'fire_rate_up': {
        'name': 'Rapid Fire',
        'description': 'Reduce auto-fire interval by 20%',
        'type': 'stat',
        'color': (255, 50, 50),  # red
        'icon_color': (255, 100, 100),  # light red
        'effect': {'fire_rate_multiplier': 0.2}
    },
    'damage_resist': {
        'name': 'Tough Skin',
        'description': '2s invincibility after hit',
        'type': 'stat',
        'color': (150, 150, 150),  # gray
        'icon_color': (200, 200, 200),  # light gray
        'effect': {'damage_resist': 1}
    }
}

# Weapon Base Properties
BASE_TRACKING_FIREBALL_SPEED = 4
BASE_TRACKING_FIREBALL_COOLDOWN = 8000  # 8 seconds
BASE_TRACKING_FIREBALL_EXPLOSION_RADIUS = 60

BASE_PARABOLIC_PARTICLE_SPEED = 5
BASE_PARABOLIC_PARTICLE_COOLDOWN = 3000  # 3 seconds
BASE_PARABOLIC_PARTICLE_COUNT = 2
BASE_PARABOLIC_PARTICLE_SPREAD = 30  # degrees

# Mario Movement Configurations
WALK_ACCEL = .15
RUN_ACCEL = .25
SMALL_TURNAROUND = .35

GRAVITY = 1.01
JUMP_GRAVITY = .31
JUMP_VEL = -10
FAST_JUMP_VEL = -12.5
MAX_Y_VEL = 11

MAX_RUN_SPEED = 6
MAX_WALK_SPEED = 6

# Mario Experience and Leveling
BASE_EXP_TO_NEXT_LEVEL = 100
EXP_LEVEL_MULTIPLIER = 1.5

# Fireball Configurations
FIREBALL_SPEED = 8
FIREBALL_LIFETIME = 2000  # milliseconds
FIREBALL_DAMAGE = 1

# Mario Animation Configurations
ANIMATION_BASE_SPEED = 130
ANIMATION_VELOCITY_MULTIPLIER = 13

# Mario Invincibility Configurations
INVINCIBILITY_DURATION = 10000
LOSING_INVINCIBILITY_DURATION = 12000
INVINCIBLE_FRAME_SWITCH_SPEED = 30
LOSING_INVINCIBLE_FRAME_SWITCH_SPEED = 100

# Mario Hurt Configurations
HURT_INVINCIBILITY_DURATION = 2000
HURT_INVISIBLE_TIMER = 35
HURT_VISIBLE_TIMER = 70

# Mario Death Configurations
DEATH_JUMP_VEL = -11
DEATH_JUMP_GRAVITY = 0.5
DEATH_JUMP_TIMER = 500

# Mario Flying Configurations
FLYING_UP_VEL = -5
FLYING_DOWN_VEL = 5
FLYING_NO_VEL = 0

# Mario Castle Configurations
CASTLE_WALK_MAX_VEL = 5
CASTLE_WALK_TIMER = 200

# Flag Pole Configurations
FLAG_POLE_SLIDE_Y_VEL = 5
FLAG_POLE_BOTTOM_POSITION = 493
FLAG_POLE_BOTTOM_THRESHOLD = 488
FLAG_POLE_FRAME_1_TIMER = 65
FLAG_POLE_FRAME_2_TIMER = 130
FLAG_POLE_SITTING_TIMER = 210
FLAG_POLE_FALL_THRESHOLD = 485

# Mario Small to Big Transition Configurations
SMALL_TO_BIG_MIDDLE_1_START = 135
SMALL_TO_BIG_MIDDLE_1_END = 200
SMALL_TO_BIG_SMALL_1_START = 200
SMALL_TO_BIG_SMALL_1_END = 365
SMALL_TO_BIG_MIDDLE_2_START = 365
SMALL_TO_BIG_MIDDLE_2_END = 430
SMALL_TO_BIG_SMALL_2_START = 430
SMALL_TO_BIG_SMALL_2_END = 495
SMALL_TO_BIG_MIDDLE_3_START = 495
SMALL_TO_BIG_MIDDLE_3_END = 560
SMALL_TO_BIG_BIG_1_START = 560
SMALL_TO_BIG_BIG_1_END = 625
SMALL_TO_BIG_SMALL_3_START = 625
SMALL_TO_BIG_SMALL_3_END = 690
SMALL_TO_BIG_MIDDLE_4_START = 690
SMALL_TO_BIG_MIDDLE_4_END = 755
SMALL_TO_BIG_BIG_2_START = 755
SMALL_TO_BIG_BIG_2_END = 820
SMALL_TO_BIG_SMALL_4_START = 820
SMALL_TO_BIG_SMALL_4_END = 885
SMALL_TO_BIG_COMPLETE_START = 885
SMALL_TO_BIG_COMPLETE_END = 950

# Mario Big to Fire Transition Configurations
FIRE_TRANSITION_FRAME_1_START = 65
FIRE_TRANSITION_FRAME_1_END = 130

# Powerup Base Configurations
POWERUP_REVEAL_Y_VEL = -1
POWERUP_GRAVITY = 1
POWERUP_MAX_Y_VEL = 8
POWERUP_SLIDE_X_VEL = 3

# Fire Flower Configurations
FIRE_FLOWER_ANIMATION_TIMER = 30

# Star Configurations
STAR_GRAVITY = 0.4
STAR_BOUNCE_X_VEL = 5
STAR_START_BOUNCE_Y_VEL = -2
STAR_ANIMATION_TIMER = 30

# Auto Fireball Configurations
AUTO_FIREBALL_X_VEL = 5
AUTO_FIREBALL_FLYING_ANIMATION_TIMER = 80
AUTO_FIREBALL_EXPLODING_ANIMATION_TIMER = 50
AUTO_FIREBALL_OFF_SCREEN_THRESHOLD = 50

# Tracking Fireball Configurations
TRACKING_FIREBALL_SEARCH_RANGE = 600
TRACKING_FIREBALL_ANIMATION_TIMER = 60
TRACKING_FIREBALL_EXPLODING_ANIMATION_TIMER = 80
FIRE_TRANSITION_FRAME_2_START = 130
FIRE_TRANSITION_FRAME_2_END = 195
FIRE_TRANSITION_FRAME_3_START = 195
FIRE_TRANSITION_FRAME_3_END = 260
FIRE_TRANSITION_FRAME_4_START = 260
FIRE_TRANSITION_FRAME_4_END = 325
FIRE_TRANSITION_FRAME_5_START = 325
FIRE_TRANSITION_FRAME_5_END = 390
FIRE_TRANSITION_FRAME_6_START = 390
FIRE_TRANSITION_FRAME_6_END = 455
FIRE_TRANSITION_FRAME_7_START = 455
FIRE_TRANSITION_FRAME_7_END = 520
FIRE_TRANSITION_FRAME_8_START = 520
FIRE_TRANSITION_FRAME_8_END = 585
FIRE_TRANSITION_FRAME_9_START = 585
FIRE_TRANSITION_FRAME_9_END = 650
FIRE_TRANSITION_FRAME_10_START = 650
FIRE_TRANSITION_FRAME_10_END = 715
FIRE_TRANSITION_FRAME_11_START = 715
FIRE_TRANSITION_FRAME_11_END = 780
FIRE_TRANSITION_FRAME_12_START = 780
FIRE_TRANSITION_FRAME_12_END = 845
FIRE_TRANSITION_FRAME_13_START = 845
FIRE_TRANSITION_FRAME_13_END = 910
FIRE_TRANSITION_FRAME_14_START = 910
FIRE_TRANSITION_FRAME_14_END = 975
FIRE_TRANSITION_COMPLETE_START = 975
FIRE_TRANSITION_COMPLETE_END = 1040

# Mario Big to Small Transition Configurations
BIG_TO_SMALL_JUMP_START = 0
BIG_TO_SMALL_JUMP_END = 265
BIG_TO_SMALL_TRANSITION_1_START = 265
BIG_TO_SMALL_TRANSITION_1_END = 330
BIG_TO_SMALL_SMALL_1_START = 330
BIG_TO_SMALL_SMALL_1_END = 395
BIG_TO_SMALL_TRANSITION_2_START = 395
BIG_TO_SMALL_TRANSITION_2_END = 460
BIG_TO_SMALL_SMALL_2_START = 460
BIG_TO_SMALL_SMALL_2_END = 525
BIG_TO_SMALL_TRANSITION_3_START = 525
BIG_TO_SMALL_TRANSITION_3_END = 590
BIG_TO_SMALL_SMALL_3_START = 590
BIG_TO_SMALL_SMALL_3_END = 655
BIG_TO_SMALL_TRANSITION_4_START = 655
BIG_TO_SMALL_TRANSITION_4_END = 720
BIG_TO_SMALL_SMALL_4_START = 720
BIG_TO_SMALL_SMALL_4_END = 785
BIG_TO_SMALL_TRANSITION_5_START = 785
BIG_TO_SMALL_TRANSITION_5_END = 850
BIG_TO_SMALL_COMPLETE_START = 850
BIG_TO_SMALL_COMPLETE_END = 915

# Mario Movement Fine Tuning
TURNAROUND_MIN_VEL = -0.5
TURNAROUND_MAX_VEL = 0.5
WALKING_VEL_THRESHOLD = 4.5
JUMP_VEL_REDUCTION = 0.5
SUPER_JUMP_VEL_REDUCTION = 3
FLAG_POLE_X_ADJUST_BIG = 10

# Buff System UI
CARD_WIDTH = 180
CARD_HEIGHT = 200
CARD_PADDING = 20

# Buff Selection Weights
WEAPON_WEIGHT = 2.0
WEAPON_UPGRADE_WEIGHT = 1.5
STAT_BOOST_WEIGHT = 1.0

# kawaii icon design by myself QwQ
BUFF_ICONS = {
    # weapons
    'tracking_fireball': '*',
    'parabolic_particle': '^',
    # tracking fireball
    'tracking_speed_up': '>>',
    'tracking_explosion_up': '(O)',
    'tracking_cooldown_down': '<<',
    'tracking_multi': '**',
    # parabolic particle
    'parabolic_count_up': '^^^',
    'parabolic_cooldown_down': '<<',
    'parabolic_speed_up': '>>',
    'parabolic_spread': '<>',
    # Mario's buff
    'speed_up': '>',
    'extra_life': '+',
    'jump_boost': 'J',
    'exp_boost': 'E',
    'fire_rate_up': 'F',
    'damage_resist': 'D'
}

# Experience Base Values
COIN_BASE_EXP = 100
MUSHROOM_BASE_EXP = 500
ENEMY_BASE_EXP = 20

# Level1 Configurations
# Debug Settings
DEBUG_INTERVAL = 10

# UI Pause Menu
PAUSE_MENU_HEIGHT = 300
PAUSE_BUTTON_WIDTH = 170
PAUSE_BUTTON_HEIGHT = 40
PAUSE_BUTTON_POSITION_X = 40
PAUSE_BUTTON_POSITION_Y = 40

# Level Dimensions
LEVEL1_WIDTH = 9000

# Checkpoint Positions
CHECKPOINT_POSITIONS = {
    0: (0, 0),
    1: (510, 0),
    2: (1400, 0),
    3: (8550, 0)
}

# Enemy Physics
ENEMY_MOVE_SPEED = 2
SHELL_SLIDE_VEL = 5

# Flag Points
FLAG_POINT_100 = 100
FLAG_POINT_400 = 400
FLAG_POINT_800 = 800
FLAG_POINT_2000 = 2000
FLAG_POINT_5000 = 5000

# Enemy Configurations
# Base Enemy Properties
BASE_ENEMY_GRAVITY = 1.5

# Goomba Configurations
GOOMBA_MOVE_SPEED = 2

# Koopa Configurations
KOOPA_MOVE_SPEED = 2
KOOPA_SHELL_SLIDE_SPEED = 10
KOOPA_MAX_SHELL_HITS = 5  # Maximum hits before shell breaks
KOOPA_SHELL_HIT_COOLDOWN = 100  # Cooldown between shell hits (milliseconds)

# Enemy Spawner Configurations
# Spawn Distance Settings
SPAWN_DISTANCE_MIN = 400
SPAWN_DISTANCE_MAX = 800
DESPAWN_DISTANCE = 1200

# Spawn Limits and Parameters
MAX_ENEMIES = 500
SPAWN_CHANCE = 30  # percent
SPAWN_INTERVAL = 300  # milliseconds between spawn attempts
SPAWN_COUNT = 3  # Number of enemies per successful spawn

# Position Memory Settings
POSITION_MEMORY_TIME = 1500  # milliseconds to remember spawn positions
SPAWN_POSITION_THRESHOLD = 50  # minimum distance between spawns

# Despawn Settings
DESPAWN_CHECK_INTERVAL = 500  # milliseconds between despawn checks

# Enemy Spawn Weights
ENEMY_WEIGHTS = {
    'goomba': 75,
    'koopa': 25
}

# No Spawn Zones (x-coordinates)
NO_SPAWN_ZONES = [
    (0, 250),  # Starting safe zone
    (1150, 1300),  # First pipe area
    (1580, 1730),  # Second pipe area
    (1920, 2100),  # Third pipe area
    (2390, 2560),  # Fourth pipe and pit area
    (2640, 2850),  # Pit area
    (2950, 3150),  # Pit edge
    (5700, 6200),  # Staircase area 1
    (6250, 6700),  # Large pit and staircase area
    (6950, 7100),  # Pipe area
    (7620, 7780),  # Pipe area
    (7700, 8200),  # Final staircase area
    (8400, 9500),  # Flagpole and castle area
]

# Difficulty Scaler Configurations
# Enable/disable difficulty scaling
DIFFICULTY_SCALER_ENABLED = True
# Level cap for difficulty scaling
DIFFICULTY_SCALER_MAX_LEVEL = 30

# Base values (Level 1)
DIFFICULTY_BASE_CHANCE = 60
DIFFICULTY_BASE_INTERVAL = 200
DIFFICULTY_BASE_COUNT = 3
DIFFICULTY_BASE_KOOPA_WEIGHT = 25

# Maximum values (Level 30)
DIFFICULTY_MAX_CHANCE = 98
DIFFICULTY_MAX_INTERVAL = 0
DIFFICULTY_MAX_COUNT = 15
DIFFICULTY_MAX_KOOPA_WEIGHT = 60

# Reset Parameters
RESET_SPAWN_CHANCE = 60
RESET_SPAWN_INTERVAL = 200
RESET_SPAWN_COUNT = 3

# Main Menu Configurations
# Initial Game Info
MAIN_MENU_INITIAL_LIVES = 5
MAIN_MENU_SAVE_SLOT_COUNT = 3  # Number of available save slots

# Mario Positioning
MAIN_MENU_MARIO_X_POS = 110

# Cursor Positioning
MAIN_MENU_CURSOR_X_POS = 220
MAIN_MENU_CURSOR_PLAYER1_Y = 358
MAIN_MENU_CURSOR_PLAYER2_Y = 403
MAIN_MENU_CURSOR_LOAD_GAME_Y = 445

# Game Name Box Positioning
MAIN_MENU_GAME_NAME_BOX_X = 170
MAIN_MENU_GAME_NAME_BOX_Y = 100
MAIN_MENU_GAME_NAME_BOX_WIDTH = 176
MAIN_MENU_GAME_NAME_BOX_HEIGHT = 88
MAIN_MENU_GAME_NAME_BOX_SHEET_X = 1
MAIN_MENU_GAME_NAME_BOX_SHEET_Y = 60

# Mouse Click Areas
MAIN_MENU_PLAYER1_CLICK_AREA = (272, 360, 256, 20)
MAIN_MENU_PLAYER2_CLICK_AREA = (272, 405, 256, 20)
MAIN_MENU_LOAD_GAME_CLICK_AREA = (330, 445, 140, 20)

# Save Slot Menu
MAIN_MENU_SAVE_SLOT_MENU_X = 150
MAIN_MENU_SAVE_SLOT_MENU_Y = 150
MAIN_MENU_SAVE_SLOT_MENU_WIDTH = 500
MAIN_MENU_SAVE_SLOT_MENU_HEIGHT = 300
MAIN_MENU_SAVE_SLOT_TITLE_FONT_SIZE = 24
MAIN_MENU_SAVE_SLOT_TITLE_OFFSET = 30
MAIN_MENU_SAVE_SLOT_X = 50
MAIN_MENU_SAVE_SLOT_Y = 80
MAIN_MENU_SAVE_SLOT_VERTICAL_SPACING = 70
MAIN_MENU_SAVE_SLOT_WIDTH = 400
MAIN_MENU_SAVE_SLOT_HEIGHT = 50
MAIN_MENU_SAVE_SLOT_BACK_BUTTON_X = 150
MAIN_MENU_SAVE_SLOT_BACK_BUTTON_Y = 260
MAIN_MENU_SAVE_SLOT_BACK_BUTTON_WIDTH = 200
MAIN_MENU_SAVE_SLOT_BACK_BUTTON_HEIGHT = 40

# New Game Save Data
MAIN_MENU_NEW_GAME_MARIO_POS = (0, 0)

# Game Engine Configurations
GAME_FPS = 60
GAME_SCREENSHOT_KEY = 122  # F12
GAME_TOGGLE_FPS_KEY = 116   # F5

# Input/Keybindings Configurations
KEYBIND_ACTION = 115  # s
KEYBIND_JUMP = 119    # w
KEYBIND_LEFT = 97     # a
KEYBIND_RIGHT = 100   # d
KEYBIND_DOWN = 115    # s

# File Loading Configurations
LOAD_GRAPHICS_EXTENSIONS = ('.png', 'jpg', 'bmp')
LOAD_MUSIC_EXTENSIONS = ('.wav', '.mp3', '.ogg', '.mdi')
LOAD_FONTS_EXTENSIONS = ('.ttf',)
LOAD_SFX_EXTENSIONS = ('.wav','.mpe','.ogg','.mdi')

# Graphics Configurations
GFX_COLOR_KEY = (255, 0, 255)  # Default color key for graphics
GFX_TITLE_SCREEN_COLOR_KEY = (255, 0, 220)  # Color key for title screen graphics
GFX_ITEM_OBJECTS_SCALE = 3  # Scaling for item objects

# UI Configurations
UI_OVERLAY_ALPHA = 128  # Semi-transparent overlay alpha
UI_MENU_BOX_COLOR = (255, 255, 255)  # Main menu box color
UI_MENU_BOX_BORDER_COLOR = (0, 0, 0)  # Menu box border color
UI_MENU_BORDER_WIDTH = 2  # Menu box border width
UI_SAVE_SLOT_COLOR = (0, 200, 0)  # Save slot background color
UI_BACK_BUTTON_COLOR = (255, 0, 0)  # Back button background color
UI_BUTTON_TEXT_COLOR = (0, 0, 0)  # Default button text color
UI_BACK_BUTTON_TEXT_COLOR = (255, 255, 255)  # Back button text color
