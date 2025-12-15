import pygame as pg
import pickle
import os
from .. import setup, tools
from .. import constants as c
from .. import config
from ..components import info, mario


class Menu(tools._State):
    def __init__(self):
        """Initializes the state"""
        tools._State.__init__(self)

        # Always start with fresh game info for the main menu
        # Continue game will load saved data separately
        persist = {c.COIN_TOTAL: 0,
                   c.SCORE: 0,
                   c.LIVES: config.MAIN_MENU_INITIAL_LIVES,
                   c.TOP_SCORE: 0,
                   c.CURRENT_TIME: 0.0,
                   c.LEVEL_STATE: None,
                   c.CAMERA_START_X: 0,
                   c.MARIO_DEAD: False}

        self.show_save_slots = False
        self.startup(0.0, persist)

    def startup(self, current_time, persist):
        """Called every time the game's state becomes this one.  Initializes
        certain values"""
        self.next = c.LOAD_SCREEN
        self.persist = persist
        self.game_info = persist
        self.overhead_info = info.OverheadInfo(self.game_info, c.MAIN_MENU)

        self.sprite_sheet = setup.GFX['title_screen']
        self.setup_background()
        self.setup_mario()
        self.setup_cursor()

    def setup_cursor(self):
        """Creates the mushroom cursor to select 1 or 2 player game"""
        self.cursor = pg.sprite.Sprite()
        dest = (config.MAIN_MENU_CURSOR_X_POS, config.MAIN_MENU_CURSOR_PLAYER1_Y)
        self.cursor.image, self.cursor.rect = self.get_image(
            24, 160, 8, 8, dest, setup.GFX['item_objects'])
        self.cursor.state = c.PLAYER1

    def setup_mario(self):
        """Places Mario at the beginning of the level"""
        self.mario = mario.Mario()
        self.mario.rect.x = config.MAIN_MENU_MARIO_X_POS
        self.mario.rect.bottom = c.GROUND_HEIGHT

    def setup_background(self):
        """Setup the background image to blit"""
        self.background = setup.GFX['level_1']
        self.background_rect = self.background.get_rect()
        self.background = pg.transform.scale(self.background,
                                             (int(self.background_rect.width * c.BACKGROUND_MULTIPLER),
                                              int(self.background_rect.height * c.BACKGROUND_MULTIPLER)))
        self.viewport = setup.SCREEN.get_rect(bottom=setup.SCREEN_RECT.bottom)

        self.image_dict = {}
        self.image_dict['GAME_NAME_BOX'] = self.get_image(
            config.MAIN_MENU_GAME_NAME_BOX_SHEET_X, config.MAIN_MENU_GAME_NAME_BOX_SHEET_Y, 
            config.MAIN_MENU_GAME_NAME_BOX_WIDTH, config.MAIN_MENU_GAME_NAME_BOX_HEIGHT, 
            (config.MAIN_MENU_GAME_NAME_BOX_X, config.MAIN_MENU_GAME_NAME_BOX_Y), 
            setup.GFX['title_screen'])

    def get_image(self, x, y, width, height, dest, sprite_sheet):
        """Returns images and rects to blit onto the screen"""
        image = pg.Surface([width, height])
        rect = image.get_rect()

        image.blit(sprite_sheet, (0, 0), (x, y, width, height))
        if sprite_sheet == setup.GFX['title_screen']:
            image.set_colorkey(config.GFX_TITLE_SCREEN_COLOR_KEY)
            image = pg.transform.scale(image,
                                       (int(rect.width * c.SIZE_MULTIPLIER),
                                        int(rect.height * c.SIZE_MULTIPLIER)))
        else:
            image.set_colorkey(c.BLACK)
            image = pg.transform.scale(image,
                                       (int(rect.width * config.GFX_ITEM_OBJECTS_SCALE),
                                        int(rect.height * config.GFX_ITEM_OBJECTS_SCALE)))

        rect = image.get_rect()
        rect.x = dest[0]
        rect.y = dest[1]
        return (image, rect)

    def update(self, surface, keys, current_time):
        """Updates the state every refresh"""
        self.current_time = current_time
        self.game_info[c.CURRENT_TIME] = self.current_time
        self.update_cursor(keys)
        self.overhead_info.update(self.game_info)

        surface.blit(self.background, self.viewport, self.viewport)
        surface.blit(self.image_dict['GAME_NAME_BOX'][0],
                     self.image_dict['GAME_NAME_BOX'][1])
        surface.blit(self.mario.image, self.mario.rect)
        surface.blit(self.cursor.image, self.cursor.rect)
        self.overhead_info.draw(surface)

        # Draw save slot selection screen if active
        if self.show_save_slots:
            self.draw_save_slots(surface)

    def update_cursor(self, keys):
        """Update the position of the cursor"""
        input_list = [pg.K_RETURN, pg.K_a, pg.K_s]

        if not self.show_save_slots:
            if self.cursor.state == c.PLAYER1:
                self.cursor.rect.y = config.MAIN_MENU_CURSOR_PLAYER1_Y
                if keys[tools.keybinding['down']]:  # S key down
                    self.cursor.state = c.PLAYER2
                for input in input_list:
                    if keys[input]:
                        self.reset_game_info()
                        self.done = True
            elif self.cursor.state == c.PLAYER2:
                self.cursor.rect.y = config.MAIN_MENU_CURSOR_PLAYER2_Y
                if keys[tools.keybinding['jump']]:  # W key up
                    self.cursor.state = c.PLAYER1
                if keys[tools.keybinding['down']]:  # S key down
                    self.cursor.state = c.LOAD_GAME
                for input in input_list:
                    if keys[input]:
                        self.reset_game_info()
                        self.done = True
            elif self.cursor.state == c.LOAD_GAME:
                self.cursor.rect.y = config.MAIN_MENU_CURSOR_LOAD_GAME_Y
                if keys[tools.keybinding['jump']]:  # W key up
                    self.cursor.state = c.PLAYER2
                for input in input_list:
                    if keys[input]:
                        # Enter the save slot selection screen
                        self.show_save_slots = True

    def get_event(self, event):
        """Handles events"""
        if self.show_save_slots:
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.handle_save_slot_click(event.pos)
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.show_save_slots = False
        else:
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:  # Left mouse button click
                mouse_pos = pg.mouse.get_pos()
                # Check if menu item was clicked
                if config.MAIN_MENU_PLAYER1_CLICK_AREA[0] <= mouse_pos[0] <= config.MAIN_MENU_PLAYER1_CLICK_AREA[0] + config.MAIN_MENU_PLAYER1_CLICK_AREA[2] and \
                   config.MAIN_MENU_PLAYER1_CLICK_AREA[1] <= mouse_pos[1] <= config.MAIN_MENU_PLAYER1_CLICK_AREA[1] + config.MAIN_MENU_PLAYER1_CLICK_AREA[3]:  # PLAYER1
                    self.cursor.state = c.PLAYER1
                    self.reset_game_info()
                    self.done = True
                elif config.MAIN_MENU_PLAYER2_CLICK_AREA[0] <= mouse_pos[0] <= config.MAIN_MENU_PLAYER2_CLICK_AREA[0] + config.MAIN_MENU_PLAYER2_CLICK_AREA[2] and \
                     config.MAIN_MENU_PLAYER2_CLICK_AREA[1] <= mouse_pos[1] <= config.MAIN_MENU_PLAYER2_CLICK_AREA[1] + config.MAIN_MENU_PLAYER2_CLICK_AREA[3]:  # PLAYER2
                    self.cursor.state = c.PLAYER2
                    self.reset_game_info()
                    self.done = True
                elif config.MAIN_MENU_LOAD_GAME_CLICK_AREA[0] <= mouse_pos[0] <= config.MAIN_MENU_LOAD_GAME_CLICK_AREA[0] + config.MAIN_MENU_LOAD_GAME_CLICK_AREA[2] and \
                     config.MAIN_MENU_LOAD_GAME_CLICK_AREA[1] <= mouse_pos[1] <= config.MAIN_MENU_LOAD_GAME_CLICK_AREA[1] + config.MAIN_MENU_LOAD_GAME_CLICK_AREA[3]:  # LOAD GAME
                    self.cursor.state = c.LOAD_GAME
                    # Enter the save slot selection screen
                    self.show_save_slots = True
            elif event.type == pg.MOUSEMOTION:  # Mouse movement
                mouse_pos = pg.mouse.get_pos()
                # Update cursor position based on mouse position
                if config.MAIN_MENU_PLAYER1_CLICK_AREA[0] <= mouse_pos[0] <= config.MAIN_MENU_PLAYER1_CLICK_AREA[0] + config.MAIN_MENU_PLAYER1_CLICK_AREA[2] and \
                   config.MAIN_MENU_PLAYER1_CLICK_AREA[1] <= mouse_pos[1] <= config.MAIN_MENU_PLAYER1_CLICK_AREA[1] + config.MAIN_MENU_PLAYER1_CLICK_AREA[3]:
                    self.cursor.state = c.PLAYER1
                elif config.MAIN_MENU_PLAYER2_CLICK_AREA[0] <= mouse_pos[0] <= config.MAIN_MENU_PLAYER2_CLICK_AREA[0] + config.MAIN_MENU_PLAYER2_CLICK_AREA[2] and \
                     config.MAIN_MENU_PLAYER2_CLICK_AREA[1] <= mouse_pos[1] <= config.MAIN_MENU_PLAYER2_CLICK_AREA[1] + config.MAIN_MENU_PLAYER2_CLICK_AREA[3]:
                    self.cursor.state = c.PLAYER2
                elif config.MAIN_MENU_LOAD_GAME_CLICK_AREA[0] <= mouse_pos[0] <= config.MAIN_MENU_LOAD_GAME_CLICK_AREA[0] + config.MAIN_MENU_LOAD_GAME_CLICK_AREA[2] and \
                     config.MAIN_MENU_LOAD_GAME_CLICK_AREA[1] <= mouse_pos[1] <= config.MAIN_MENU_LOAD_GAME_CLICK_AREA[1] + config.MAIN_MENU_LOAD_GAME_CLICK_AREA[3]:
                    self.cursor.state = c.LOAD_GAME
                # Don't add else statement, don't automatically enter game on mouse movement

    def reset_game_info(self):
        """Resets the game info in case of a Game Over and restart"""
        self.game_info[c.COIN_TOTAL] = 0
        self.game_info[c.SCORE] = 0
        self.game_info[c.LIVES] = config.MAIN_MENU_INITIAL_LIVES
        self.game_info[c.CURRENT_TIME] = 0.0
        self.game_info[c.LEVEL_STATE] = None
        self.game_info[c.CAMERA_START_X] = 0  # Reset camera position for new games

        # Clear experience and level data
        if c.EXPERIENCE in self.game_info:
            del self.game_info[c.EXPERIENCE]
        if 'mario_level' in self.game_info:
            del self.game_info['mario_level']
        if 'mario_exp_to_next' in self.game_info:
            del self.game_info['mario_exp_to_next']

        # Clear possible save data references
        if 'save_data' in self.game_info:
            del self.game_info['save_data']

        # Mark need for full buff system reset (including weapons)
        self.game_info['full_reset_buff_system'] = True

        self.persist = self.game_info

    def draw_save_slots(self, surface):
        """Draw the save slot selection screen"""
        # Draw semi-transparent overlay
        overlay = pg.Surface((c.SCREEN_WIDTH, c.SCREEN_HEIGHT), pg.SRCALPHA)
        pg.draw.rect(overlay, (0, 0, 0, config.UI_OVERLAY_ALPHA), (0, 0, c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
        surface.blit(overlay, (0, 0))

        # Draw save slot menu box
        menu_rect = pg.Rect(config.MAIN_MENU_SAVE_SLOT_MENU_X, config.MAIN_MENU_SAVE_SLOT_MENU_Y, 
                           config.MAIN_MENU_SAVE_SLOT_MENU_WIDTH, config.MAIN_MENU_SAVE_SLOT_MENU_HEIGHT)
        pg.draw.rect(surface, config.UI_MENU_BOX_COLOR, menu_rect)
        pg.draw.rect(surface, config.UI_MENU_BOX_BORDER_COLOR, menu_rect, config.UI_MENU_BORDER_WIDTH)

        # Draw menu title
        font = pg.font.Font(setup.FONTS['Fixedsys500c'], config.MAIN_MENU_SAVE_SLOT_TITLE_FONT_SIZE)
        title_text = font.render('SELECT SAVE SLOT', True, config.UI_BUTTON_TEXT_COLOR)
        title_rect = title_text.get_rect(center=(menu_rect.centerx, menu_rect.y + config.MAIN_MENU_SAVE_SLOT_TITLE_OFFSET))
        surface.blit(title_text, title_rect)

        # Draw save slots
        for i in range(config.MAIN_MENU_SAVE_SLOT_COUNT):
            slot_rect = pg.Rect(menu_rect.x + config.MAIN_MENU_SAVE_SLOT_X, 
                               menu_rect.y + config.MAIN_MENU_SAVE_SLOT_Y + i * config.MAIN_MENU_SAVE_SLOT_VERTICAL_SPACING, 
                               config.MAIN_MENU_SAVE_SLOT_WIDTH, config.MAIN_MENU_SAVE_SLOT_HEIGHT)
            pg.draw.rect(surface, config.UI_SAVE_SLOT_COLOR, slot_rect)
            pg.draw.rect(surface, config.UI_MENU_BOX_BORDER_COLOR, slot_rect, config.UI_MENU_BORDER_WIDTH)

            # Check if save slot exists
            save_file = f'save_slot/save_slot_{i + 1}.dat'
            if os.path.exists(save_file):
                try:
                    with open(save_file, 'rb') as f:
                        save_data = pickle.load(f)
                    slot_text = font.render(f'Slot {i + 1}: Level 1 - Score: {save_data["game_info"][c.SCORE]}', True,
                                            config.UI_BUTTON_TEXT_COLOR)
                except:
                    slot_text = font.render(f'Slot {i + 1}: Corrupted Save', True, config.UI_BUTTON_TEXT_COLOR)
            else:
                slot_text = font.render(f'Slot {i + 1}: Empty', True, config.UI_BUTTON_TEXT_COLOR)

            slot_text_rect = slot_text.get_rect(center=slot_rect.center)
            surface.blit(slot_text, slot_text_rect)

        # Draw back button
        back_rect = pg.Rect(menu_rect.x + config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_X, 
                           menu_rect.y + config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_Y, 
                           config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_WIDTH, config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_HEIGHT)
        pg.draw.rect(surface, config.UI_BACK_BUTTON_COLOR, back_rect)
        pg.draw.rect(surface, config.UI_MENU_BOX_BORDER_COLOR, back_rect, config.UI_MENU_BORDER_WIDTH)
        back_text = font.render('BACK', True, config.UI_BACK_BUTTON_TEXT_COLOR)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        surface.blit(back_text, back_text_rect)

    def handle_save_slot_click(self, mouse_pos):
        """Handle clicks on save slots"""
        # Check back button
        back_rect = pg.Rect(config.MAIN_MENU_SAVE_SLOT_MENU_X + config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_X, 
                           config.MAIN_MENU_SAVE_SLOT_MENU_Y + config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_Y, 
                           config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_WIDTH, config.MAIN_MENU_SAVE_SLOT_BACK_BUTTON_HEIGHT)
        if back_rect.collidepoint(mouse_pos):
            self.show_save_slots = False
            return

        # Check save slots
        for i in range(config.MAIN_MENU_SAVE_SLOT_COUNT):
            slot_rect = pg.Rect(config.MAIN_MENU_SAVE_SLOT_MENU_X + config.MAIN_MENU_SAVE_SLOT_X, 
                               config.MAIN_MENU_SAVE_SLOT_MENU_Y + config.MAIN_MENU_SAVE_SLOT_Y + i * config.MAIN_MENU_SAVE_SLOT_VERTICAL_SPACING, 
                               config.MAIN_MENU_SAVE_SLOT_WIDTH, config.MAIN_MENU_SAVE_SLOT_HEIGHT)
            if slot_rect.collidepoint(mouse_pos):
                save_file = f'save_slot/save_slot_{i + 1}.dat'
                if os.path.exists(save_file):
                    # Load existing save
                    try:
                        with open(save_file, 'rb') as f:
                            save_data = pickle.load(f)
                        # Set up the game info from the saved data
                        self.game_info = save_data['game_info']
                        self.persist = self.game_info
                        # Pass the complete save data to the next state
                        self.persist['save_data'] = save_data
                        # Go directly to level1 with the saved data
                        self.next = c.LEVEL1
                        self.done = True
                    except:
                        # If loading fails, go to load screen
                        self.reset_game_info()
                        self.done = True
                else:
                    # Create new game for this slot
                    self.reset_game_info()
                    # Save the new game data
                    save_data = {
                        'game_info': self.game_info,
                        'mario_pos': config.MAIN_MENU_NEW_GAME_MARIO_POS,
                        'mario_state': c.STAND,
                        'mario_big': False,
                        'mario_dead': False,
                        'mario_facing_right': True,
                        'mario_x_vel': 0,
                        'mario_y_vel': 0,
                        'mario_frame_index': 0,
                        'mario_invincible': False,
                        'mario_fire': False,

                        'mario_walking_timer': 0,
                        'mario_flag_pole_right': True,
                        'mario_in_transition_state': False,
                        'mario_in_castle': False,
                        'camera_start_x': 0,
                        'level_state': c.NOT_FROZEN,
                        'current_time': 0,
                        'last_checkpoint': 0,
                        'overhead_state': c.MAIN_MENU,
                        'flag_state': c.TOP_OF_POLE,
                        'reset_from_flagpole': False
                    }
                    with open(save_file, 'wb') as f:
                        pickle.dump(save_data, f)
                    self.done = True
                break