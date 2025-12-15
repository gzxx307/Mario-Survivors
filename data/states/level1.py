from __future__ import division

import pygame as pg
import pickle
import os
from .. import setup, tools
from .. import constants as c
from .. import config
from .. import game_sound
from ..components import mario
from ..components import collider
from ..components import bricks
from ..components import coin_box
from ..components import enemies
from ..components import checkpoint
from ..components import flagpole
from ..components import info
from ..components import score
from ..components import castle_flag
from ..components import cheat_panel
from ..components import powerups
from ..components import buff_system
from ..components.enemy_spawner import EnemySpawner, DifficultyScaler


class Level1(tools._State):
    def __init__(self):
        tools._State.__init__(self)
        self.debug = True
        self.debug_counter = 0
        self.debug_interval = config.DEBUG_INTERVAL

        self.paused = False
        self.pause_menu_active = False
        self.pause_button_rect = pg.Rect(10, 10, c.PAUSE_BUTTON_WIDTH, c.PAUSE_BUTTON_HEIGHT)
        pause_menu_height = config.PAUSE_MENU_HEIGHT
        self.pause_menu_rect = pg.Rect((c.SCREEN_WIDTH - c.PAUSE_MENU_WIDTH) // 2,
                                       (c.SCREEN_HEIGHT - pause_menu_height) // 2,
                                       c.PAUSE_MENU_WIDTH, pause_menu_height)
        self.continue_button_rect = pg.Rect(self.pause_menu_rect.x + config.PAUSE_BUTTON_POSITION_X, self.pause_menu_rect.y + config.PAUSE_BUTTON_POSITION_Y, config.PAUSE_BUTTON_WIDTH, config.PAUSE_BUTTON_HEIGHT)
        self.save_game_button_rect = pg.Rect(self.pause_menu_rect.x + config.PAUSE_BUTTON_POSITION_X, self.pause_menu_rect.y + 90, config.PAUSE_BUTTON_WIDTH, config.PAUSE_BUTTON_HEIGHT)
        self.main_menu_button_rect = pg.Rect(self.pause_menu_rect.x + config.PAUSE_BUTTON_POSITION_X, self.pause_menu_rect.y + 140, config.PAUSE_BUTTON_WIDTH, config.PAUSE_BUTTON_HEIGHT)
        self.restart_button_rect = pg.Rect(self.pause_menu_rect.x + config.PAUSE_BUTTON_POSITION_X, self.pause_menu_rect.y + 190, config.PAUSE_BUTTON_WIDTH, config.PAUSE_BUTTON_HEIGHT)
        self.suicide_button_rect = pg.Rect(self.pause_menu_rect.x + config.PAUSE_BUTTON_POSITION_X, self.pause_menu_rect.y + 240, config.PAUSE_BUTTON_WIDTH, config.PAUSE_BUTTON_HEIGHT)
        self.show_save_slots = False
        self.font = pg.font.Font(setup.FONTS['Fixedsys500c'], 24)

        self.last_checkpoint = 0
        self.checkpoint_positions = config.CHECKPOINT_POSITIONS

        self.cheat_panel = cheat_panel.CheatPanel()

        self.enemy_spawner = EnemySpawner(level_width=config.LEVEL1_WIDTH)
        self.difficulty_scaler = DifficultyScaler(self.enemy_spawner)

        # buff stuff
        self.buff_system = buff_system.BuffSystem()
        self.previous_level = 1

        # keep exp when mario dies
        self.saved_experience = 0
        self.saved_level = 1
        self.saved_exp_to_next = 100

    def debug_print(self, message, level="info"):
        if self.debug and self.debug_counter % self.debug_interval == 0:
            print(f"[DEBUG {level}] {message}")

    def increment_debug_counter(self):
        self.debug_counter += 1

    def get_event(self, event):
        # buff selection takes priority over everything else
        if self.buff_system.selection_active:
            result = self.buff_system.handle_input(None, event)
            if result:
                self.handle_buff_selection(result)
            return

        self.cheat_panel.handle_event(event)

        if self.show_save_slots:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.show_save_slots = False
            elif event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_save_slot_click(event.pos)
        else:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.toggle_pause()
            elif event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if not self.paused:
                        if self.pause_button_rect.collidepoint(event.pos):
                            self.toggle_pause()
                    else:
                        if self.continue_button_rect.collidepoint(event.pos):
                            self.toggle_pause()
                        elif self.save_game_button_rect.collidepoint(event.pos):
                            self.show_save_slots = True
                        elif self.main_menu_button_rect.collidepoint(event.pos):
                            self.next = c.MAIN_MENU
                            self.done = True
                        elif self.restart_button_rect.collidepoint(event.pos):
                            self.restart_game()
                        elif self.suicide_button_rect.collidepoint(event.pos):
                            self.perform_suicide()

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.sound_manager.pause_music()
        else:
            self.sound_manager.unpause_music()

    def handle_buff_selection(self, buff_id):
        """player picked a buff, apply it"""
        buff = self.buff_system.BUFF_TYPES[buff_id]

        # extra life is special case
        if 'effect' in buff and 'lives' in buff['effect']:
            self.game_info[c.LIVES] += buff['effect']['lives']

        self.apply_buffs_to_mario()

    def apply_buffs_to_mario(self):
        """sync mario stats with current buffs"""
        base_walk_speed = config.MAX_WALK_SPEED
        self.mario.max_x_vel = self.buff_system.get_correct_speed(base_walk_speed)

        base_jump = config.JUMP_VEL
        self.mario.jump_vel = self.buff_system.get_correct_jump(base_jump)

    def startup(self, current_time, persist):
        self.game_info = persist
        self.persist = self.game_info

        load_saved_game = False
        save_data = None

        # full reset = new game or game over, wipe everything
        is_full_reset = persist.get('full_reset_buff_system', False)
        if is_full_reset:
            self.buff_system.full_reset()
            self.saved_experience = 0
            self.saved_level = 1
            self.saved_exp_to_next = 100
            self.previous_level = 1
            self.last_checkpoint = 0
            self.enemy_spawner.reset()
            if 'full_reset_buff_system' in persist:
                del persist['full_reset_buff_system']
            if 'save_data' in persist:
                del persist['save_data']
            if c.EXPERIENCE in persist:
                del persist[c.EXPERIENCE]
            if 'mario_level' in persist:
                del persist['mario_level']
            if 'mario_exp_to_next' in persist:
                del persist['mario_exp_to_next']
            # nuke the autosave
            if os.path.exists('save_slot/save_game.dat'):
                os.remove('save_slot/save_game.dat')

        # try loading save if not fresh start
        if not is_full_reset:
            if 'save_data' in persist:
                save_data = persist['save_data']
                load_saved_game = True
            else:
                if os.path.exists('save_slot/save_game.dat'):
                    try:
                        with open('save_slot/save_game.dat', 'rb') as f:
                            save_data = pickle.load(f)
                        load_saved_game = True
                    except:
                        load_saved_game = False

            # restore exp from last death
            if c.EXPERIENCE in persist:
                self.saved_experience = persist[c.EXPERIENCE]
                self.saved_level = persist.get('mario_level', 1)
                self.saved_exp_to_next = persist.get('mario_exp_to_next', 100)

        if load_saved_game and save_data:
            self.load_game(save_data)

            self.current_time = save_data['current_time']
            self.game_info[c.CURRENT_TIME] = self.current_time

            self.death_timer = 0
            self.flag_timer = 0
            self.flag_score = None
            self.flag_score_total = 0

            self.moving_score_list = []
            self.overhead_info_display = info.OverheadInfo(self.game_info, c.LEVEL)
            self.sound_manager = game_sound.Sound(self.overhead_info_display)

            self.setup_background()
            self.setup_ground()
            self.setup_pipes()
            self.setup_steps()
            self.setup_bricks()
            self.setup_coin_boxes()
            self.setup_flag_pole()
            self.setup_enemies()
            self.setup_checkpoints()

            self.mario = mario.Mario()

            reset_from_flagpole = save_data.get('reset_from_flagpole', False)

            if reset_from_flagpole:
                # saved during flagpole sequence, need clean state
                self.mario.rect.x, self.mario.rect.y = save_data['mario_pos']
                self.mario.state = c.STAND
                self.mario.dead = False
                self.mario.in_transition_state = False
                self.mario.in_castle = False
                self.mario.invincible = False
                self.mario.hurt_invincible = False
                self.mario.facing_right = True
                self.mario.allow_jump = True
                self.mario.x_vel = 0
                self.mario.y_vel = 0
                self.mario.flag_pole_timer = 0
                self.mario.flag_pole_right = 0
                self.mario.walking_timer = 0
                self.mario.invincible_start_timer = 0
                self.mario.invincible_animation_timer = 0
                self.mario.hurt_invisible_timer = 0
                self.mario.hurt_invisible_timer2 = 0
                self.mario.transition_timer = 0
                self.mario.death_timer = 0
                self.mario.big = save_data['mario_big']
                self.mario.fire = save_data.get('mario_fire', False)
                self.mario.frame_index = 0
                self.state = c.NOT_FROZEN
                self.game_info[c.LEVEL_STATE] = c.NOT_FROZEN
                self.overhead_info_display.state = c.LEVEL
                self.mario.level = save_data.get('mario_level', 1)
                self.mario.experience = save_data.get('mario_experience', 0)
                self.mario.exp_to_next_level = save_data.get('mario_exp_to_next_level', 100)
                self.previous_level = self.mario.level
            else:
                # normal save load
                self.mario.rect.x, self.mario.rect.y = save_data['mario_pos']
                self.mario.state = save_data['mario_state']
                self.mario.big = save_data['mario_big']
                self.mario.dead = save_data.get('mario_dead', False)
                self.mario.facing_right = save_data.get('mario_facing_right', True)
                self.mario.x_vel = save_data.get('mario_x_vel', 0)
                self.mario.y_vel = save_data.get('mario_y_vel', 0)
                self.mario.frame_index = save_data.get('mario_frame_index', 0)
                self.mario.invincible = save_data.get('mario_invincible', False)
                self.mario.fire = save_data.get('mario_fire', False)
                self.mario.walking_timer = save_data.get('mario_walking_timer', 0)
                self.mario.invincible_start_timer = save_data.get('mario_invincible_start_timer', 0)
                self.mario.fire_transition_timer = save_data.get('mario_fire_transition_timer', 0)
                self.mario.transition_timer = save_data.get('mario_transition_timer', 0)
                self.mario.hurt_invisible_timer = save_data.get('mario_hurt_invisible_timer', 0)
                self.mario.hurt_invisible_timer2 = save_data.get('mario_hurt_invisible_timer2', 0)
                self.mario.flag_pole_timer = save_data.get('mario_flag_pole_timer', 0)
                self.mario.invincible_animation_timer = save_data.get('mario_invincible_animation_timer', 0)
                self.mario.in_castle = save_data.get('mario_in_castle', False)
                self.mario.in_transition_state = save_data.get('mario_in_transition_state', False)
                self.mario.flag_pole_right = save_data.get('mario_flag_pole_right', 0)
                self.mario.level = save_data.get('mario_level', 1)
                self.mario.experience = save_data.get('mario_experience', 0)
                self.mario.exp_to_next_level = save_data.get('mario_exp_to_next_level', 100)
                self.previous_level = self.mario.level
                if 'overhead_state' in save_data:
                    self.overhead_info_display.state = save_data['overhead_state']

            # restore buffs
            buff_state = save_data.get('buff_system_state', None)
            if buff_state:
                self.buff_system.set_state(buff_state)

            self.apply_buffs_to_mario()

            self.mario.current_time = self.current_time
            self.last_checkpoint = save_data.get('last_checkpoint', 0)

            if self.mario.big:
                self.mario.right_frames = self.mario.right_big_normal_frames
                self.mario.left_frames = self.mario.left_big_normal_frames
                if self.mario.facing_right:
                    self.mario.image = self.mario.right_frames[self.mario.frame_index]
                else:
                    self.mario.image = self.mario.left_frames[self.mario.frame_index]
                old_bottom = self.mario.rect.bottom
                old_x = self.mario.rect.x
                self.mario.rect = self.mario.image.get_rect()
                self.mario.rect.bottom = old_bottom
                self.mario.rect.x = old_x

            self.mario.check_for_special_state()
            self.mario.animation()
            self.mario.mask = pg.mask.from_surface(self.mario.image)

            self.setup_spritegroups()

            self.viewport.x = self.game_info[c.CAMERA_START_X]

            if os.path.exists('save_slot/save_game.dat'):
                os.remove('save_slot/save_game.dat')
        else:
            # fresh start, no save
            self.game_info[c.CURRENT_TIME] = current_time
            self.game_info[c.LEVEL_STATE] = c.NOT_FROZEN
            self.game_info[c.MARIO_DEAD] = False

            self.state = c.NOT_FROZEN
            self.death_timer = 0
            self.flag_timer = 0
            self.flag_score = None
            self.flag_score_total = 0

            self.moving_score_list = []
            self.overhead_info_display = info.OverheadInfo(self.game_info, c.LEVEL)
            self.sound_manager = game_sound.Sound(self.overhead_info_display)

            self.setup_background()
            self.setup_ground()
            self.setup_pipes()
            self.setup_steps()
            self.setup_bricks()
            self.setup_coin_boxes()
            self.setup_flag_pole()
            self.setup_enemies()
            self.setup_mario()
            self.setup_checkpoints()
            self.setup_spritegroups()

            # carry over exp from previous life
            if self.saved_experience > 0 or self.saved_level > 1:
                self.mario.experience = self.saved_experience
                self.mario.level = self.saved_level
                self.mario.exp_to_next_level = self.saved_exp_to_next
                self.previous_level = self.mario.level

    def setup_background(self):
        self.background = setup.GFX['level_1']
        self.back_rect = self.background.get_rect()
        self.background = pg.transform.scale(self.background,
                                             (int(self.back_rect.width * c.BACKGROUND_MULTIPLER),
                                              int(self.back_rect.height * c.BACKGROUND_MULTIPLER)))
        self.back_rect = self.background.get_rect()
        width = self.back_rect.width
        height = self.back_rect.height

        self.level = pg.Surface((width, height)).convert()
        self.level_rect = self.level.get_rect()
        self.viewport = setup.SCREEN.get_rect(bottom=self.level_rect.bottom)
        self.viewport.x = self.game_info[c.CAMERA_START_X]

    def setup_ground(self):
        # four ground segments with gaps for pits
        ground_rect1 = collider.Collider(0, c.GROUND_HEIGHT, 2953, 60)
        ground_rect2 = collider.Collider(3048, c.GROUND_HEIGHT, 635, 60)
        ground_rect3 = collider.Collider(3819, c.GROUND_HEIGHT, 2735, 60)
        ground_rect4 = collider.Collider(6647, c.GROUND_HEIGHT, 2300, 60)

        self.ground_group = pg.sprite.Group(ground_rect1, ground_rect2, ground_rect3, ground_rect4)

    def setup_pipes(self):
        # green pipes, classic mario style
        pipe1 = collider.Collider(1202, 452, 83, 82)
        pipe2 = collider.Collider(1631, 409, 83, 140)
        pipe3 = collider.Collider(1973, 366, 83, 170)
        pipe4 = collider.Collider(2445, 366, 83, 170)
        pipe5 = collider.Collider(6989, 452, 83, 82)
        pipe6 = collider.Collider(7675, 452, 83, 82)

        self.pipe_group = pg.sprite.Group(pipe1, pipe2, pipe3, pipe4, pipe5, pipe6)

    def setup_steps(self):
        # staircase blocks near end of level
        step1 = collider.Collider(5745, 495, 40, 44)
        step2 = collider.Collider(5788, 452, 40, 44)
        step3 = collider.Collider(5831, 409, 40, 44)
        step4 = collider.Collider(5874, 366, 40, 176)
        step5 = collider.Collider(6001, 366, 40, 176)
        step6 = collider.Collider(6044, 408, 40, 40)
        step7 = collider.Collider(6087, 452, 40, 40)
        step8 = collider.Collider(6130, 495, 40, 40)
        step9 = collider.Collider(6345, 495, 40, 40)
        step10 = collider.Collider(6388, 452, 40, 40)
        step11 = collider.Collider(6431, 409, 40, 40)
        step12 = collider.Collider(6474, 366, 40, 40)
        step13 = collider.Collider(6517, 366, 40, 176)
        step14 = collider.Collider(6644, 366, 40, 176)
        step15 = collider.Collider(6687, 408, 40, 40)
        step16 = collider.Collider(6728, 452, 40, 40)
        step17 = collider.Collider(6771, 495, 40, 40)
        step18 = collider.Collider(7760, 495, 40, 40)
        step19 = collider.Collider(7803, 452, 40, 40)
        step20 = collider.Collider(7845, 409, 40, 40)
        step21 = collider.Collider(7888, 366, 40, 40)
        step22 = collider.Collider(7931, 323, 40, 40)
        step23 = collider.Collider(7974, 280, 40, 40)
        step24 = collider.Collider(8017, 237, 40, 40)
        step25 = collider.Collider(8060, 194, 40, 40)
        step26 = collider.Collider(8103, 194, 40, 360)
        step27 = collider.Collider(8488, 495, 40, 40)

        self.step_group = pg.sprite.Group(step1, step2, step3, step4, step5, step6,
                                          step7, step8, step9, step10, step11, step12,
                                          step13, step14, step15, step16, step17, step18,
                                          step19, step20, step21, step22, step23, step24,
                                          step25, step26, step27)

    def setup_bricks(self):
        self.coin_group = pg.sprite.Group()
        self.powerup_group = pg.sprite.Group()
        self.brick_pieces_group = pg.sprite.Group()

        # bunch of bricks, some have goodies inside
        brick1 = bricks.Brick(858, 365)
        brick2 = bricks.Brick(944, 365)
        brick3 = bricks.Brick(1030, 365)
        brick4 = bricks.Brick(3299, 365)
        brick5 = bricks.Brick(3385, 365)
        brick6 = bricks.Brick(3430, 193)
        brick7 = bricks.Brick(3473, 193)
        brick8 = bricks.Brick(3516, 193)
        brick9 = bricks.Brick(3559, 193)
        brick10 = bricks.Brick(3602, 193)
        brick11 = bricks.Brick(3645, 193)
        brick12 = bricks.Brick(3688, 193)
        brick13 = bricks.Brick(3731, 193)
        brick14 = bricks.Brick(3901, 193)
        brick15 = bricks.Brick(3944, 193)
        brick16 = bricks.Brick(3987, 193)
        brick17 = bricks.Brick(4030, 365, c.SIXCOINS, self.coin_group)
        brick18 = bricks.Brick(4287, 365)
        brick19 = bricks.Brick(4330, 365, c.STAR, self.powerup_group)
        brick20 = bricks.Brick(5058, 365)
        brick21 = bricks.Brick(5187, 193)
        brick22 = bricks.Brick(5230, 193)
        brick23 = bricks.Brick(5273, 193)
        brick24 = bricks.Brick(5488, 193)
        brick25 = bricks.Brick(5574, 193)
        brick26 = bricks.Brick(5617, 193)
        brick27 = bricks.Brick(5531, 365)
        brick28 = bricks.Brick(5574, 365)
        brick29 = bricks.Brick(7202, 365)
        brick30 = bricks.Brick(7245, 365)
        brick31 = bricks.Brick(7331, 365)

        self.brick_group = pg.sprite.Group(brick1, brick2, brick3, brick4, brick5, brick6,
                                           brick7, brick8, brick9, brick10, brick11, brick12,
                                           brick13, brick14, brick15, brick16, brick17, brick18,
                                           brick19, brick20, brick21, brick22, brick23, brick24,
                                           brick25, brick26, brick27, brick28, brick29, brick30, brick31)

    def setup_coin_boxes(self):
        # ? blocks
        coin_box1 = coin_box.Coin_box(685, 365, c.COIN, self.coin_group)
        coin_box2 = coin_box.Coin_box(901, 365, c.MUSHROOM, self.powerup_group)
        coin_box3 = coin_box.Coin_box(987, 365, c.COIN, self.coin_group)
        coin_box4 = coin_box.Coin_box(943, 193, c.COIN, self.coin_group)
        coin_box5 = coin_box.Coin_box(3342, 365, c.MUSHROOM, self.powerup_group)
        coin_box6 = coin_box.Coin_box(4030, 193, c.COIN, self.coin_group)
        coin_box7 = coin_box.Coin_box(4544, 365, c.COIN, self.coin_group)
        coin_box8 = coin_box.Coin_box(4672, 365, c.COIN, self.coin_group)
        coin_box9 = coin_box.Coin_box(4672, 193, c.MUSHROOM, self.powerup_group)
        coin_box10 = coin_box.Coin_box(4800, 365, c.COIN, self.coin_group)
        coin_box11 = coin_box.Coin_box(5531, 193, c.COIN, self.coin_group)
        coin_box12 = coin_box.Coin_box(7288, 365, c.COIN, self.coin_group)

        self.coin_box_group = pg.sprite.Group(coin_box1, coin_box2, coin_box3, coin_box4,
                                              coin_box5, coin_box6, coin_box7, coin_box8,
                                              coin_box9, coin_box10, coin_box11, coin_box12)

    def setup_flag_pole(self):
        self.flag = flagpole.Flag(8505, 100)

        # pole segments stacked vertically
        pole0 = flagpole.Pole(8505, 97)
        pole1 = flagpole.Pole(8505, 137)
        pole2 = flagpole.Pole(8505, 177)
        pole3 = flagpole.Pole(8505, 217)
        pole4 = flagpole.Pole(8505, 257)
        pole5 = flagpole.Pole(8505, 297)
        pole6 = flagpole.Pole(8505, 337)
        pole7 = flagpole.Pole(8505, 377)
        pole8 = flagpole.Pole(8505, 417)
        pole9 = flagpole.Pole(8505, 450)

        finial = flagpole.Finial(8507, 97)

        self.flag_pole_group = pg.sprite.Group(self.flag, finial, pole0, pole1, pole2,
                                               pole3, pole4, pole5, pole6, pole7, pole8, pole9)

    def setup_enemies(self):
        self.enemy_spawner.reset()
        self.enemy_spawner.set_spawn_enabled(True)

        # starting enemies
        initial_positions = [
            ('goomba', 600, c.LEFT),
            ('goomba', 1000, c.LEFT),
            ('goomba', 1600, c.LEFT),
        ]

        for enemy_type, x_pos, direction in initial_positions:
            try:
                if enemy_type == 'goomba':
                    enemy = enemies.Goomba(y=c.GROUND_HEIGHT, x=x_pos, direction=direction)
                elif enemy_type == 'koopa':
                    enemy = enemies.Koopa(y=c.GROUND_HEIGHT, x=x_pos, direction=direction)
                else:
                    continue
                self.enemy_group.add(enemy)
            except:
                pass

    def setup_mario(self):
        self.mario = mario.Mario()
        if self.game_info[c.CAMERA_START_X] > 0:
            self.mario.rect.x = self.game_info[c.CAMERA_START_X] + 110
        else:
            self.mario.rect.x = self.viewport.x + 110
        self.mario.rect.bottom = c.GROUND_HEIGHT

    def setup_checkpoints(self):
        check1 = checkpoint.Checkpoint(510, "1")
        check2 = checkpoint.Checkpoint(1400, '2')
        check11 = checkpoint.Checkpoint(8504, '11', 5, 6)
        check12 = checkpoint.Checkpoint(8775, '12')
        check13 = checkpoint.Checkpoint(2740, 'secret_mushroom', 360, 40, 12)

        self.check_point_group = pg.sprite.Group(check1, check2, check11, check12, check13)

    def setup_spritegroups(self):
        self.sprites_about_to_die_group = pg.sprite.Group()
        self.shell_group = pg.sprite.Group()
        self.enemy_group = pg.sprite.Group()

        # auto-fire weapons like vampire survivors
        self.auto_fireball_group = pg.sprite.Group()
        self.last_auto_fire_time = 0
        self.auto_fire_interval = 2000  # 2 sec cooldown

        # homing missiles basically
        self.tracking_fireball_group = pg.sprite.Group()
        self.last_tracking_fire_time = 0
        self.tracking_fire_interval = 8000  # 8 sec cooldown

        # grenade launcher vibes
        self.parabolic_particle_group = pg.sprite.Group()
        self.last_parabolic_time = 0
        self.parabolic_interval = 3000  # 3 sec cooldown

        self.ground_step_pipe_group = pg.sprite.Group(self.ground_group, self.pipe_group, self.step_group)

        self.mario_and_enemy_group = pg.sprite.Group(self.mario, self.enemy_group)

    def update(self, surface, keys, current_time):
        self.game_info[c.CURRENT_TIME] = self.current_time = current_time
        self.increment_debug_counter()

        # freeze game while picking buffs
        if self.buff_system.selection_active:
            self.blit_everything(surface)
            self.draw_pause_ui(surface)
            self.buff_system.draw(surface)
            return

        if not self.paused:
            self.handle_states(keys)
            self.check_if_time_out()
            self.check_level_up()
        self.blit_everything(surface)
        self.draw_pause_ui(surface)
        self.sound_manager.update(self.game_info, self.mario)

    def check_level_up(self):
        """did mario level up? show buff picker"""
        if self.mario.level > self.previous_level:
            levels_gained = self.mario.level - self.previous_level
            for _ in range(levels_gained):
                self.buff_system.trigger_level_up()
            self.previous_level = self.mario.level

    def handle_states(self, keys):
        if self.state == c.FROZEN:
            self.update_during_transition_state(keys)
        elif self.state == c.NOT_FROZEN:
            self.update_all_sprites(keys)
        elif self.state == c.IN_CASTLE:
            self.update_while_in_castle()
        elif self.state == c.FLAG_AND_FIREWORKS:
            self.update_flag_and_fireworks()

    def update_during_transition_state(self, keys):
        if self.cheat_panel.check_level_up_requests():
            self.mario.level_up()
        self.mario.update(keys, self.game_info,
                          super_jump=self.cheat_panel.cheats['super_jump'],
                          flying=self.cheat_panel.cheats['fly'])
        for score in self.moving_score_list:
            score.update(self.moving_score_list, self.game_info)
        if self.flag_score:
            self.flag_score.update(None, self.game_info)
            self.check_to_add_flag_score()
        self.coin_box_group.update(self.game_info)
        self.flag_pole_group.update(self.game_info)
        self.check_if_mario_in_transition_state()
        self.check_flag()
        self.check_for_mario_death()
        self.overhead_info_display.update(self.game_info, self.mario)

        # weapons still work during transitions
        self.auto_fireball_group.update(self.game_info, self.viewport)
        self.tracking_fireball_group.update(self.game_info, self.viewport, self.enemy_group)
        self.parabolic_particle_group.update(self.game_info, self.viewport)
        self.check_auto_fireball_collisions()
        self.check_tracking_fireball_collisions()
        self.check_parabolic_particle_collisions()

    def check_if_mario_in_transition_state(self):
        if self.mario.in_transition_state:
            self.game_info[c.LEVEL_STATE] = self.state = c.FROZEN
        elif self.mario.in_transition_state == False:
            if self.state == c.FROZEN:
                self.game_info[c.LEVEL_STATE] = self.state = c.NOT_FROZEN

    def update_all_sprites(self, keys):
        if self.cheat_panel.check_level_up_requests():
            self.mario.level_up()
        self.mario.update(keys, self.game_info,
                          super_jump=self.cheat_panel.cheats['super_jump'],
                          flying=self.cheat_panel.cheats['fly'])

        if not self.mario.dead and self.mario.state not in [c.FLAGPOLE, c.WALKING_TO_CASTLE, c.END_OF_LEVEL_FALL]:
            self.difficulty_scaler.update_difficulty(self.mario)
            self.enemy_spawner.update(self.current_time, self.mario, self.enemy_group, self.viewport)

        for score in self.moving_score_list:
            score.update(self.moving_score_list, self.game_info)
        if self.flag_score:
            self.flag_score.update(None, self.game_info)
            self.check_to_add_flag_score()
        self.flag_pole_group.update()
        self.check_points_check()
        self.enemy_group.update(self.game_info)
        self.sprites_about_to_die_group.update(self.game_info, self.viewport)
        self.shell_group.update(self.game_info)
        self.brick_group.update()
        self.coin_box_group.update(self.game_info)
        self.powerup_group.update(self.game_info, self.viewport)
        self.coin_group.update(self.game_info, self.viewport)
        self.brick_pieces_group.update()

        self.adjust_sprite_positions()
        self.check_if_mario_in_transition_state()
        self.check_for_mario_death()
        self.update_viewport()
        self.overhead_info_display.update(self.game_info, self.mario)

        if not self.mario.dead and self.mario.state not in [c.FLAGPOLE, c.WALKING_TO_CASTLE, c.END_OF_LEVEL_FALL]:
            self.update_auto_weapon()
            self.update_tracking_weapon()
            self.update_parabolic_weapon()

        self.auto_fireball_group.update(self.game_info, self.viewport)
        self.tracking_fireball_group.update(self.game_info, self.viewport, self.enemy_group)
        self.parabolic_particle_group.update(self.game_info, self.viewport)
        self.check_auto_fireball_collisions()
        self.check_tracking_fireball_collisions()
        self.check_parabolic_particle_collisions()

    def update_auto_weapon(self):
        """fires left and right automatically"""
        effective_interval = self.buff_system.get_correct_fire_rate(self.auto_fire_interval)
        if self.current_time - self.last_auto_fire_time >= effective_interval:
            self.last_auto_fire_time = self.current_time

            fireball_right = powerups.AutoFireball(
                self.mario.rect.centerx,
                self.mario.rect.centery,
                c.RIGHT
            )
            self.auto_fireball_group.add(fireball_right)

            fireball_left = powerups.AutoFireball(
                self.mario.rect.centerx,
                self.mario.rect.centery,
                c.LEFT
            )
            self.auto_fireball_group.add(fireball_left)

            setup.SFX['fireball'].play()

    def update_tracking_weapon(self):
        """homing fireball that chases enemies"""
        if not self.buff_system.has_tracking_fireball:
            return

        effective_cooldown = self.buff_system.get_tracking_cooldown(self.tracking_fire_interval)

        if self.current_time - self.last_tracking_fire_time >= effective_cooldown:
            self.last_tracking_fire_time = self.current_time

            tracking_speed = self.buff_system.get_tracking_speed()
            explosion_radius = self.buff_system.get_tracking_explosion_radius()
            tracking_count = self.buff_system.get_tracking_count()

            for i in range(tracking_count):
                # spread em out a bit so they don't stack
                offset_x = (i - tracking_count // 2) * 10
                tracking_ball = powerups.TrackingFireball(
                    self.mario.rect.centerx + offset_x,
                    self.mario.rect.centery,
                    speed=tracking_speed,
                    explosion_radius=explosion_radius
                )
                self.tracking_fireball_group.add(tracking_ball)

            setup.SFX['fireball'].play()

    def update_parabolic_weapon(self):
        """lobs projectiles in an arc"""
        if not self.buff_system.has_parabolic_particle:
            return

        effective_cooldown = self.buff_system.get_parabolic_cooldown(self.parabolic_interval)

        if self.current_time - self.last_parabolic_time >= effective_cooldown:
            self.last_parabolic_time = self.current_time

            speed_multiplier = self.buff_system.get_parabolic_speed_multiplier()
            angles = self.buff_system.get_parabolic_spread_angles()

            for direction in angles:
                particle = powerups.ParabolicParticle(
                    self.mario.rect.centerx,
                    self.mario.rect.top,
                    direction,
                    speed_multiplier=speed_multiplier
                )
                self.parabolic_particle_group.add(particle)

            setup.SFX['fireball'].play()

    def check_auto_fireball_collisions(self):
        """see what our fireballs hit"""
        for fireball in list(self.auto_fireball_group):
            if fireball.state != 'flying':
                continue

            enemy = pg.sprite.spritecollideany(fireball, self.enemy_group)
            if enemy:
                self.fireball_kill_enemy(fireball, enemy)
                continue

            shell = pg.sprite.spritecollideany(fireball, self.shell_group)
            if shell:
                self.fireball_kill_enemy(fireball, shell)
                continue

            # hit a wall
            collide_group = pg.sprite.Group(
                self.ground_group, self.pipe_group, self.step_group,
                self.coin_box_group, self.brick_group
            )
            collider = pg.sprite.spritecollideany(fireball, collide_group)
            if collider:
                fireball.explode()

    def fireball_kill_enemy(self, fireball, enemy):
        """boom, enemy dead"""
        setup.SFX['kick'].play()
        self.game_info[c.SCORE] += 100
        self.moving_score_list.append(
            score.Score(enemy.rect.centerx - self.viewport.x, enemy.rect.y, 100))

        base_exp = config.ENEMY_BASE_EXP
        exp_reward = self.buff_system.get_correct_exp(base_exp)
        self.mario.gain_experience(exp_reward)

        fireball.explode()

        enemy.kill()
        self.sprites_about_to_die_group.add(enemy)
        if fireball.direction == c.RIGHT:
            enemy.start_death_jump(c.RIGHT)
        else:
            enemy.start_death_jump(c.LEFT)

    def check_tracking_fireball_collisions(self):
        """tracking fireballs do splash damage"""
        for fireball in list(self.tracking_fireball_group):
            if fireball.state != 'tracking':
                continue

            enemy = pg.sprite.spritecollideany(fireball, self.enemy_group)
            if enemy:
                fireball.explode()
                self.tracking_fireball_area_damage(fireball)
                break

    def tracking_fireball_area_damage(self, fireball):
        """everything in blast radius dies"""
        explosion_rect = fireball.get_explosion_rect()

        for enemy in list(self.enemy_group):
            if explosion_rect.colliderect(enemy.rect):
                setup.SFX['kick'].play()
                self.game_info[c.SCORE] += 100
                self.moving_score_list.append(
                    score.Score(enemy.rect.centerx - self.viewport.x, enemy.rect.y, 100))

                base_exp = 25
                exp_reward = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_reward)

                enemy.kill()
                self.sprites_about_to_die_group.add(enemy)
                enemy.start_death_jump(c.RIGHT)

    def check_parabolic_particle_collisions(self):
        """arcing shots hit stuff"""
        for particle in list(self.parabolic_particle_group):
            if particle.state != 'flying':
                continue

            enemy = pg.sprite.spritecollideany(particle, self.enemy_group)
            if enemy:
                setup.SFX['kick'].play()
                self.game_info[c.SCORE] += 100
                self.moving_score_list.append(
                    score.Score(enemy.rect.centerx - self.viewport.x, enemy.rect.y, 100))

                base_exp = 20
                exp_reward = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_reward)

                enemy.kill()
                self.sprites_about_to_die_group.add(enemy)
                enemy.start_death_jump(c.RIGHT if particle.direction == 'right_up' else c.LEFT)

                # these punch through enemies

            # die on ground contact
            ground_hit = pg.sprite.spritecollideany(particle, self.ground_group)
            if ground_hit and particle.y_vel > 0:
                particle.kill()

    def check_points_check(self):
        checkpoint = pg.sprite.spritecollideany(self.mario, self.check_point_group)
        if checkpoint:
            checkpoint.kill()

            for i in range(1, 3):
                if checkpoint.name == str(i):
                    self.last_checkpoint = i

            if checkpoint.name == '11':
                # hit flagpole!
                self.last_checkpoint = 3
                self.mario.state = c.FLAGPOLE
                self.mario.invincible = False
                self.mario.flag_pole_right = checkpoint.rect.right
                if self.mario.rect.bottom < self.flag.rect.y:
                    self.mario.rect.bottom = self.flag.rect.y
                self.flag.state = c.SLIDE_DOWN
                self.create_flag_points()
                self.enemy_spawner.set_spawn_enabled(False)

            elif checkpoint.name == '12':
                # entered castle
                self.state = c.IN_CASTLE
                self.mario.kill()
                self.mario.state == c.STAND
                self.mario.in_castle = True
                self.overhead_info_display.state = c.FAST_COUNT_DOWN

            elif checkpoint.name == 'secret_mushroom' and self.mario.y_vel < 0:
                # hidden 1up block
                mushroom_box = coin_box.Coin_box(checkpoint.rect.x,
                                                 checkpoint.rect.bottom - 40,
                                                 '1up_mushroom',
                                                 self.powerup_group)
                mushroom_box.start_bump(self.moving_score_list)
                self.coin_box_group.add(mushroom_box)
                self.mario.y_vel = 7
                self.mario.rect.y = mushroom_box.rect.bottom
                self.mario.state = c.FALL

            self.mario_and_enemy_group.add(self.enemy_group)

    def create_flag_points(self):
        # higher on pole = more points
        x = 8518
        y = c.GROUND_HEIGHT - 60
        mario_bottom = self.mario.rect.bottom

        if mario_bottom > (c.GROUND_HEIGHT - 40 - 40):
            self.flag_score = score.Score(x, y, config.FLAG_POINT_100, True)
            self.flag_score_total = config.FLAG_POINT_100
        elif mario_bottom > (c.GROUND_HEIGHT - 40 - 160):
            self.flag_score = score.Score(x, y, config.FLAG_POINT_400, True)
            self.flag_score_total = config.FLAG_POINT_400
        elif mario_bottom > (c.GROUND_HEIGHT - 40 - 240):
            self.flag_score = score.Score(x, y, config.FLAG_POINT_800, True)
            self.flag_score_total = config.FLAG_POINT_800
        elif mario_bottom > (c.GROUND_HEIGHT - 40 - 360):
            self.flag_score = score.Score(x, y, config.FLAG_POINT_2000, True)
            self.flag_score_total = config.FLAG_POINT_2000
        else:
            self.flag_score = score.Score(x, y, config.FLAG_POINT_5000, True)
            self.flag_score_total = config.FLAG_POINT_5000

    def adjust_sprite_positions(self):
        self.adjust_mario_position()
        self.adjust_enemy_position()
        self.adjust_shell_position()
        self.adjust_powerup_position()

    def adjust_mario_position(self):
        self.last_x_position = self.mario.rect.right
        self.mario.rect.x += round(self.mario.x_vel)
        self.check_mario_x_collisions()

        if self.mario.in_transition_state == False:
            self.mario.rect.y += round(self.mario.y_vel)
            self.check_mario_y_collisions()

        # dont let mario go off left edge
        if self.mario.rect.x < (self.viewport.x + 5):
            self.mario.rect.x = (self.viewport.x + 5)

    def check_mario_x_collisions(self):
        collider = pg.sprite.spritecollideany(self.mario, self.ground_step_pipe_group)
        coin_box = pg.sprite.spritecollideany(self.mario, self.coin_box_group)
        brick = pg.sprite.spritecollideany(self.mario, self.brick_group)
        enemy = pg.sprite.spritecollideany(self.mario, self.enemy_group)
        shell = pg.sprite.spritecollideany(self.mario, self.shell_group)
        powerup = pg.sprite.spritecollideany(self.mario, self.powerup_group)
        coin = pg.sprite.spritecollideany(self.mario, self.coin_group)

        if coin:
            base_exp = config.COIN_BASE_EXP
            exp_amount = self.buff_system.get_correct_exp(base_exp)
            self.mario.gain_experience(exp_amount)
            coin.kill()

        if coin_box:
            self.adjust_mario_for_x_collisions(coin_box)
        elif brick:
            self.adjust_mario_for_x_collisions(brick)
        elif collider:
            self.adjust_mario_for_x_collisions(collider)
        elif enemy:
            if self.mario.invincible or self.cheat_panel.cheats['invincible']:
                # invincible mario destroys enemies on contact
                setup.SFX['kick'].play()
                self.game_info[c.SCORE] += 100
                self.moving_score_list.append(
                    score.Score(self.mario.rect.right - self.viewport.x, self.mario.rect.y, 100))

                base_exp = 20
                exp_reward = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_reward)

                enemy.kill()
                enemy.start_death_jump(c.RIGHT)
                self.sprites_about_to_die_group.add(enemy)
            elif self.mario.big:
                # big mario shrinks
                setup.SFX['pipe'].play()
                self.mario.fire = False
                self.mario.y_vel = -1
                self.mario.state = c.BIG_TO_SMALL
                self.convert_fireflowers_to_mushrooms()
            elif self.mario.hurt_invincible:
                pass
            else:
                # rip
                self.mario.start_death_jump(self.game_info)
                self.state = c.FROZEN
        elif shell:
            self.adjust_mario_for_x_shell_collisions(shell)
        elif powerup:
            if powerup.name == c.STAR:
                self.game_info[c.SCORE] += 1000
                self.moving_score_list.append(
                    score.Score(self.mario.rect.centerx - self.viewport.x, self.mario.rect.y, 1000))
                self.mario.invincible = True
                self.mario.invincible_start_timer = self.current_time
            elif powerup.name == c.MUSHROOM:
                setup.SFX['powerup'].play()
                base_exp = config.MUSHROOM_BASE_EXP
                exp_amount = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_amount)
                self.moving_score_list.append(
                    score.Score(self.mario.rect.centerx - self.viewport.x, self.mario.rect.y - 20, f"+{exp_amount}EXP"))
            elif powerup.name == c.LIFE_MUSHROOM:
                self.moving_score_list.append(
                    score.Score(powerup.rect.right - self.viewport.x, powerup.rect.y, c.ONEUP))
                self.game_info[c.LIVES] += 1
                setup.SFX['one_up'].play()
            elif powerup.name == c.FIREFLOWER:
                setup.SFX['powerup'].play()
                self.game_info[c.SCORE] += 1000
                self.moving_score_list.append(
                    score.Score(self.mario.rect.centerx - self.viewport.x, self.mario.rect.y, 1000))
                if self.mario.big and self.mario.fire == False:
                    self.mario.state = c.BIG_TO_FIRE
                    self.mario.in_transition_state = True
                elif self.mario.big == False:
                    self.mario.state = c.SMALL_TO_BIG
                    self.mario.in_transition_state = True
                    self.convert_mushrooms_to_fireflowers()

            powerup.kill()

    def convert_mushrooms_to_fireflowers(self):
        # once mario is big, mushrooms become fire flowers
        for brick in self.brick_group:
            if brick.contents == c.MUSHROOM:
                brick.contents = c.FIREFLOWER
        for coin_box in self.coin_box_group:
            if coin_box.contents == c.MUSHROOM:
                coin_box.contents = c.FIREFLOWER

    def convert_fireflowers_to_mushrooms(self):
        # mario shrunk, fire flowers go back to mushrooms
        for brick in self.brick_group:
            if brick.contents == c.FIREFLOWER:
                brick.contents = c.MUSHROOM
        for coin_box in self.coin_box_group:
            if coin_box.contents == c.FIREFLOWER:
                coin_box.contents = c.MUSHROOM

    def adjust_mario_for_x_collisions(self, collider):
        if self.mario.rect.x < collider.rect.x:
            self.mario.rect.right = collider.rect.left
        else:
            self.mario.rect.left = collider.rect.right
        self.mario.x_vel = 0

    def adjust_mario_for_x_shell_collisions(self, shell):
        if shell.state == c.JUMPED_ON:
            # kick the shell
            if self.mario.rect.x < shell.rect.x:
                self.game_info[c.SCORE] += 400
                self.moving_score_list.append(
                    score.Score(shell.rect.centerx - self.viewport.x, shell.rect.y, 400))
                self.mario.rect.right = shell.rect.left
                shell.direction = c.RIGHT
                shell.x_vel = config.SHELL_SLIDE_VEL
                shell.rect.x += config.SHELL_SLIDE_VEL
            else:
                self.mario.rect.left = shell.rect.right
                shell.direction = c.LEFT
                shell.x_vel = -config.SHELL_SLIDE_VEL
                shell.rect.x += -config.SHELL_SLIDE_VEL
            shell.state = c.SHELL_SLIDE
        elif shell.state == c.SHELL_SLIDE:
            # sliding shell is dangerous!
            is_invincible = self.mario.invincible or self.cheat_panel.cheats['invincible']

            if self.mario.big and not is_invincible:
                self.mario.state = c.BIG_TO_SMALL
            elif is_invincible:
                self.game_info[c.SCORE] += 200
                self.moving_score_list.append(
                    score.Score(shell.rect.right - self.viewport.x, shell.rect.y, 200))
                shell.kill()
                self.sprites_about_to_die_group.add(shell)
                shell.start_death_jump(c.RIGHT)
            else:
                if not self.mario.hurt_invincible and not is_invincible:
                    self.state = c.FROZEN
                    self.mario.start_death_jump(self.game_info)

    def check_mario_y_collisions(self):
        ground_step_or_pipe = pg.sprite.spritecollideany(self.mario, self.ground_step_pipe_group)
        enemy = pg.sprite.spritecollideany(self.mario, self.enemy_group)
        shell = pg.sprite.spritecollideany(self.mario, self.shell_group)
        brick = pg.sprite.spritecollideany(self.mario, self.brick_group)
        coin_box = pg.sprite.spritecollideany(self.mario, self.coin_box_group)
        powerup = pg.sprite.spritecollideany(self.mario, self.powerup_group)
        coin = pg.sprite.spritecollideany(self.mario, self.coin_group)

        if coin:
            base_exp = 30
            exp_amount = self.buff_system.get_correct_exp(base_exp)
            self.mario.gain_experience(exp_amount)
            coin.kill()

        brick, coin_box = self.prevent_collision_conflict(brick, coin_box)

        if coin_box:
            self.adjust_mario_for_y_coin_box_collisions(coin_box)
        elif brick:
            self.adjust_mario_for_y_brick_collisions(brick)
        elif ground_step_or_pipe:
            self.adjust_mario_for_y_ground_pipe_collisions(ground_step_or_pipe)
        elif enemy:
            if self.mario.invincible:
                setup.SFX['kick'].play()

                base_exp = 20
                exp_reward = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_reward)

                enemy.kill()
                self.sprites_about_to_die_group.add(enemy)
                enemy.start_death_jump(c.RIGHT)
            else:
                self.adjust_mario_for_y_enemy_collisions(enemy)
        elif shell:
            self.adjust_mario_for_y_shell_collisions(shell)
        elif powerup:
            if powerup.name == c.STAR:
                setup.SFX['powerup'].play()
                powerup.kill()
                self.mario.invincible = True
                self.mario.invincible_start_timer = self.current_time

        self.test_if_mario_is_falling()

    def prevent_collision_conflict(self, obstacle1, obstacle2):
        # pick closest obstacle when hitting two at once
        if obstacle1 and obstacle2:
            obstacle1_distance = self.mario.rect.centerx - obstacle1.rect.centerx
            if obstacle1_distance < 0:
                obstacle1_distance *= -1
            obstacle2_distance = self.mario.rect.centerx - obstacle2.rect.centerx
            if obstacle2_distance < 0:
                obstacle2_distance *= -1

            if obstacle1_distance < obstacle2_distance:
                obstacle2 = False
            else:
                obstacle1 = False

        return obstacle1, obstacle2

    def adjust_mario_for_y_coin_box_collisions(self, coin_box):
        if self.mario.rect.y > coin_box.rect.y:
            # bonk from below
            if coin_box.state == c.RESTING:
                if coin_box.contents == c.COIN:
                    coin_box.start_bump(self.moving_score_list)
                else:
                    coin_box.start_bump(self.moving_score_list)
            elif coin_box.state == c.OPENED:
                pass
            setup.SFX['bump'].play()
            self.mario.y_vel = 7
            self.mario.rect.y = coin_box.rect.bottom
            self.mario.state = c.FALL
        else:
            # land on top
            self.mario.y_vel = 0
            self.mario.rect.bottom = coin_box.rect.top
            self.mario.state = c.WALK

    def adjust_mario_for_y_brick_collisions(self, brick):
        if self.mario.rect.y > brick.rect.y:
            # hit from below
            if brick.state == c.RESTING:
                if self.mario.big and brick.contents is None:
                    # smash it!
                    setup.SFX['brick_smash'].play()
                    self.check_if_enemy_on_brick(brick)
                    brick.kill()
                    self.brick_pieces_group.add(
                        bricks.BrickPiece(brick.rect.x, brick.rect.y - (brick.rect.height / 2), -2, -12),
                        bricks.BrickPiece(brick.rect.right, brick.rect.y - (brick.rect.height / 2), 2, -12),
                        bricks.BrickPiece(brick.rect.x, brick.rect.y, -2, -6),
                        bricks.BrickPiece(brick.rect.right, brick.rect.y, 2, -6))
                else:
                    setup.SFX['bump'].play()
                    self.check_if_enemy_on_brick(brick)
                    brick.start_bump(self.moving_score_list)
            elif brick.state == c.OPENED:
                setup.SFX['bump'].play()
            self.mario.y_vel = 7
            self.mario.rect.y = brick.rect.bottom
            self.mario.state = c.FALL
        else:
            self.mario.y_vel = 0
            self.mario.rect.bottom = brick.rect.top
            self.mario.state = c.WALK

    def check_if_enemy_on_brick(self, brick):
        # bump enemies off bricks
        brick.rect.y -= 5
        enemy = pg.sprite.spritecollideany(brick, self.enemy_group)
        if enemy:
            setup.SFX['kick'].play()
            self.game_info[c.SCORE] += 100
            self.moving_score_list.append(
                score.Score(enemy.rect.centerx - self.viewport.x, enemy.rect.y, 100))

            base_exp = 20
            exp_reward = self.buff_system.get_correct_exp(base_exp)
            self.mario.gain_experience(exp_reward)

            enemy.kill()
            self.sprites_about_to_die_group.add(enemy)
            if self.mario.rect.centerx > brick.rect.centerx:
                enemy.start_death_jump('right')
            else:
                enemy.start_death_jump('left')
        brick.rect.y += 5

    def adjust_mario_for_y_ground_pipe_collisions(self, collider):
        if collider.rect.bottom > self.mario.rect.bottom:
            self.mario.y_vel = 0
            self.mario.rect.bottom = collider.rect.top
            self.mario.double_jump_used = False
            if self.mario.state == c.END_OF_LEVEL_FALL:
                self.mario.state = c.WALKING_TO_CASTLE
            else:
                self.mario.state = c.WALK
        elif collider.rect.top < self.mario.rect.top:
            self.mario.y_vel = 7
            self.mario.rect.top = collider.rect.bottom
            self.mario.state = c.FALL

    def test_if_mario_is_falling(self):
        self.mario.rect.y += 1
        test_collide_group = pg.sprite.Group(self.ground_step_pipe_group, self.brick_group, self.coin_box_group)

        if pg.sprite.spritecollideany(self.mario, test_collide_group) is None:
            if self.mario.state != c.JUMP \
                    and self.mario.state != c.DEATH_JUMP \
                    and self.mario.state != c.SMALL_TO_BIG \
                    and self.mario.state != c.BIG_TO_FIRE \
                    and self.mario.state != c.BIG_TO_SMALL \
                    and self.mario.state != c.FLAGPOLE \
                    and self.mario.state != c.WALKING_TO_CASTLE \
                    and self.mario.state != c.END_OF_LEVEL_FALL:
                self.mario.state = c.FALL
            elif self.mario.state == c.WALKING_TO_CASTLE or self.mario.state == c.END_OF_LEVEL_FALL:
                self.mario.state = c.END_OF_LEVEL_FALL

        self.mario.rect.y -= 1

    def adjust_mario_for_y_enemy_collisions(self, enemy):
        if self.mario.y_vel > 0:
            # stomp!
            setup.SFX['stomp'].play()
            self.game_info[c.SCORE] += 100
            self.moving_score_list.append(
                score.Score(enemy.rect.centerx - self.viewport.x, enemy.rect.y, 100))

            base_exp = 20
            exp_reward = self.buff_system.get_correct_exp(base_exp)
            self.mario.gain_experience(exp_reward)

            enemy.state = c.JUMPED_ON
            enemy.kill()
            if enemy.name == c.GOOMBA:
                enemy.death_timer = self.current_time
                self.sprites_about_to_die_group.add(enemy)
            elif enemy.name == c.KOOPA:
                self.shell_group.add(enemy)
            self.mario.rect.bottom = enemy.rect.top
            self.mario.state = c.JUMP
            self.mario.y_vel = -7
        else:
            # walked into enemy from side, ouch
            if not (self.mario.invincible or self.cheat_panel.cheats['invincible']) and not self.mario.big:
                self.mario.start_death_jump(self.game_info)
                self.state = c.FROZEN
                self.game_info[c.MARIO_DEAD] = True
            elif self.mario.big and not self.mario.invincible:
                setup.SFX['pipe'].play()
                self.mario.fire = False
                self.mario.y_vel = -1
                self.mario.state = c.BIG_TO_SMALL
                self.convert_fireflowers_to_mushrooms()

    def adjust_mario_for_y_shell_collisions(self, shell):
        if self.mario.y_vel > 0:
            self.game_info[c.SCORE] += 400
            self.moving_score_list.append(
                score.Score(self.mario.rect.centerx - self.viewport.x, self.mario.rect.y, 400))
            if shell.state == c.JUMPED_ON:
                # kick it
                setup.SFX['kick'].play()
                shell.state = c.SHELL_SLIDE
                if self.mario.rect.centerx < shell.rect.centerx:
                    shell.direction = c.RIGHT
                    shell.rect.left = self.mario.rect.right + 5
                else:
                    shell.direction = c.LEFT
                    shell.rect.right = self.mario.rect.left - 5
            else:
                # stop it
                shell.state = c.JUMPED_ON

    def adjust_enemy_position(self):
        """only update enemies near camera for perf"""
        process_left = self.viewport.x - 200
        process_right = self.viewport.right + 200

        for enemy in self.enemy_group:
            if process_left <= enemy.rect.x <= process_right:
                enemy.rect.x += enemy.x_vel
                enemy.rect.y += enemy.y_vel
                self.check_enemy_x_collisions(enemy)
                self.check_enemy_y_collisions(enemy)

            self.delete_if_off_screen(enemy)

    def check_enemy_x_collisions(self, enemy):
        enemy.kill()
        collider = pg.sprite.spritecollideany(enemy, self.ground_step_pipe_group)

        if collider:
            # turn around at walls
            if enemy.direction == c.RIGHT:
                enemy.rect.right = collider.rect.left
                enemy.direction = c.LEFT
                enemy.x_vel = -2
            elif enemy.direction == c.LEFT:
                enemy.rect.left = collider.rect.right
                enemy.direction = c.RIGHT
                enemy.x_vel = 2

        self.enemy_group.add(enemy)
        self.mario_and_enemy_group.add(self.enemy_group)

    def check_enemy_y_collisions(self, enemy):
        collider = pg.sprite.spritecollideany(enemy, self.ground_step_pipe_group)
        brick = pg.sprite.spritecollideany(enemy, self.brick_group)
        coin_box = pg.sprite.spritecollideany(enemy, self.coin_box_group)

        if collider:
            if enemy.rect.bottom > collider.rect.bottom:
                enemy.y_vel = 7
                enemy.rect.top = collider.rect.bottom
                enemy.state = c.FALL
            elif enemy.rect.bottom < collider.rect.bottom:
                enemy.y_vel = 0
                enemy.rect.bottom = collider.rect.top
                enemy.state = c.WALK
        elif brick:
            if brick.state == c.BUMPED:
                # brick bump kills enemies standing on it
                base_exp = 20
                exp_reward = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_reward)

                enemy.kill()
                self.sprites_about_to_die_group.add(enemy)
                if self.mario.rect.centerx > brick.rect.centerx:
                    enemy.start_death_jump('right')
                else:
                    enemy.start_death_jump('left')
            elif enemy.rect.x > brick.rect.x:
                enemy.y_vel = 7
                enemy.rect.top = brick.rect.bottom
                enemy.state = c.FALL
            else:
                enemy.y_vel = 0
                enemy.rect.bottom = brick.rect.top
                enemy.state = c.WALK
        elif coin_box:
            if coin_box.state == c.BUMPED:
                self.game_info[c.SCORE] += 100
                self.moving_score_list.append(
                    score.Score(enemy.rect.centerx - self.viewport.x, enemy.rect.y, 100))

                base_exp = 20
                exp_reward = self.buff_system.get_correct_exp(base_exp)
                self.mario.gain_experience(exp_reward)

                enemy.kill()
                self.sprites_about_to_die_group.add(enemy)
                if self.mario.rect.centerx > coin_box.rect.centerx:
                    enemy.start_death_jump('right')
                else:
                    enemy.start_death_jump('left')
            elif enemy.rect.x > coin_box.rect.x:
                enemy.y_vel = 7
                enemy.rect.top = coin_box.rect.bottom
                enemy.state = c.FALL
            else:
                enemy.y_vel = 0
                enemy.rect.bottom = coin_box.rect.top
                enemy.state = c.WALK
        else:
            enemy.rect.y += 1
            test_group = pg.sprite.Group(self.ground_step_pipe_group, self.coin_box_group, self.brick_group)
            if pg.sprite.spritecollideany(enemy, test_group) is None:
                if enemy.state != c.JUMP:
                    enemy.state = c.FALL
            enemy.rect.y -= 1

    def adjust_shell_position(self):
        for shell in self.shell_group:
            shell.rect.x += shell.x_vel
            self.check_shell_x_collisions(shell)
            shell.rect.y += shell.y_vel
            self.check_shell_y_collisions(shell)
            self.delete_if_off_screen(shell)

    def check_shell_x_collisions(self, shell):
        """shell bouncing off walls and killing stuff"""
        collider = pg.sprite.spritecollideany(shell, self.ground_step_pipe_group)
        enemy = pg.sprite.spritecollideany(shell, self.enemy_group)

        if collider:
            setup.SFX['bump'].play()
            if shell.x_vel > 0:
                shell.direction = c.LEFT
                shell.rect.right = collider.rect.left
            else:
                shell.direction = c.RIGHT
                shell.rect.left = collider.rect.right

            # shell dies after too many bounces
            if hasattr(shell, 'register_hit'):
                if shell.register_hit(self.current_time):
                    self.game_info[c.SCORE] += 100
                    self.moving_score_list.append(
                        score.Score(shell.rect.centerx - self.viewport.x, shell.rect.y, 100))

                    base_exp = 25
                    exp_reward = self.buff_system.get_correct_exp(base_exp)
                    self.mario.gain_experience(exp_reward)

                    shell.kill()
                    self.sprites_about_to_die_group.add(shell)
                    shell.start_death_jump(shell.direction)
                    return

        if enemy:
            # shell kills enemies it hits
            setup.SFX['kick'].play()
            self.game_info[c.SCORE] += 100
            self.moving_score_list.append(
                score.Score(enemy.rect.right - self.viewport.x, enemy.rect.y, 100))

            base_exp = 20
            exp_reward = self.buff_system.get_correct_exp(base_exp)
            self.mario.gain_experience(exp_reward)

            enemy.kill()
            self.sprites_about_to_die_group.add(enemy)
            enemy.start_death_jump(shell.direction)

    def check_shell_y_collisions(self, shell):
        collider = pg.sprite.spritecollideany(shell, self.ground_step_pipe_group)
        if collider:
            shell.y_vel = 0
            shell.rect.bottom = collider.rect.top
            shell.state = c.SHELL_SLIDE
        else:
            shell.rect.y += 1
            if pg.sprite.spritecollideany(shell, self.ground_step_pipe_group) is None:
                shell.state = c.FALL
            shell.rect.y -= 1

    def adjust_powerup_position(self):
        for powerup in self.powerup_group:
            if powerup.name == c.MUSHROOM:
                self.adjust_mushroom_position(powerup)
            elif powerup.name == c.STAR:
                self.adjust_star_position(powerup)
            elif powerup.name == '1up_mushroom':
                self.adjust_mushroom_position(powerup)

    def adjust_mushroom_position(self, mushroom):
        if mushroom.state != c.REVEAL:
            mushroom.rect.x += mushroom.x_vel
            self.check_mushroom_x_collisions(mushroom)
            mushroom.rect.y += mushroom.y_vel
            self.check_mushroom_y_collisions(mushroom)
            self.delete_if_off_screen(mushroom)

    def check_mushroom_x_collisions(self, mushroom):
        collider = pg.sprite.spritecollideany(mushroom, self.ground_step_pipe_group)
        brick = pg.sprite.spritecollideany(mushroom, self.brick_group)
        coin_box = pg.sprite.spritecollideany(mushroom, self.coin_box_group)

        if collider:
            self.adjust_mushroom_for_collision_x(mushroom, collider)
        elif brick:
            self.adjust_mushroom_for_collision_x(mushroom, brick)
        elif coin_box:
            self.adjust_mushroom_for_collision_x(mushroom, coin_box)

    def check_mushroom_y_collisions(self, mushroom):
        collider = pg.sprite.spritecollideany(mushroom, self.ground_step_pipe_group)
        brick = pg.sprite.spritecollideany(mushroom, self.brick_group)
        coin_box = pg.sprite.spritecollideany(mushroom, self.coin_box_group)

        if collider:
            self.adjust_mushroom_for_collision_y(mushroom, collider)
        elif brick:
            self.adjust_mushroom_for_collision_y(mushroom, brick)
        elif coin_box:
            self.adjust_mushroom_for_collision_y(mushroom, coin_box)
        else:
            self.check_if_falling(mushroom, self.ground_step_pipe_group)
            self.check_if_falling(mushroom, self.brick_group)
            self.check_if_falling(mushroom, self.coin_box_group)

    def adjust_mushroom_for_collision_x(self, item, collider):
        if item.rect.x < collider.rect.x:
            item.rect.right = collider.rect.x
            item.direction = c.LEFT
        else:
            item.rect.x = collider.rect.right
            item.direction = c.RIGHT

    def adjust_mushroom_for_collision_y(self, item, collider):
        item.rect.bottom = collider.rect.y
        item.state = c.SLIDE
        item.y_vel = 0

    def adjust_star_position(self, star):
        if star.state == c.BOUNCE:
            star.rect.x += star.x_vel
            self.check_mushroom_x_collisions(star)
            star.rect.y += star.y_vel
            self.check_star_y_collisions(star)
            star.y_vel += star.gravity
            self.delete_if_off_screen(star)

    def check_star_y_collisions(self, star):
        collider = pg.sprite.spritecollideany(star, self.ground_step_pipe_group)
        brick = pg.sprite.spritecollideany(star, self.brick_group)
        coin_box = pg.sprite.spritecollideany(star, self.coin_box_group)

        if collider:
            self.adjust_star_for_collision_y(star, collider)
        elif brick:
            self.adjust_star_for_collision_y(star, brick)
        elif coin_box:
            self.adjust_star_for_collision_y(star, coin_box)

    def adjust_star_for_collision_y(self, star, collider):
        if star.rect.y > collider.rect.y:
            star.rect.y = collider.rect.bottom
            star.y_vel = 0
        else:
            star.rect.bottom = collider.rect.top
            star.start_bounce(-8)

    def check_if_falling(self, sprite, sprite_group):
        sprite.rect.y += 1
        if pg.sprite.spritecollideany(sprite, sprite_group) is None:
            if sprite.state != c.JUMP:
                sprite.state = c.FALL
        sprite.rect.y -= 1

    def delete_if_off_screen(self, enemy):
        # cleanup sprites that went off screen
        if enemy.rect.x < (self.viewport.x - 300):
            enemy.kill()
        elif enemy.rect.y > c.SCREEN_HEIGHT + 100:
            enemy.kill()
        elif enemy.rect.y > (self.viewport.bottom):
            enemy.kill()
        elif enemy.state == c.SHELL_SLIDE:
            if enemy.rect.x > (self.viewport.right + 500):
                enemy.kill()

    def check_flag(self):
        if (self.flag.state == c.BOTTOM_OF_POLE and self.mario.state == c.FLAGPOLE):
            self.mario.set_state_to_bottom_of_pole()

    def check_to_add_flag_score(self):
        if self.flag_score.y_vel == 0:
            self.game_info[c.SCORE] += self.flag_score_total
            self.flag_score_total = 0

    def check_for_mario_death(self):
        if self.mario.rect.y > c.SCREEN_HEIGHT and not self.mario.in_castle:
            # fell in pit
            self.mario.dead = True
            self.mario.x_vel = 0
            self.state = c.FROZEN
            self.game_info[c.MARIO_DEAD] = True

        if self.mario.dead:
            self.play_death_song()

    def play_death_song(self):
        if self.death_timer == 0:
            self.death_timer = self.current_time
        elif (self.current_time - self.death_timer) > 3000:
            self.set_game_info_values()
            self.done = True

    def set_game_info_values(self):
        if self.game_info[c.SCORE] > self.persist[c.TOP_SCORE]:
            self.persist[c.TOP_SCORE] = self.game_info[c.SCORE]
        if self.mario.dead:
            self.persist[c.LIVES] -= 1

            # save exp for next life
            self.persist[c.EXPERIENCE] = self.mario.experience
            self.persist['mario_level'] = self.mario.level
            self.persist['mario_exp_to_next'] = self.mario.exp_to_next_level

        if self.persist[c.LIVES] == 0:
            # game over man
            self.next = c.GAME_OVER
            self.game_info[c.CAMERA_START_X] = 0
            self.persist[c.EXPERIENCE] = 0
            self.persist['mario_level'] = 1
            self.persist['mario_exp_to_next'] = 100
            self.persist['full_reset_buff_system'] = True
        elif self.mario.dead:
            # respawn at checkpoint
            if self.last_checkpoint > 0:
                checkpoint_pos = self.checkpoint_positions[self.last_checkpoint]
                self.game_info[c.CAMERA_START_X] = checkpoint_pos[0] - 440
            else:
                self.game_info[c.CAMERA_START_X] = 0
            self.next = c.LOAD_SCREEN
        elif self.overhead_info_display.time == 0:
            if (self.mario.in_castle or self.state == c.IN_CASTLE or
                    self.state == c.FLAG_AND_FIREWORKS or self.next == c.GAME_OVER):
                pass
            else:
                self.next = c.TIME_OUT
        else:
            self.next = c.MAIN_MENU
            self.game_info[c.CAMERA_START_X] = 0

    def check_if_time_out(self):
        # don't time out during end sequence
        if self.state == c.IN_CASTLE or self.state == c.FLAG_AND_FIREWORKS:
            return

        flagpole_states = [c.FLAGPOLE, c.BOTTOM_OF_POLE, c.WALKING_TO_CASTLE, c.END_OF_LEVEL_FALL]
        if self.mario.state in flagpole_states:
            return

        if self.mario.in_castle:
            return

        if self.overhead_info_display.time <= 0 and not self.mario.dead:
            self.done = True
            self.next = c.TIME_OUT
            self.set_game_info_values()

    def update_viewport(self):
        # camera follows mario with dead zones
        left_dead_zone = self.viewport.x + self.viewport.w * 0.2
        right_dead_zone = self.viewport.x + self.viewport.w * 0.8
        mario_right = self.mario.rect.right
        mario_left = self.mario.rect.left

        new_viewport_x = self.viewport.x

        if mario_left < left_dead_zone:
            new_viewport_x = mario_left - self.viewport.w * 0.2
        elif mario_right > right_dead_zone:
            new_viewport_x = mario_right - self.viewport.w * 0.8

        highest = self.level_rect.w - self.viewport.w
        new_viewport_x = max(0, min(highest, new_viewport_x))

        if new_viewport_x != self.viewport.x:
            self.viewport.x = new_viewport_x
            self.game_info[c.CAMERA_START_X] = self.viewport.x

    def update_while_in_castle(self):
        for score in self.moving_score_list:
            score.update(self.moving_score_list, self.game_info)
        self.overhead_info_display.update(self.game_info)

        if self.overhead_info_display.state == c.END_OF_LEVEL:
            self.state = c.FLAG_AND_FIREWORKS
            self.flag_pole_group.add(castle_flag.Flag(8745, 322))

    def update_flag_and_fireworks(self):
        for score in self.moving_score_list:
            score.update(self.moving_score_list, self.game_info)
        self.overhead_info_display.update(self.game_info)
        self.flag_pole_group.update()
        self.end_game()

    def end_game(self):
        if self.flag_timer == 0:
            self.flag_timer = self.current_time
        elif (self.current_time - self.flag_timer) > 2000:
            self.set_game_info_values()
            self.next = c.GAME_OVER
            self.sound_manager.stop_music()
            self.done = True

    def blit_everything(self, surface):
        self.level.blit(self.background, self.viewport, self.viewport)
        if self.flag_score:
            self.flag_score.draw(self.level)
        self.powerup_group.draw(self.level)
        self.coin_group.draw(self.level)
        self.brick_group.draw(self.level)
        self.coin_box_group.draw(self.level)
        self.sprites_about_to_die_group.draw(self.level)
        self.shell_group.draw(self.level)
        self.brick_pieces_group.draw(self.level)
        self.flag_pole_group.draw(self.level)
        self.mario_and_enemy_group.draw(self.level)

        self.auto_fireball_group.draw(self.level)
        self.tracking_fireball_group.draw(self.level)
        self.parabolic_particle_group.draw(self.level)

        surface.blit(self.level, (0, 0), self.viewport)
        self.overhead_info_display.draw(surface)
        for score in self.moving_score_list:
            score.draw(surface)

        self.cheat_panel.draw(surface)
        self.draw_pause_ui(surface)

    def draw_pause_ui(self, surface):
        # pause button top left
        pg.draw.rect(surface, (255, 255, 255), self.pause_button_rect)
        pg.draw.rect(surface, (0, 0, 0), self.pause_button_rect, 2)
        pause_text = self.font.render('PAUSE', True, (0, 0, 0))
        text_rect = pause_text.get_rect(center=self.pause_button_rect.center)
        surface.blit(pause_text, text_rect)

        if self.paused:
            # darken screen
            overlay = pg.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT), pg.SRCALPHA)
            pg.draw.rect(overlay, (0, 0, 0, 128), (0, 0, c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
            surface.blit(overlay, (0, 0))

            # menu box
            pg.draw.rect(surface, (255, 255, 255), self.pause_menu_rect)
            pg.draw.rect(surface, (0, 0, 0), self.pause_menu_rect, 2)

            menu_title = self.font.render('PAUSED', True, (0, 0, 0))
            title_rect = menu_title.get_rect(
                center=(self.pause_menu_rect.x + c.PAUSE_MENU_WIDTH // 2, self.pause_menu_rect.y + 20))
            surface.blit(menu_title, title_rect)

            # buttons
            pg.draw.rect(surface, (0, 255, 0), self.continue_button_rect)
            pg.draw.rect(surface, (0, 0, 0), self.continue_button_rect, 2)
            continue_text = self.font.render('CONTINUE', True, (0, 0, 0))
            continue_rect = continue_text.get_rect(center=self.continue_button_rect.center)
            surface.blit(continue_text, continue_rect)

            pg.draw.rect(surface, (0, 0, 255), self.save_game_button_rect)
            pg.draw.rect(surface, (0, 0, 0), self.save_game_button_rect, 2)
            save_game_text = self.font.render('SAVE GAME', True, (255, 255, 255))
            save_game_rect = save_game_text.get_rect(center=self.save_game_button_rect.center)
            surface.blit(save_game_text, save_game_rect)

            pg.draw.rect(surface, (255, 0, 0), self.main_menu_button_rect)
            pg.draw.rect(surface, (0, 0, 0), self.main_menu_button_rect, 2)
            main_menu_text = self.font.render('MAIN MENU', True, (0, 0, 0))
            main_menu_rect = main_menu_text.get_rect(center=self.main_menu_button_rect.center)
            surface.blit(main_menu_text, main_menu_rect)

            pg.draw.rect(surface, (0, 0, 255), self.restart_button_rect)
            pg.draw.rect(surface, (0, 0, 0), self.restart_button_rect, 2)
            restart_text = self.font.render('RESTART', True, (255, 255, 255))
            restart_rect = restart_text.get_rect(center=self.restart_button_rect.center)
            surface.blit(restart_text, restart_rect)

            pg.draw.rect(surface, (128, 0, 128), self.suicide_button_rect)
            pg.draw.rect(surface, (0, 0, 0), self.suicide_button_rect, 2)
            suicide_text = self.font.render('SUICIDE', True, (255, 255, 255))
            suicide_rect = suicide_text.get_rect(center=self.suicide_button_rect.center)
            surface.blit(suicide_text, suicide_rect)

        if self.show_save_slots:
            self.draw_save_slots(surface)

    def restart_game(self):
        # reset everything
        self.game_info[c.SCORE] = 0
        self.game_info[c.COIN_TOTAL] = 0
        self.persist[c.LIVES] = 3
        self.game_info[c.CAMERA_START_X] = 0
        self.last_checkpoint = 0

        if c.EXPERIENCE in self.persist:
            del self.persist[c.EXPERIENCE]
        if 'mario_level' in self.persist:
            del self.persist['mario_level']
        if 'mario_exp_to_next' in self.persist:
            del self.persist['mario_exp_to_next']

        self.persist['full_reset_buff_system'] = True

        self.enemy_spawner.reset()
        self.enemy_spawner.set_spawn_enabled(True)

        if os.path.exists('save_slot/save_game.dat'):
            os.remove('save_slot/save_game.dat')

        self.next = c.LOAD_SCREEN
        self.done = True

    def perform_suicide(self):
        # for testing or if you're stuck lol
        if not self.mario.invincible:
            if not self.mario.big:
                self.mario.start_death_jump(self.game_info)
                self.state = c.FROZEN
                self.game_info[c.MARIO_DEAD] = True
            elif self.mario.big:
                setup.SFX['pipe'].play()
                self.mario.fire = False
                self.mario.y_vel = -1
                self.mario.state = c.BIG_TO_SMALL
                self.convert_fireflowers_to_mushrooms()

        if self.paused:
            self.toggle_pause()

    def save_game(self, slot_number=1):
        # figure out if we're mid-flagpole animation
        flagpole_related_states = [c.FLAGPOLE, c.BOTTOM_OF_POLE, c.END_OF_LEVEL_FALL, c.WALKING_TO_CASTLE]
        is_in_flagpole_sequence = (self.mario.state in flagpole_related_states or
                                   self.mario.in_castle or
                                   self.state == c.IN_CASTLE or
                                   self.state == c.FLAG_AND_FIREWORKS)

        if is_in_flagpole_sequence:
            # cant save mid-flagpole, put them back at checkpoint
            if self.last_checkpoint > 0:
                checkpoint_pos = self.checkpoint_positions[self.last_checkpoint]
                mario_pos = (checkpoint_pos[0] + 60, c.GROUND_HEIGHT - 66)
                camera_x = checkpoint_pos[0] - 440
            else:
                mario_pos = (110, c.GROUND_HEIGHT - 66)
                camera_x = 0

            mario_state = c.STAND
            mario_x_vel = 0
            mario_y_vel = 0
            level_state = c.NOT_FROZEN
            overhead_state = c.LEVEL
            flag_state = c.TOP_OF_POLE
            mario_in_castle = False
            mario_in_transition_state = False
            mario_flag_pole_timer = 0
            mario_flag_pole_right = 0
        else:
            mario_pos = (self.mario.rect.x, self.mario.rect.y)
            mario_state = self.mario.state
            level_state = self.state
            overhead_state = self.overhead_info_display.state
            flag_state = self.flag.state if hasattr(self, 'flag') else c.TOP_OF_POLE
            mario_in_castle = self.mario.in_castle
            mario_in_transition_state = self.mario.in_transition_state
            mario_flag_pole_timer = self.mario.flag_pole_timer
            mario_flag_pole_right = self.mario.flag_pole_right
            camera_x = self.game_info[c.CAMERA_START_X]

            if self.mario.dead:
                mario_x_vel = 0
                mario_y_vel = 0
            else:
                mario_x_vel = self.mario.x_vel
                mario_y_vel = self.mario.y_vel

        save_data = {
            'game_info': self.game_info,
            'mario_pos': mario_pos,
            'mario_state': mario_state,
            'mario_big': self.mario.big,
            'mario_dead': False if is_in_flagpole_sequence else self.mario.dead,
            'mario_facing_right': True if is_in_flagpole_sequence else self.mario.facing_right,
            'mario_x_vel': mario_x_vel,
            'mario_y_vel': mario_y_vel,
            'mario_frame_index': 0 if is_in_flagpole_sequence else self.mario.frame_index,
            'mario_invincible': False if is_in_flagpole_sequence else self.mario.invincible,
            'mario_fire': self.mario.fire,
            'mario_invincible_start_timer': 0 if is_in_flagpole_sequence else self.mario.invincible_start_timer,
            'mario_fire_transition_timer': 0 if is_in_flagpole_sequence else self.mario.fire_transition_timer,
            'mario_transition_timer': 0 if is_in_flagpole_sequence else self.mario.transition_timer,
            'mario_hurt_invisible_timer': 0 if is_in_flagpole_sequence else self.mario.hurt_invisible_timer,
            'mario_hurt_invisible_timer2': 0 if is_in_flagpole_sequence else self.mario.hurt_invisible_timer2,
            'mario_flag_pole_timer': mario_flag_pole_timer,
            'mario_invincible_animation_timer': 0 if is_in_flagpole_sequence else self.mario.invincible_animation_timer,
            'mario_walking_timer': 0 if is_in_flagpole_sequence else self.mario.walking_timer,
            'mario_flag_pole_right': mario_flag_pole_right,
            'mario_in_transition_state': mario_in_transition_state,
            'mario_in_castle': mario_in_castle,
            'camera_start_x': camera_x,
            'level_state': level_state,
            'current_time': self.current_time,
            'last_checkpoint': self.last_checkpoint,
            'overhead_state': overhead_state,
            'flag_state': flag_state,
            'reset_from_flagpole': is_in_flagpole_sequence,
            'mario_level': self.mario.level,
            'mario_experience': self.mario.experience,
            'mario_exp_to_next_level': self.mario.exp_to_next_level,
            'buff_system_state': self.buff_system.get_state()
        }
        with open(f'save_slot/save_slot_{slot_number}.dat', 'wb') as f:
            pickle.dump(save_data, f)

    def draw_save_slots(self, surface):
        overlay = pg.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT), pg.SRCALPHA)
        pg.draw.rect(overlay, (0, 0, 0, 128), (0, 0, c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
        surface.blit(overlay, (0, 0))

        menu_rect = pg.Rect(150, 150, 500, 300)
        pg.draw.rect(surface, (255, 255, 255), menu_rect)
        pg.draw.rect(surface, (0, 0, 0), menu_rect, 2)

        font = pg.font.Font(setup.FONTS['Fixedsys500c'], 24)
        title_text = font.render('SELECT SAVE SLOT', True, (0, 0, 0))
        title_rect = title_text.get_rect(center=(menu_rect.centerx, menu_rect.y + 30))
        surface.blit(title_text, title_rect)

        for i in range(3):
            slot_rect = pg.Rect(menu_rect.x + 50, menu_rect.y + 80 + i * 70, 400, 50)
            pg.draw.rect(surface, (0, 200, 0), slot_rect)
            pg.draw.rect(surface, (0, 0, 0), slot_rect, 2)

            save_file = f'save_slot/save_slot_{i + 1}.dat'
            if os.path.exists(save_file):
                try:
                    with open(save_file, 'rb') as f:
                        save_data = pickle.load(f)
                    slot_text = font.render(f'Slot {i + 1}: Level 1 - Score: {save_data["game_info"][c.SCORE]}', True,
                                            (0, 0, 0))
                except:
                    slot_text = font.render(f'Slot {i + 1}: Corrupted Save', True, (0, 0, 0))
            else:
                slot_text = font.render(f'Slot {i + 1}: Empty', True, (0, 0, 0))

            slot_text_rect = slot_text.get_rect(center=slot_rect.center)
            surface.blit(slot_text, slot_text_rect)

        back_rect = pg.Rect(menu_rect.x + 150, menu_rect.y + 260, 200, 40)
        pg.draw.rect(surface, (255, 0, 0), back_rect)
        pg.draw.rect(surface, (0, 0, 0), back_rect, 2)
        back_text = font.render('BACK', True, (255, 255, 255))
        back_text_rect = back_text.get_rect(center=back_rect.center)
        surface.blit(back_text, back_text_rect)

    def handle_save_slot_click(self, mouse_pos):
        back_rect = pg.Rect(300, 410, 200, 40)
        if back_rect.collidepoint(mouse_pos):
            self.show_save_slots = False
            return

        for i in range(3):
            slot_rect = pg.Rect(200, 230 + i * 70, 400, 50)
            if slot_rect.collidepoint(mouse_pos):
                self.save_game(i + 1)
                self.show_save_slots = False
                break

    def load_game(self, save_data):
        self.game_info = save_data['game_info']
        self.persist = self.game_info
        self.mario.rect.x, self.mario.rect.y = save_data['mario_pos']
        self.mario.big = save_data['mario_big']
        self.mario.dead = save_data['mario_dead']
        self.mario.facing_right = save_data['mario_facing_right']
        self.mario.invincible = save_data['mario_invincible']
        self.mario.fire = save_data['mario_fire']

        self.mario.level = save_data.get('mario_level', 1)
        self.mario.experience = save_data.get('mario_experience', 0)
        self.mario.exp_to_next_level = save_data.get('mario_exp_to_next_level', 100)

        # prevent dupe levelup popups
        self.previous_level = self.mario.level

        buff_state = save_data.get('buff_system_state', None)
        if buff_state:
            self.buff_system.set_state(buff_state)

        self.game_info[c.CAMERA_START_X] = save_data['camera_start_x']
        self.state = save_data['level_state']
        self.current_time = save_data['current_time']
        self.viewport.x = self.game_info[c.CAMERA_START_X]
        self.last_checkpoint = save_data.get('last_checkpoint', 0)

        self.enemy_spawner.reset()
        self.enemy_spawner.set_spawn_enabled(True)

        self.mario.current_time = self.current_time
        self.mario.invincible_start_timer = save_data.get('mario_invincible_start_timer', 0)
        self.mario.fire_transition_timer = save_data.get('mario_fire_transition_timer', 0)
        self.mario.transition_timer = save_data.get('mario_transition_timer', 0)
        self.mario.hurt_invisible_timer = save_data.get('mario_hurt_invisible_timer', 0)
        self.mario.hurt_invisible_timer2 = save_data.get('mario_hurt_invisible_timer2', 0)
        self.mario.flag_pole_timer = save_data.get('mario_flag_pole_timer', 0)
        self.mario.invincible_animation_timer = save_data.get('mario_invincible_animation_timer', 0)
        self.mario.walking_timer = save_data.get('mario_walking_timer', 0)

        self.mario.flag_pole_right = save_data.get('mario_flag_pole_right', 0)
        self.mario.in_transition_state = save_data.get('mario_in_transition_state', False)
        self.mario.in_castle = save_data.get('mario_in_castle', False)

        if self.mario.dead:
            self.mario.start_death_jump(self.game_info)
        else:
            self.mario.state = save_data['mario_state']

        self.mario.x_vel = save_data['mario_x_vel']
        self.mario.y_vel = save_data['mario_y_vel']
        self.mario.frame_index = save_data['mario_frame_index']

        if 'overhead_state' in save_data:
            self.overhead_info_display.state = save_data['overhead_state']

        self.mario.check_for_special_state()
        self.mario.animation()
        self.mario.adjust_rect()
        self.mario.mask = pg.mask.from_surface(self.mario.image)