import pygame as pg
import math
from .. import constants as c
from .. import setup
from .. import config


class Powerup(pg.sprite.Sprite):
    """Base class for all powerup_group"""

    def __init__(self, x, y):
        super(Powerup, self).__init__()

    def setup_powerup(self, x, y, name, setup_frames):
        """This separate setup function allows me to pass a different
        setup_frames method depending on what the powerup is"""
        self.sprite_sheet = setup.GFX['item_objects']
        self.frames = []
        self.frame_index = 0
        setup_frames()
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.y = y
        self.state = c.REVEAL
        self.y_vel = config.POWERUP_REVEAL_Y_VEL
        self.x_vel = 0
        self.direction = c.RIGHT
        self.box_height = y
        self.gravity = config.POWERUP_GRAVITY
        self.max_y_vel = config.POWERUP_MAX_Y_VEL
        self.animate_timer = 0
        self.name = name

    def get_image(self, x, y, width, height):
        """Get the image frames from the sprite sheet"""

        image = pg.Surface([width, height]).convert()
        rect = image.get_rect()

        image.blit(self.sprite_sheet, (0, 0), (x, y, width, height))
        image.set_colorkey(c.BLACK)

        image = pg.transform.scale(image,
                                   (int(rect.width * c.SIZE_MULTIPLIER),
                                    int(rect.height * c.SIZE_MULTIPLIER)))
        return image

    def update(self, game_info, *args):
        """Updates powerup behavior"""
        self.current_time = game_info[c.CURRENT_TIME]
        self.handle_state()

    def handle_state(self):
        pass

    def revealing(self, *args):
        """Action when powerup leaves the coin box or brick"""
        self.rect.y += self.y_vel

        if self.rect.bottom <= self.box_height:
            self.rect.bottom = self.box_height
            self.y_vel = 0
            self.state = c.SLIDE

    def sliding(self):
        """Action for when powerup slides along the ground"""
        if self.direction == c.RIGHT:
            self.x_vel = config.POWERUP_SLIDE_X_VEL
        else:
            self.x_vel = -config.POWERUP_SLIDE_X_VEL

    def falling(self):
        """When powerups fall of a ledge"""
        if self.y_vel < self.max_y_vel:
            self.y_vel += self.gravity


class Mushroom(Powerup):
    """In this version,mushroom can only provide exp"""

    def __init__(self, x, y, name='mushroom'):
        super(Mushroom, self).__init__(x, y)
        self.setup_powerup(x, y, name, self.setup_frames)

    def setup_frames(self):
        """Sets up frame list"""
        self.frames.append(self.get_image(0, 0, 16, 16))

    def handle_state(self):
        """Handles behavior based on state"""
        if self.state == c.REVEAL:
            self.revealing()
        elif self.state == c.SLIDE:
            self.sliding()
        elif self.state == c.FALL:
            self.falling()


class LifeMushroom(Mushroom):
    """1up mushroom"""

    def __init__(self, x, y, name='1up_mushroom'):
        super(LifeMushroom, self).__init__(x, y)
        self.setup_powerup(x, y, name, self.setup_frames)

    def setup_frames(self):
        self.frames.append(self.get_image(16, 0, 16, 16))


class FireFlower(Powerup):
    """Powerup that allows Mario to throw fire balls"""

    def __init__(self, x, y, name=c.FIREFLOWER):
        super(FireFlower, self).__init__(x, y)
        self.setup_powerup(x, y, name, self.setup_frames)

    def setup_frames(self):
        """Sets up frame list"""
        self.frames.append(
            self.get_image(0, 32, 16, 16))
        self.frames.append(
            self.get_image(16, 32, 16, 16))
        self.frames.append(
            self.get_image(32, 32, 16, 16))
        self.frames.append(
            self.get_image(48, 32, 16, 16))

    def handle_state(self):
        """Handle behavior based on state"""
        if self.state == c.REVEAL:
            self.revealing()
        elif self.state == c.RESTING:
            self.resting()

    def revealing(self):
        """Animation of flower coming out of box"""
        self.rect.y += self.y_vel

        if self.rect.bottom <= self.box_height:
            self.rect.bottom = self.box_height
            self.state = c.RESTING

        self.animation()

    def resting(self):
        """Fire Flower staying still on opened box"""
        self.animation()

    def animation(self):
        """Method to make the Fire Flower blink"""
        if (self.current_time - self.animate_timer) > config.FIRE_FLOWER_ANIMATION_TIMER:
            if self.frame_index < 3:
                self.frame_index += 1
            else:
                self.frame_index = 0

            self.image = self.frames[self.frame_index]
            self.animate_timer = self.current_time


