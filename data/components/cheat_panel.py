import pygame as pg
from .. import setup
from .. import constants as c

class CheatPanel:
    def __init__(self):
        # Initialize
        self.width = 300
        self.height = 250
        self.x = 10
        self.y = 10
        self.rect = pg.Rect(self.x, self.y, self.width, self.height)
        
        # load font
        self.font = pg.font.Font(setup.FONTS['Fixedsys500c'], 16)
        self.title_font = pg.font.Font(setup.FONTS['Fixedsys500c'], 20)
        
        # Initialize cheat states
        self.cheats = {
            'invincible': False,
            'super_jump': False,
            'fly': False
        }
        # "level up" is not switch but button
        self.level_up_requests = 0

        self.button_height = 30
        self.button_spacing = 10

        # CheatPanel's visibility
        self.visible = True
        
    def toggle_visibility(self):
        self.visible = not self.visible
    
    def draw(self, surface):
        if not self.visible:
            return

        pg.draw.rect(surface, c.BLACK, self.rect)
        pg.draw.rect(surface, c.WHITE, self.rect, 2)

        title_text = self.title_font.render("Cheat Panel", True, c.RED)
        title_rect = title_text.get_rect(center=(self.rect.centerx, self.rect.y + 20))
        surface.blit(title_text, title_rect)

        button_y = self.rect.y + 50

        self.draw_button(surface, "Invincible (I)", button_y, self.cheats['invincible'])
        button_y += self.button_height + self.button_spacing

        self.draw_button(surface, "Super Jump (J)", button_y, self.cheats['super_jump'])
        button_y += self.button_height + self.button_spacing

        self.draw_button(surface, "Fly (F)", button_y, self.cheats['fly'])
        button_y += self.button_height + self.button_spacing

        self.draw_button(surface, "Level Up (L)", button_y, False)
        button_y += self.button_height + self.button_spacing

        self.draw_button(surface, "Toggle Panel (P)", button_y, self.visible)
        
    def draw_button(self, surface, text, y, is_active):
        button_rect = pg.Rect(self.rect.x + 20, y, self.rect.width - 40, self.button_height)

        if surface is not None:
            if is_active:
                color = c.GREEN
            else:
                color = c.RED

            pg.draw.rect(surface, color, button_rect)
            pg.draw.rect(surface, c.WHITE, button_rect, 2)

            button_text = self.font.render(text, True, c.WHITE)
            text_rect = button_text.get_rect(center=button_rect.center)
            surface.blit(button_text, text_rect)
        
        return button_rect
    
    def handle_event(self, event):
        # handle keyboard input event
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_p:
                self.toggle_visibility()
            elif event.key == pg.K_i:
                self.cheats['invincible'] = not self.cheats['invincible']
            elif event.key == pg.K_j:
                self.cheats['super_jump'] = not self.cheats['super_jump']
            elif event.key == pg.K_f:
                self.cheats['fly'] = not self.cheats['fly']
            elif event.key == pg.K_l:
                self.level_up_requests += 1
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            # handle mouse input event
            if self.visible:
                button_y = self.rect.y + 50

                if self.draw_button(None, "Invincible (I)", button_y, self.cheats['invincible']).collidepoint(event.pos):
                    self.cheats['invincible'] = not self.cheats['invincible']
                button_y += self.button_height + self.button_spacing

                if self.draw_button(None, "Super Jump (J)", button_y, self.cheats['super_jump']).collidepoint(event.pos):
                    self.cheats['super_jump'] = not self.cheats['super_jump']
                button_y += self.button_height + self.button_spacing

                if self.draw_button(None, "Fly (F)", button_y, self.cheats['fly']).collidepoint(event.pos):
                    self.cheats['fly'] = not self.cheats['fly']
                button_y += self.button_height + self.button_spacing

                if self.draw_button(None, "Level Up (L)", button_y, False).collidepoint(event.pos):
                    self.level_up_requests += 1
                button_y += self.button_height + self.button_spacing

                if self.draw_button(None, "Toggle Panel (P)", button_y, self.visible).collidepoint(event.pos):
                    self.toggle_visibility()
    
    def check_level_up_requests(self):
        if self.level_up_requests > 0:
            self.level_up_requests -= 1
            return True
        return False
