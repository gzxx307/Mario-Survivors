import pygame as pg
import random
from .. import constants as c
from .. import config
from . import enemies

class EnemySpawner:
    def __init__(self, level_width=9000):
        self.level_width = level_width
        self.spawn_distance_min = config.SPAWN_DISTANCE_MIN
        self.spawn_distance_max = config.SPAWN_DISTANCE_MAX
        self.despawn_distance = config.DESPAWN_DISTANCE
        self.max_enemies = config.MAX_ENEMIES

        self.enemy_weights = config.ENEMY_WEIGHTS.copy()

        self.ground_y = c.GROUND_HEIGHT

        self.no_spawn_zones = config.NO_SPAWN_ZONES

        self.last_spawn_time = 0
        self.spawn_enabled = True

        self.spawn_chance = config.SPAWN_CHANCE  # percent
        self.spawn_interval = config.SPAWN_INTERVAL
        self.spawn_count = config.SPAWN_COUNT  # Spawn count per spawn time

        # Prevent overlap
        self.recent_spawn_positions = []
        self.position_memory_time = config.POSITION_MEMORY_TIME  # clear self.recent_spawn_positions if greater than this

        # statistic
        self.total_spawned = 0
        self.debug_mode = False

        self.despawn_check_interval = config.DESPAWN_CHECK_INTERVAL  # check enemy far away from Mario
        self.last_despawn_check = 0

    def update(self, current_time, mario, enemy_group, viewport):
        if not self.spawn_enabled:
            return

        if mario.dead:
            return

        if hasattr(mario, 'state'):
            non_spawn_states = [c.FLAGPOLE, c.WALKING_TO_CASTLE,
                                c.END_OF_LEVEL_FALL, c.DEATH_JUMP,
                                c.SMALL_TO_BIG, c.BIG_TO_SMALL, c.BIG_TO_FIRE]
            if mario.state in non_spawn_states:
                return

        # Clean up old spawn positions to prevent lagging
        self._clean_position_memory(current_time)

        if current_time - self.last_despawn_check >= self.despawn_check_interval:
            self._despawn_distant_enemies(mario, enemy_group)
            self.last_despawn_check = current_time

        if self._should_attempt_spawn(current_time, enemy_group):
            self._try_spawn_enemies(current_time, mario, enemy_group, viewport)

    def _should_attempt_spawn(self, current_time, enemy_group):
        if len(enemy_group) >= self.max_enemies:
            return False
        if self.spawn_interval <= 0:
            return True
        if current_time - self.last_spawn_time < self.spawn_interval:
            return False
        return True
    def _try_spawn_enemies(self, current_time, mario, enemy_group, viewport):
        self.last_spawn_time = current_time
        if random.randint(1, 100) > self.spawn_chance:
            return
        spawned = 0
        for _ in range(self.spawn_count):
            if len(enemy_group) >= self.max_enemies:
                break
            if self._spawn_single_enemy(current_time, mario, enemy_group):
                spawned += 1

        if self.debug_mode and spawned > 0:
            print(f"[Spawner] Spawned {spawned} enemies, total: {len(enemy_group)}")

    def _spawn_single_enemy(self, current_time, mario, enemy_group):
        spawn_right_chance = 0.75 if mario.facing_right else 0.25
        spawn_on_right = random.random() < spawn_right_chance

        spawn_x = self._calculate_spawn_x(mario, spawn_on_right)

        if spawn_x is None:
            spawn_x = self._calculate_spawn_x(mario, not spawn_on_right)
            if spawn_x is None:
                return False

        # Check no spawn zones
        attempts = 0
        while self._is_in_no_spawn_zone(spawn_x) and attempts < 5:
            spawn_x += random.choice([-50, 50, -100, 100, -150, 150])
            attempts += 1

        if self._is_in_no_spawn_zone(spawn_x):
            return False

        if self._is_position_occupied(spawn_x, current_time):
            # Try offsetting position
            spawn_x += random.choice([-80, 80, -120, 120])
            if self._is_position_occupied(spawn_x, current_time):
                return False

        enemy_type = self._choose_enemy_type()
        direction = c.LEFT if spawn_x > mario.rect.centerx else c.RIGHT
        enemy = self._create_enemy(enemy_type, spawn_x, direction)

        if enemy:
            enemy_group.add(enemy)
            self.total_spawned += 1
            self.recent_spawn_positions.append({'x': spawn_x, 'time': current_time})
            return True
        return False

    def _calculate_spawn_x(self, mario, spawn_on_right):
        spawn_distance = random.randint(self.spawn_distance_min, self.spawn_distance_max)

        if spawn_on_right:
            spawn_x = mario.rect.centerx + spawn_distance
        else:
            spawn_x = mario.rect.centerx - spawn_distance

        if spawn_x < 100 or spawn_x > self.level_width - 200:
            return None

        spawn_x += random.randint(-50, 50)
        return int(spawn_x)

    def _is_in_no_spawn_zone(self, x):
        for zone_start, zone_end in self.no_spawn_zones:
            if x < zone_start:
                return False
            if zone_start <= x <= zone_end:
                return True
        return False

    def _is_position_occupied(self, x, current_time):
        for pos_data in self.recent_spawn_positions:
            if abs(pos_data['x'] - x) < config.SPAWN_POSITION_THRESHOLD:
                return True
        return False

    def _clean_position_memory(self, current_time):
        self.recent_spawn_positions = [
            pos for pos in self.recent_spawn_positions
            if current_time - pos['time'] < self.position_memory_time
        ]

    def _choose_enemy_type(self):
        """Choose enemy type based on weights"""
        total = sum(self.enemy_weights.values())
        if total == 0:
            return 'goomba'
        rand_val = random.randint(1, total)
        cumulative = 0
        for enemy_type, weight in self.enemy_weights.items():
            cumulative += weight
            if rand_val <= cumulative:
                return enemy_type
        return 'goomba'

    def _create_enemy(self, enemy_type, x, direction):
        """Create enemy"""
        try:
            if enemy_type == 'goomba':
                return enemies.Goomba(y=self.ground_y, x=x, direction=direction)
            elif enemy_type == 'koopa':
                return enemies.Koopa(y=self.ground_y, x=x, direction=direction)
            return enemies.Goomba(y=self.ground_y, x=x, direction=direction)
        except Exception as e:
            if self.debug_mode:
                print(f"[Spawner] Error: {e}")
            return None

    def _despawn_distant_enemies(self, mario, enemy_group):
        mario_x = mario.rect.centerx
        despawn_left = mario_x - self.despawn_distance
        despawn_right = mario_x + self.despawn_distance
        screen_bottom = c.SCREEN_HEIGHT + 100

        # Use list comprehension to collect enemies to remove, avoid modifying during iteration
        enemies_to_remove = [
            enemy for enemy in enemy_group
            if enemy.rect.centerx < despawn_left or
               enemy.rect.centerx > despawn_right or
               enemy.rect.top > screen_bottom
        ]

        for enemy in enemies_to_remove:
            enemy.kill()

    # Configuration methods
    def set_spawn_enabled(self, enabled):
        self.spawn_enabled = enabled

    def set_max_enemies(self, max_count):
        self.max_enemies = max(1, max_count)

    def set_spawn_params(self, chance, interval, count):
        """Set spawn parameters
        chance: Spawn success probability (0-100)
        interval: Attempt interval (milliseconds), 0 means try every frame
        count: Number of enemies per successful spawn
        """
        self.spawn_chance = max(0, min(100, chance))
        self.spawn_interval = max(0, interval)
        self.spawn_count = max(1, count)

    def set_enemy_weights(self, goomba_weight, koopa_weight):
        self.enemy_weights['goomba'] = max(0, goomba_weight)
        self.enemy_weights['koopa'] = max(0, koopa_weight)

    def reset(self):
        self.last_spawn_time = 0
        self.last_despawn_check = 0
        self.recent_spawn_positions = []
        self.total_spawned = 0
        self.spawn_enabled = True
        # Reset spawn parameters to base values - Vampire Survivors style
        self.spawn_chance = config.RESET_SPAWN_CHANCE
        self.spawn_interval = config.RESET_SPAWN_INTERVAL
        self.spawn_count = config.RESET_SPAWN_COUNT

    def set_debug_mode(self, enabled):
        self.debug_mode = enabled