class Star(Powerup):
    """A powerup that gives mario invincibility"""

    def __init__(self, x, y, name='star'):
        super(Star, self).__init__(x, y)
        self.setup_powerup(x, y, name, self.setup_frames)
        self.animate_timer = 0
        self.rect.y += 1  # looks more centered offset one pixel
        self.gravity = config.STAR_GRAVITY

    def setup_frames(self):
        """Creating the self.frames list where the images for the animation
        are stored"""
        self.frames.append(self.get_image(1, 48, 15, 16))
        self.frames.append(self.get_image(17, 48, 15, 16))
        self.frames.append(self.get_image(33, 48, 15, 16))
        self.frames.append(self.get_image(49, 48, 15, 16))

    def handle_state(self):
        """Handles behavior based on state"""
        if self.state == c.REVEAL:
            self.revealing()
        elif self.state == c.BOUNCE:
            self.bouncing()

    def revealing(self):
        """When the star comes out of the box"""
        self.rect.y += self.y_vel

        if self.rect.bottom <= self.box_height:
            self.rect.bottom = self.box_height
            self.start_bounce(-2)
            self.state = c.BOUNCE

        self.animation()

    def animation(self):
        """sets image for animation"""
        if (self.current_time - self.animate_timer) > config.STAR_ANIMATION_TIMER:
            if self.frame_index < 3:
                self.frame_index += 1
            else:
                self.frame_index = 0
            self.animate_timer = self.current_time
            self.image = self.frames[self.frame_index]

    def start_bounce(self, vel=None):
        """Transitions into bouncing state"""
        if vel is None:
            vel = config.STAR_START_BOUNCE_Y_VEL
        self.y_vel = vel

    def bouncing(self):
        """Action when the star is bouncing around"""
        self.animation()

        if self.direction == c.LEFT:
            self.x_vel = -config.STAR_BOUNCE_X_VEL
        else:
            self.x_vel = config.STAR_BOUNCE_X_VEL


class AutoFireball(pg.sprite.Sprite):
    """Initial weapon, firing uniformly moving fireballs towards both sides"""

    def __init__(self, x, y, direction, name='auto_fireball'):
        super(AutoFireball, self).__init__()
        self.sprite_sheet = setup.GFX['item_objects']
        self.frames = []
        self.setup_frames()

        self.direction = direction
        # Speed is slightly slower than Mario's maximum speed
        if direction == c.RIGHT:
            self.x_vel = config.AUTO_FIREBALL_X_VEL
        else:
            self.x_vel = -config.AUTO_FIREBALL_X_VEL
        self.y_vel = 0  # Horizontal flight, no gravity

        self.frame_index = 0
        self.animation_timer = 0
        self.state = 'flying'
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.name = name

    def setup_frames(self):
        """Set up animation frames"""
        # Flight animation frames
        self.frames.append(self.get_image(96, 144, 8, 8))
        self.frames.append(self.get_image(104, 144, 8, 8))
        self.frames.append(self.get_image(96, 152, 8, 8))
        self.frames.append(self.get_image(104, 152, 8, 8))
        # Explosion animation frames
        self.frames.append(self.get_image(112, 144, 16, 16))
        self.frames.append(self.get_image(112, 160, 16, 16))
        self.frames.append(self.get_image(112, 176, 16, 16))

    def get_image(self, x, y, width, height):
        """Get image from sprite sheet"""
        image = pg.Surface([width, height]).convert()
        rect = image.get_rect()
        image.blit(self.sprite_sheet, (0, 0), (x, y, width, height))
        image.set_colorkey(c.BLACK)
        image = pg.transform.scale(image,
                                   (int(rect.width * c.SIZE_MULTIPLIER),
                                    int(rect.height * c.SIZE_MULTIPLIER)))
        return image

    def update(self, game_info, viewport):
        """Update fireball state"""
        self.current_time = game_info[c.CURRENT_TIME]
        self.handle_state()
        self.check_if_off_screen(viewport)

    def handle_state(self):
        """Handle behavior based on state"""
        if self.state == 'flying':
            self.flying()
        elif self.state == 'exploding':
            self.exploding()

    def flying(self):
        self.rect.x += self.x_vel

        if (self.current_time - self.animation_timer) > config.AUTO_FIREBALL_FLYING_ANIMATION_TIMER:
            if self.frame_index < 3:
                self.frame_index += 1
            else:
                self.frame_index = 0
            self.animation_timer = self.current_time
            self.image = self.frames[self.frame_index]

    def exploding(self):
        """Exploding state"""
        if (self.current_time - self.animation_timer) > config.AUTO_FIREBALL_EXPLODING_ANIMATION_TIMER:
            if self.frame_index < 6:
                self.frame_index += 1
                self.image = self.frames[self.frame_index]
                self.animation_timer = self.current_time
            else:
                self.kill()

    def explode(self):
        """Trigger explosion"""
        self.state = 'exploding'
        self.frame_index = 4
        self.x_vel = 0
        centerx = self.rect.centerx
        centery = self.rect.centery
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = centerx
        self.rect.centery = centery
        self.animation_timer = self.current_time

    def check_if_off_screen(self, viewport):
        """Check if out of screen"""
        if self.rect.right < viewport.x - config.AUTO_FIREBALL_OFF_SCREEN_THRESHOLD or self.rect.left > viewport.right + config.AUTO_FIREBALL_OFF_SCREEN_THRESHOLD:
            self.kill()
        elif self.rect.top > viewport.bottom + config.AUTO_FIREBALL_OFF_SCREEN_THRESHOLD:
            self.kill()


