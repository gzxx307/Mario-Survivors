# "Mario" Survivors

![SuperMarioSurvivor.png](SuperMarioSurvivor.png)

中文版本 : [README(简体中文)](README.zh-CN.md)

This is a fan adaptation that deeply fuses the first level of Super Mario with the roguelike survival gameplay of Vampire Survivors. Forget linear platforming — you must survive waves of relentless enemies, level up to unlock powerful weapons and buffs, and hold out until the timer runs out!

The project is based on the original Super Mario Level 1 and is inspired by Vampire Survivors. The core gameplay is changed from linear level progression to a roguelike survival mode: like Vampire Survivors, players face huge numbers of enemies, kill to gain experience, unlock or improve weapons, and try to survive until the countdown ends.

## Changes from the original game

In the original Super Mario, players mainly defeat enemies by stomping them or by kicking turtle shells. To achieve the satisfying large-area "clear" feeling from Vampire Survivors and to better control difficulty, we made extensive changes:

### New weapons

A new weapon system was added. Three weapons are implemented so far, and every weapon has adjustable parameters — you can change them in the source code or modify them at runtime via buffs.

1. Auto Fireball: Periodically fires one fireball to the left and one to the right. The fireball destroys the first enemy it hits and then disappears.

2. Homing Fireball: Periodically spawns a fireball that tracks the nearest enemy (uses the star-frame sprite). On contact it triggers an area explosion.

3. Parabolic Particles (Holy Water / Fountain): Periodically launches two particles diagonally upward. These particles are affected by gravity and fall in a parabolic arc, so they can hit enemies at different Y positions.

### New buff system

We added a buff system to enhance the new weapons. Each time the player levels up they are presented with three random buffs to choose from. Buffs can strengthen the player character or the weapons.

1. Weapon-related: Increase projectile count, shorten cooldown, increase range, etc.
2. Character-related: Increase number of revives (tolerance), improve jump height and movement speed for more mobility, or increase XP gain rate to level up faster.

### Changes to game content

To make the original Mario content fit the Vampire Survivors-style gameplay, we modified several things:

1. Mushrooms no longer make Mario grow. Instead, mushrooms give experience points. Players can use mushrooms to level up quickly.
2. The level timer was greatly increased. The original timer was meant to push players to finish levels quickly, but a Vampire Survivors–style game values survival time. Players may also end the run early by going to the castle.

### Mechanic refactor

Converting the linear Mario platformer into a Vampire Survivors–style game means the game is no longer strictly linear and many original constraints no longer apply. We added some modern features to make the game fit roguelike survival design:

1. Double jump: With many more enemies, relying on a single jump can produce dangerous empty space beneath Mario. Double jump prevents soft-locks and reduces frustration.
2. Camera freedom: The original Mario camera only scrolled to the right, preventing backtracking. I modified the camera so it can move left and right and added a deadzone: the camera stays still while Mario is near screen center and follows when Mario approaches the edge. This improves player experience.
3. Enemy spawning waves: The original linear spawning depended on Mario’s X position, which reduces active enemies as Mario moves. I redesigned enemy spawning into waves. Every certain number of frames, the game selects enemy types and attempts to spawn them; if spawn succeeds, it spawns a randomized count and position. Spawn positions are validated and canceled if they are too close to Mario or in forbidden areas.

### Simple cheat panel

For development convenience and to provide some options for players, there is a simple cheat system. Through the cheat panel you can enable invincibility, increase jump height, enable flight, level up immediately, etc. Whether the cheat features are available at runtime is configurable in source.

## How to use

### Preparation

You may clone this repository, download a ZIP, or fork it.

Clone the repository:
```bash
git clone https://github.com/gzxx307/Mario-Survivors.git
```

Recommended Python: 3.8 or higher. Make sure pygame is installed in your Python environment.

Install pygame:
```bash
pip install pygame
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

### Run the project

Run the main script:
```bash
python mario_level_1.py
```

You can easily tweak many values and parameters: most parameters are defined in config.py (Mario's initial lives, speed, enemy spawn settings, weapon system parameters, etc.). If you find enemies too numerous, modify the enemy spawner settings to reduce spawn probability, reduce spawn amounts, or increase spawn interval. constants.py also contains many project settings — changing it carelessly may cause unexpected behavior.

### Controls

| Action         | Key   | Description                 |
|----------------|-------|-----------------------------|
| Movement       | A / D | Move left / Move right      |
|                | W     | Jump (supports double jump) |
| Game control   | ESC   | Pause                       |
|                | F12   | Screenshot                  |
| Buff selection | A / D | Cycle options               |
|                | S     | Confirm selection           |
| Cheats         | P     | Toggle cheat panel (GUI)    |
|                | I     | Toggle invincibility        |
|                | J     | Toggle super jump           |
|                | F     | Toggle flight               |
|                | L     | Instantly gain one level    |

All non-movement actions can also be performed by mouse click where applicable. The cheat panel is only accessible through a GUI — even if cheats are enabled, you can still use the keyboard shortcuts, but press P to open the GUI cheat panel. Before playing, ensure your keyboard/input method is set to English to avoid key detection issues.

## Acknowledgements

Original project author: justinarmstrong

Original project repository: https://github.com/justinmeister/Mario-Level-1

This project still has many shortcomings, and many features are not fully implemented or polished. There may be bugs. If I have time in the future I may continue to develop this project — contributions, feedback, and improvements are welcome.

If you enjoyed this project or found it useful, please consider leaving a ⭐ star — it means a lot to a student-developer.