class DifficultyScaler:
    def __init__(self, spawner):
        self.spawner = spawner
        self.enabled = config.DIFFICULTY_SCALER_ENABLED

        # Base values (Level 1)
        self.base_chance = config.DIFFICULTY_BASE_CHANCE
        self.base_interval = config.DIFFICULTY_BASE_INTERVAL
        self.base_count = config.DIFFICULTY_BASE_COUNT
        self.base_koopa_weight = config.DIFFICULTY_BASE_KOOPA_WEIGHT

        # Maximum values (Level 30)
        self.max_chance = config.DIFFICULTY_MAX_CHANCE
        self.max_interval = config.DIFFICULTY_MAX_INTERVAL
        self.max_count = config.DIFFICULTY_MAX_COUNT
        self.max_koopa_weight = config.DIFFICULTY_MAX_KOOPA_WEIGHT

        # Level cap
        self.max_level = config.DIFFICULTY_SCALER_MAX_LEVEL

        # Cache the last level to avoid redundant calculations
        self._last_level = -1

    def update_difficulty(self, mario):
        if not self.enabled:
            return

        # Get Mario's level
        level = getattr(mario, 'level', 1)
        level = max(1, min(level, self.max_level))  # Restrict to 1-30 range

        # If level hasn't changed, no need to recalculate
        if level == self._last_level:
            return
        self._last_level = level

        # Calculate difficulty factor (0.0 to 1.0)
        # Level 1 -> 0.0, Level 30 -> 1.0
        difficulty_factor = (level - 1) / (self.max_level - 1) if self.max_level > 1 else 0

        # Calculate spawn probability (linear interpolation)
        spawn_chance = int(self.base_chance + (self.max_chance - self.base_chance) * difficulty_factor)

        # Calculate spawn interval (linear interpolation, high to low)
        spawn_interval = int(self.base_interval * (1 - difficulty_factor))

        # Calculate spawn count (linear interpolation)
        spawn_count = int(self.base_count + (self.max_count - self.base_count) * difficulty_factor)
        spawn_count = max(1, spawn_count)  # Ensure at least 1 spawn

        # Apply spawn parameters
        self.spawner.set_spawn_params(spawn_chance, spawn_interval, spawn_count)

        # Adjust Koopa ratio
        koopa_weight = int(
            self.base_koopa_weight + (self.max_koopa_weight - self.base_koopa_weight) * difficulty_factor)
        self.spawner.set_enemy_weights(100 - koopa_weight, koopa_weight)

    def set_enabled(self, enabled):
        self.enabled = enabled

    def reset_to_base(self):
        """Reset to base difficulty"""
        self._last_level = -1
        self.spawner.set_spawn_params(self.base_chance, self.base_interval, self.base_count)
        self.spawner.set_enemy_weights(100 - self.base_koopa_weight, self.base_koopa_weight)