class TrackingFireball(pg.sprite.Sprite):
    """A large fireball flying towards the nearest enemy directly"""

    def __init__(self, x, y, name='tracking_fireball', speed=4, explosion_radius=60):
        super(TrackingFireball, self).__init__()
        self.sprite_sheet = setup.GFX['item_objects']
        self.frames = []
        self.explosion_frames = []

        self.explosion_scale = explosion_radius / 60.0
        self.setup_frames()

        self.x_vel = 0
        self.y_vel = 0
        self.speed = speed
        self.target = None

        self.frame_index = 0
        self.animation_timer = 0
        self.state = 'tracking'
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.name = name

        self.explosion_radius = explosion_radius

    def setup_frames(self):
        # use star frames for tracking fireballs
        self.frames.append(self.get_image(1, 48, 15, 16))
        self.frames.append(self.get_image(17, 48, 15, 16))
        self.frames.append(self.get_image(33, 48, 15, 16))
        self.frames.append(self.get_image(49, 48, 15, 16))
        # Explosion animation frames
        base_scale = 2.5
        actual_scale = base_scale * self.explosion_scale
        self.explosion_frames.append(self.get_explosion_image(112, 144, 16, 16, actual_scale))
        self.explosion_frames.append(self.get_explosion_image(112, 160, 16, 16, actual_scale))
        self.explosion_frames.append(self.get_explosion_image(112, 176, 16, 16, actual_scale))

    def get_image(self, x, y, width, height):
        image = pg.Surface([width, height]).convert()
        rect = image.get_rect()
        image.blit(self.sprite_sheet, (0, 0), (x, y, width, height))
        image.set_colorkey(c.BLACK)
        image = pg.transform.scale(image,
                                   (int(rect.width * c.SIZE_MULTIPLIER),
                                    int(rect.height * c.SIZE_MULTIPLIER)))
        return image

    def get_explosion_image(self, x, y, width, height, scale_factor):
        image = pg.Surface([width, height]).convert()
        rect = image.get_rect()
        image.blit(self.sprite_sheet, (0, 0), (x, y, width, height))
        image.set_colorkey(c.BLACK)
        image = pg.transform.scale(image,
                                   (int(rect.width * c.SIZE_MULTIPLIER * scale_factor),
                                    int(rect.height * c.SIZE_MULTIPLIER * scale_factor)))
        return image

    def update(self, game_info, viewport, enemy_group=None):
        """Update tracking fireball state"""
        self.current_time = game_info[c.CURRENT_TIME]
        self.viewport = viewport

        if enemy_group and self.state == 'tracking':
            self.find_target(enemy_group)

        self.handle_state()
        self.check_if_off_screen(viewport)

    def find_target(self, enemy_group):
        """Find nearest enemy as target"""
        if not enemy_group:
            return

        # Search range limit
        search_range = config.TRACKING_FIREBALL_SEARCH_RANGE
        my_x = self.rect.centerx
        my_y = self.rect.centery

        min_dist_sq = float('inf')
        closest_enemy = None

        for enemy in enemy_group:
            if not hasattr(enemy, 'rect'):
                continue

            dx = enemy.rect.centerx - my_x
            if abs(dx) > search_range:
                continue

            dy = enemy.rect.centery - my_y

            if abs(dy) > search_range:
                continue

            dist_sq = dx * dx + dy * dy
            if dist_sq < min_dist_sq:
                min_dist_sq = dist_sq
                closest_enemy = enemy

        self.target = closest_enemy

    def handle_state(self):
        """Handle behavior based on state"""
        if self.state == 'tracking':
            self.tracking()
        elif self.state == 'exploding':
            self.exploding()

    def tracking(self):
        if self.target and hasattr(self.target, 'rect'):
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            dist = math.sqrt(dx * dx + dy * dy)

            if dist > 0:
                self.x_vel = (dx / dist) * self.speed
                self.y_vel = (dy / dist) * self.speed

        self.rect.x += self.x_vel
        self.rect.y += self.y_vel

        # Animation
        if (self.current_time - self.animation_timer) > config.TRACKING_FIREBALL_ANIMATION_TIMER:
            if self.frame_index < 3:
                self.frame_index += 1
            else:
                self.frame_index = 0
            self.animation_timer = self.current_time
            self.image = self.frames[self.frame_index]

    def exploding(self):
        """Exploding state"""
        if (self.current_time - self.animation_timer) > config.TRACKING_FIREBALL_EXPLODING_ANIMATION_TIMER:
            if self.frame_index < 2:
                self.frame_index += 1
                self.image = self.explosion_frames[self.frame_index]
                self.animation_timer = self.current_time
            else:
                self.kill()

    def explode(self):
        """Trigger explosion"""
        self.state = 'exploding'
        self.frame_index = 0
        self.x_vel = 0
        self.y_vel = 0
        centerx = self.rect.centerx
        centery = self.rect.centery
        self.image = self.explosion_frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = centerx
        self.rect.centery = centery
        self.animation_timer = self.current_time

    def get_explosion_rect(self):
        """Get explosion range rectangle"""
        return pg.Rect(
            self.rect.centerx - self.explosion_radius,
            self.rect.centery - self.explosion_radius,
            self.explosion_radius * 2,
            self.explosion_radius * 2
        )

    def check_if_off_screen(self, viewport):
        """Check if too far out of screen"""
        if self.rect.right < viewport.x - 200 or self.rect.left > viewport.right + 200:
            self.kill()
        elif self.rect.top > viewport.bottom + 200 or self.rect.bottom < viewport.y - 200:
            self.kill()


