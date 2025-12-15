import pygame as pg
import random
from .. import constants as c
from .. import setup
from .. import config


class BuffSystem:
    BUFF_TYPES = config.BUFF_TYPES

    def __init__(self):
        self.active_buffs = {}
        self.buff_levels = {}
        self.pending_selections = 0
        self.selection_active = False  # For pausing game
        self.current_options = []
        self.selected_index = 0

        self.speed_multiplier = 1.0
        self.jump_multiplier = 1.0
        self.exp_multiplier = 1.0
        self.fire_rate_bonus = 0  # divide 20% interval per bonus
        self.damage_resist_level = 0

        self.has_tracking_fireball = False
        self.has_parabolic_particle = False

        self.tracking_speed_bonus = 0
        self.tracking_explosion_bonus = 0
        self.tracking_cooldown_bonus = 0
        self.tracking_count_bonus = 0

        self.parabolic_count_bonus = 0
        self.parabolic_cooldown_bonus = 0
        self.parabolic_speed_bonus = 0
        self.parabolic_spread_level = 0

        # UI
        self.font = None
        self.small_font = None
        self.selection_timer = 0

    def get_state(self):
        return {
            'active_buffs': self.active_buffs.copy(),
            'buff_levels': self.buff_levels.copy(),
            'speed_multiplier': self.speed_multiplier,
            'jump_multiplier': self.jump_multiplier,
            'exp_multiplier': self.exp_multiplier,
            'fire_rate_bonus': self.fire_rate_bonus,
            'damage_resist_level': self.damage_resist_level,
            'has_tracking_fireball': self.has_tracking_fireball,
            'has_parabolic_particle': self.has_parabolic_particle,
            'tracking_speed_bonus': self.tracking_speed_bonus,
            'tracking_explosion_bonus': self.tracking_explosion_bonus,
            'tracking_cooldown_bonus': self.tracking_cooldown_bonus,
            'tracking_count_bonus': self.tracking_count_bonus,
            'parabolic_count_bonus': self.parabolic_count_bonus,
            'parabolic_cooldown_bonus': self.parabolic_cooldown_bonus,
            'parabolic_speed_bonus': self.parabolic_speed_bonus,
            'parabolic_spread_level': self.parabolic_spread_level
        }

    def set_state(self, state):
        if state is None:
            return
        self.active_buffs = state.get('active_buffs', {}).copy()
        self.buff_levels = state.get('buff_levels', {}).copy()
        self.speed_multiplier = state.get('speed_multiplier', 1.0)
        self.jump_multiplier = state.get('jump_multiplier', 1.0)
        self.exp_multiplier = state.get('exp_multiplier', 1.0)
        self.fire_rate_bonus = state.get('fire_rate_bonus', 0)
        self.damage_resist_level = state.get('damage_resist_level', 0)
        self.has_tracking_fireball = state.get('has_tracking_fireball', False)
        self.has_parabolic_particle = state.get('has_parabolic_particle', False)
        self.tracking_speed_bonus = state.get('tracking_speed_bonus', 0)
        self.tracking_explosion_bonus = state.get('tracking_explosion_bonus', 0)
        self.tracking_cooldown_bonus = state.get('tracking_cooldown_bonus', 0)
        self.tracking_count_bonus = state.get('tracking_count_bonus', 0)
        self.parabolic_count_bonus = state.get('parabolic_count_bonus', 0)
        self.parabolic_cooldown_bonus = state.get('parabolic_cooldown_bonus', 0)
        self.parabolic_speed_bonus = state.get('parabolic_speed_bonus', 0)
        self.parabolic_spread_level = state.get('parabolic_spread_level', 0)

        # Reset selection states
        self.pending_selections = 0
        self.selection_active = False
        self.current_options = []
        self.selected_index = 0

    def init_fonts(self):
        """get Mario game font"""
        if self.font is None:
            self.font = pg.font.Font(setup.FONTS['Fixedsys500c'], 28)
            self.small_font = pg.font.Font(setup.FONTS['Fixedsys500c'], 18)

    def trigger_level_up(self):
        self.pending_selections += 1
        if not self.selection_active:
            self.start_selection()

    def start_selection(self):
        if self.pending_selections <= 0:
            return
        self.selection_active = True
        self.selected_index = 0
        self.generate_options()
        self.selection_timer = pg.time.get_ticks()

    def generate_options(self):
        available_buffs = list(self.BUFF_TYPES.keys())

        #calculate weights
        weights = []
        for buff_id in available_buffs:
            buff = self.BUFF_TYPES[buff_id]
            buff_type = buff['type']

            weight = 1.0

            if buff_type == 'weapon':
                if buff_id == 'tracking_fireball' and self.has_tracking_fireball:
                    weight = 0
                elif buff_id == 'parabolic_particle' and self.has_parabolic_particle:
                    weight = 0
                else:
                    weight = 2.0
            elif buff_type == 'weapon_upgrade':
                required_weapon = buff.get('weapon', '')
                if required_weapon == 'tracking_fireball' and not self.has_tracking_fireball:
                    weight = 0
                elif required_weapon == 'parabolic_particle' and not self.has_parabolic_particle:
                    weight = 0
                else:
                    weight = 1.5

            weights.append(weight)

        self.current_options = []
        available = list(zip(available_buffs, weights))

        for _ in range(3):
            if not available:
                break

            total_weight = sum(w for _, w in available)
            if total_weight == 0:
                break

            r = random.random() * total_weight
            cumulative = 0
            for i, (buff_id, weight) in enumerate(available):
                cumulative += weight
                if r <= cumulative:
                    self.current_options.append(buff_id)
                    if self.BUFF_TYPES[buff_id]['type'] == 'weapon':
                        available.pop(i)
                    break

        # at least 3 options
        while len(self.current_options) < 3:
            stat_buffs = [b for b in self.BUFF_TYPES.keys()
                          if self.BUFF_TYPES[b]['type'] == 'stat']
            self.current_options.append(random.choice(stat_buffs))

    def handle_input(self, keys, event=None):
        if not self.selection_active:
            return None

        if event:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_LEFT or event.key == pg.K_a:
                    self.selected_index = (self.selected_index - 1) % len(self.current_options)
                elif event.key == pg.K_RIGHT or event.key == pg.K_d:
                    self.selected_index = (self.selected_index + 1) % len(self.current_options)
                elif event.key == pg.K_RETURN or event.key == pg.K_SPACE:
                    return self.select_buff(self.current_options[self.selected_index])
            elif event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = pg.mouse.get_pos()
                    card_width = config.CARD_WIDTH
                    card_height = config.CARD_HEIGHT
                    start_x = (c.SCREEN_WIDTH - (card_width * 3 + 40)) // 2
                    card_y = (c.SCREEN_HEIGHT - card_height) // 2

                    for i in range(len(self.current_options)):
                        card_x = start_x + i * (card_width + 20)
                        card_rect = pg.Rect(card_x, card_y, card_width, card_height)
                        if card_rect.collidepoint(mouse_pos):
                            return self.select_buff(self.current_options[i])

        return None

    def select_buff(self, buff_id):
        buff = self.BUFF_TYPES[buff_id]

        if buff['type'] == 'weapon':
            if buff_id == 'tracking_fireball':
                self.has_tracking_fireball = True
            elif buff_id == 'parabolic_particle':
                self.has_parabolic_particle = True
        elif buff['type'] == 'weapon_upgrade':
            if 'effect' in buff:
                effect = buff['effect']
                if 'tracking_speed' in effect:
                    self.tracking_speed_bonus += 1
                if 'explosion_radius' in effect:
                    self.tracking_explosion_bonus += 1
                if 'tracking_cooldown' in effect:
                    self.tracking_cooldown_bonus += 1
                if 'tracking_count' in effect:
                    self.tracking_count_bonus += effect['tracking_count']
                if 'parabolic_count' in effect:
                    self.parabolic_count_bonus += effect['parabolic_count']
                if 'parabolic_cooldown' in effect:
                    self.parabolic_cooldown_bonus += 1
                if 'parabolic_speed' in effect:
                    self.parabolic_speed_bonus += 1
                if 'parabolic_spread' in effect:
                    self.parabolic_spread_level += effect['parabolic_spread']
        else:
            if 'effect' in buff:
                effect = buff['effect']
                if 'speed_multiplier' in effect:
                    self.speed_multiplier += effect['speed_multiplier']
                if 'jump_multiplier' in effect:
                    self.jump_multiplier += effect['jump_multiplier']
                if 'exp_multiplier' in effect:
                    self.exp_multiplier += effect['exp_multiplier']
                if 'fire_rate_multiplier' in effect:
                    self.fire_rate_bonus += 1
                if 'damage_resist' in effect:
                    self.damage_resist_level += effect['damage_resist']
                if 'lives' in effect:
                    pass

        if buff_id not in self.buff_levels:
            self.buff_levels[buff_id] = 0
        self.buff_levels[buff_id] += 1

        self.pending_selections -= 1
        self.selection_active = False

        if self.pending_selections > 0:
            self.start_selection()

        return buff_id

    def draw(self, surface):
        if not self.selection_active:
            return

        self.init_fonts()

        # gray background
        overlay = pg.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        title = self.font.render('LEVEL UP! Choose a Buff', True, (255, 215, 0))
        title_rect = title.get_rect(center=(c.SCREEN_WIDTH // 2, 80))
        surface.blit(title, title_rect)

        card_width = 180
        card_height = 200
        start_x = (c.SCREEN_WIDTH - (card_width * 3 + 40)) // 2
        card_y = (c.SCREEN_HEIGHT - card_height) // 2

        # draw cards
        for i, buff_id in enumerate(self.current_options):
            buff = self.BUFF_TYPES[buff_id]
            card_x = start_x + i * (card_width + 20)

            is_selected = (i == self.selected_index)
            if is_selected:
                glow_rect = pg.Rect(card_x - 4, card_y - 4, card_width + 8, card_height + 8)
                pg.draw.rect(surface, (255, 255, 100), glow_rect, border_radius=12)

            card_rect = pg.Rect(card_x, card_y, card_width, card_height)
            pg.draw.rect(surface, (40, 40, 60), card_rect, border_radius=10)
            pg.draw.rect(surface, buff['color'], card_rect, 3, border_radius=10)

            icon_rect = pg.Rect(card_x + 40, card_y + 20, 100, 80)
            pg.draw.rect(surface, buff['icon_color'], icon_rect, border_radius=8)

            icon_symbol = self.get_icon_symbol(buff_id)
            icon_text = self.font.render(icon_symbol, True, (255, 255, 255))
            icon_text_rect = icon_text.get_rect(center=icon_rect.center)
            surface.blit(icon_text, icon_text_rect)

            name_text = self.small_font.render(buff['name'], True, (255, 255, 255))
            name_rect = name_text.get_rect(center=(card_x + card_width // 2, card_y + 120))
            surface.blit(name_text, name_rect)

            desc_lines = self.wrap_text(buff['description'], self.small_font, card_width - 20)
            for j, line in enumerate(desc_lines):
                desc_text = self.small_font.render(line, True, (200, 200, 200))
                desc_rect = desc_text.get_rect(center=(card_x + card_width // 2, card_y + 145 + j * 20))
                surface.blit(desc_text, desc_rect)

            if buff_id in self.buff_levels and self.buff_levels[buff_id] > 0:
                level_text = self.small_font.render(f'Lv.{self.buff_levels[buff_id]}', True, (255, 215, 0))
                level_rect = level_text.get_rect(topright=(card_x + card_width - 10, card_y + 10))
                surface.blit(level_text, level_rect)

        hint_text = self.small_font.render('A/D or Arrow Keys to select, Enter/Space to confirm', True, (150, 150, 150))
        hint_rect = hint_text.get_rect(center=(c.SCREEN_WIDTH // 2, c.SCREEN_HEIGHT - 50))
        surface.blit(hint_text, hint_rect)

    def get_icon_symbol(self, buff_id):
        return config.BUFF_ICONS.get(buff_id, '?')

    def wrap_text(self, text, font, max_width):
        words = text.split(' ')
        lines = []
        current_line = []

        for word in words:
            current_line.append(word)
            test_line = ' '.join(current_line)
            if font.size(test_line)[0] > max_width:
                if len(current_line) > 1:
                    current_line.pop()
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(test_line)
                    current_line = []

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    def get_correct_speed(self, base_speed):
        return base_speed * self.speed_multiplier

    def get_correct_jump(self, base_jump):
        return base_jump * self.jump_multiplier

    def get_correct_exp(self, base_exp):
        return int(base_exp * self.exp_multiplier)

    def get_correct_fire_rate(self, base_interval):
        multiplier = 1.0 - (self.fire_rate_bonus * 0.2)
        if multiplier < 0.2:  # limit
            multiplier = 0.2
        return int(base_interval * multiplier)


    def get_tracking_speed(self, base_speed=config.BASE_TRACKING_FIREBALL_SPEED):
        multiplier = 1.0 + (self.tracking_speed_bonus * 0.25)
        return base_speed * multiplier

    def get_tracking_explosion_radius(self, base_radius=config.BASE_TRACKING_FIREBALL_EXPLOSION_RADIUS):
        multiplier = 1.0 + (self.tracking_explosion_bonus * 0.25)
        return int(base_radius * multiplier)

    def get_tracking_cooldown(self, base_cooldown=config.BASE_TRACKING_FIREBALL_COOLDOWN):
        multiplier = 1.0 - (self.tracking_cooldown_bonus * 0.15)
        if multiplier < 0.3:  # limit
            multiplier = 0.3
        return int(base_cooldown * multiplier)

    def get_tracking_count(self):
        return 1 + self.tracking_count_bonus


    def get_parabolic_count(self):
        return config.BASE_PARABOLIC_PARTICLE_COUNT + self.parabolic_count_bonus

    def get_parabolic_cooldown(self, base_cooldown=config.BASE_PARABOLIC_PARTICLE_COOLDOWN):
        multiplier = 1.0 - (self.parabolic_cooldown_bonus * 0.2)
        if multiplier < 0.3:  # limit
            multiplier = 0.3
        return int(base_cooldown * multiplier)

    def get_parabolic_speed_multiplier(self):
        return 1.0 + (self.parabolic_speed_bonus * 0.3)

    def get_parabolic_spread_angles(self):
        count = self.get_parabolic_count()
        spread_level = self.parabolic_spread_level

        angles = []
        if count == 2:
            if spread_level == 0:
                angles = ['left_up', 'right_up']
            else:
                angles = ['left_wide', 'right_wide']
        elif count == 3:
            if spread_level == 0:
                angles = ['left_up', 'up', 'right_up']
            else:
                angles = ['left_wide', 'up', 'right_wide']
        elif count == 4:
            if spread_level == 0:
                angles = ['left_up', 'left_up2', 'right_up', 'right_up2']
            else:
                angles = ['left_wide', 'left_up', 'right_up', 'right_wide']
        elif count >= 5:
            if spread_level == 0:
                angles = ['left_up', 'left_up2', 'up', 'right_up', 'right_up2']
            else:
                angles = ['left_wide', 'left_up', 'up', 'right_up', 'right_wide']

            for i in range(count - 5):
                angles.append(random.choice(['left_up', 'right_up', 'up']))

        return angles

    def full_reset(self):
        self.active_buffs = {}
        self.buff_levels = {}
        self.pending_selections = 0
        self.selection_active = False
        self.current_options = []

        self.speed_multiplier = 1.0
        self.jump_multiplier = 1.0
        self.exp_multiplier = 1.0
        self.fire_rate_bonus = 0
        self.damage_resist_level = 0

        self.has_tracking_fireball = False
        self.has_parabolic_particle = False

        self.tracking_speed_bonus = 0
        self.tracking_explosion_bonus = 0
        self.tracking_cooldown_bonus = 0
        self.tracking_count_bonus = 0
        self.parabolic_count_bonus = 0
        self.parabolic_cooldown_bonus = 0
        self.parabolic_speed_bonus = 0
        self.parabolic_spread_level = 0