class ParabolicParticle(pg.sprite.Sprite):
    # Various launch angle configurations
    DIRECTION_CONFIG = {
        'left_up': {'x_vel': -4, 'y_vel': -8},
        'right_up': {'x_vel': 4, 'y_vel': -8},
        'up': {'x_vel': 0, 'y_vel': -10},
        'left_up2': {'x_vel': -2, 'y_vel': -9},
        'right_up2': {'x_vel': 2, 'y_vel': -9},
        'left_wide': {'x_vel': -6, 'y_vel': -6},
        'right_wide': {'x_vel': 6, 'y_vel': -6},
    }

    def __init__(self, x, y, direction, name='parabolic_particle', speed_multiplier=1.0):
        super(ParabolicParticle, self).__init__()
        self.sprite_sheet = setup.GFX['item_objects']
        self.frames = []
        self.setup_frames()

        self.direction = direction
        self.speed_multiplier = speed_multiplier

        # Get initial velocity based on direction config
        config = self.DIRECTION_CONFIG.get(direction, self.DIRECTION_CONFIG['right_up'])
        self.x_vel = config['x_vel'] * speed_multiplier
        self.y_vel = config['y_vel'] * speed_multiplier

        self.gravity = 0.35  # Gravity acceleration

        self.frame_index = 0
        self.animation_timer = 0
        self.state = 'flying'
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.name = name

    def setup_frames(self):
        """Set up animation frames - use small fireballs as particles"""
        # Use flower frames as particles with smaller size
        self.frames.append(self.get_image(0, 32, 16, 16, 0.6))
        self.frames.append(self.get_image(16, 32, 16, 16, 0.6))
        self.frames.append(self.get_image(32, 32, 16, 16, 0.6))
        self.frames.append(self.get_image(48, 32, 16, 16, 0.6))

    def get_image(self, x, y, width, height, scale=1.0):
        """Get image from sprite sheet"""
        image = pg.Surface([width, height]).convert()
        rect = image.get_rect()
        image.blit(self.sprite_sheet, (0, 0), (x, y, width, height))
        image.set_colorkey(c.BLACK)
        image = pg.transform.scale(image,
                                   (int(rect.width * c.SIZE_MULTIPLIER * scale),
                                    int(rect.height * c.SIZE_MULTIPLIER * scale)))
        return image

    def update(self, game_info, viewport):
        """Update particle state"""
        self.current_time = game_info[c.CURRENT_TIME]
        self.handle_state()
        self.check_if_off_screen(viewport)

    def handle_state(self):
        """Handle behavior based on state"""
        if self.state == 'flying':
            self.flying()

    def flying(self):
        """Flying state - parabolic motion"""
        self.y_vel += self.gravity

        self.rect.x += self.x_vel
        self.rect.y += self.y_vel

        if (self.current_time - self.animation_timer) > 50:
            if self.frame_index < 3:
                self.frame_index += 1
            else:
                self.frame_index = 0
            self.animation_timer = self.current_time
            self.image = self.frames[self.frame_index]

    def check_if_off_screen(self, viewport):
        """Check if out of screen"""
        if self.rect.right < viewport.x - 100 or self.rect.left > viewport.right + 100:
            self.kill()
        elif self.rect.top > viewport.bottom + 100:
            self.kill()