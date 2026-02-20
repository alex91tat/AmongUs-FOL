import pygame
import math

from .constants import Colors, PLAYER_COLORS, ROOM_COLORS, PLAYERS, ROOMS
from .components import SpeechBubble


class PlayerSprite:
    
    def __init__(self, name, image, x, y):
        self.name = name
        self.image = image
        self.x = x
        self.y = y
        self.base_y = y
        self.rect = pygame.Rect(x - 70, y - 70, 140, 140)
        self.hovered = False
        self.selected = False
        self.own_room = None
        self.other_player = None
        self.other_room = None
        self.bubble = None
        self.animation_offset = 0
        self.idle_phase = hash(name) % 100
        
    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        self.idle_phase += 0.03
        self.animation_offset = math.sin(self.idle_phase) * 4
        
        if self.bubble:
            self.bubble.update()
            
    def update_bubble(self, bubble_y):
        if self.own_room:
            text = f"I was in {self.own_room.capitalize()}."
            if self.other_player and self.other_room:
                text += f"\n{self.other_player.capitalize()} was in\n{self.other_room.capitalize()}."
            self.bubble = SpeechBubble(text, self.x, bubble_y)
        else:
            self.bubble = None
            
    def clear_testimony(self):
        self.own_room = None
        self.other_player = None
        self.other_room = None
        self.bubble = None
        
    def draw(self, screen, font, show_bubble=True):
        draw_y = self.base_y + self.animation_offset
        
        if self.hovered or self.selected:
            glow_color = Colors.SUCCESS if self.selected else Colors.WARNING
            glow_surf = pygame.Surface((160, 160), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_surf, (*glow_color, 60), (0, 0, 160, 160))
            screen.blit(glow_surf, (self.x - 80, draw_y - 80))
        
        shadow_surf = pygame.Surface((140, 35), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 70), (0, 0, 140, 35))
        screen.blit(shadow_surf, (self.x - 70, self.base_y + 60))
        
        screen.blit(self.image, (self.x - self.image.get_width() // 2, 
                                  draw_y - self.image.get_height() // 2))
        
        name_text = font.render(self.name.capitalize(), True, Colors.TEXT_WHITE)
        name_bg = pygame.Surface((name_text.get_width() + 20, name_text.get_height() + 10), pygame.SRCALPHA)
        pygame.draw.rect(name_bg, (*PLAYER_COLORS.get(self.name, Colors.SECONDARY), 220), 
                        (0, 0, name_bg.get_width(), name_bg.get_height()), border_radius=6)
        screen.blit(name_bg, (self.x - name_bg.get_width() // 2, self.base_y + 85))
        screen.blit(name_text, (self.x - name_text.get_width() // 2, self.base_y + 90))
        
        if show_bubble and self.bubble:
            self.bubble.draw(screen, font)


class TestimonyDialog:
    
    def __init__(self, player_name):
        self.player_name = player_name
        self.visible = False
        
        self.own_room = None
        self.other_player = None
        self.other_room = None
        
    def handle_click(self, mouse_pos, dialog_rect):
        if not self.visible:
            return
            
        btn_width = 140
        btn_height = 42
        start_x = dialog_rect.x + 25
        start_y = dialog_rect.y + 85
        
        for i, room in enumerate(ROOMS):
            x = start_x + (i % 2) * (btn_width + 15)
            y = start_y + (i // 2) * 52
            rect = pygame.Rect(x, y, btn_width, btn_height)
            if rect.collidepoint(mouse_pos):
                self.own_room = room
                return
                
        other_players = [p for p in PLAYERS if p != self.player_name]
        other_start_y = start_y + 140
        for i, player in enumerate(other_players):
            x = start_x + (i % 2) * (btn_width + 15)
            y = other_start_y + (i // 2) * 52
            rect = pygame.Rect(x, y, btn_width, btn_height)
            if rect.collidepoint(mouse_pos):
                if self.other_player == player:
                    self.other_player = None
                    self.other_room = None
                else:
                    self.other_player = player
                return
                
        if self.other_player:
            num_other_rows = (len(other_players) + 1) // 2
            room_start_y = other_start_y + num_other_rows * 52 + 50
            for i, room in enumerate(ROOMS):
                x = start_x + (i % 2) * (btn_width + 15)
                y = room_start_y + (i // 2) * 52
                rect = pygame.Rect(x, y, btn_width, btn_height)
                if rect.collidepoint(mouse_pos):
                    self.other_room = room
                    return
        
    def draw(self, screen, font, small_font, dialog_rect):
        if not self.visible:
            return
            
        panel_surf = pygame.Surface((dialog_rect.width, dialog_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (*Colors.PANEL_BG, 250), (0, 0, dialog_rect.width, dialog_rect.height), border_radius=16)
        pygame.draw.rect(panel_surf, Colors.ACCENT, (0, 0, dialog_rect.width, dialog_rect.height), 3, border_radius=16)
        screen.blit(panel_surf, dialog_rect.topleft)
        
        title = font.render(f"{self.player_name.capitalize()}'s Testimony", True, Colors.ACCENT)
        screen.blit(title, (dialog_rect.x + 20, dialog_rect.y + 18))
        
        pygame.draw.line(screen, Colors.PANEL_BORDER, 
                        (dialog_rect.x + 15, dialog_rect.y + 55), 
                        (dialog_rect.x + dialog_rect.width - 15, dialog_rect.y + 55), 2)
        
        label1 = small_font.render("Where were you?", True, Colors.TEXT_WHITE)
        screen.blit(label1, (dialog_rect.x + 25, dialog_rect.y + 62))
        
        btn_width = 140
        btn_height = 42
        start_x = dialog_rect.x + 25
        start_y = dialog_rect.y + 85
        
        for i, room in enumerate(ROOMS):
            x = start_x + (i % 2) * (btn_width + 15)
            y = start_y + (i // 2) * 52
            self._draw_room_button(screen, small_font, room, x, y, btn_width, btn_height, room == self.own_room)
            
        label2 = small_font.render("Who else did you see? (optional)", True, Colors.TEXT_WHITE)
        screen.blit(label2, (dialog_rect.x + 25, dialog_rect.y + 200))
        
        other_players = [p for p in PLAYERS if p != self.player_name]
        other_start_y = start_y + 140
        for i, player in enumerate(other_players):
            x = start_x + (i % 2) * (btn_width + 15)
            y = other_start_y + (i // 2) * 52
            is_selected = (player == self.other_player)
            self._draw_player_button(screen, small_font, player, x, y, btn_width, btn_height, is_selected)
            
        if self.other_player:
            num_other_rows = (len(other_players) + 1) // 2
            label3 = small_font.render(f"Where was {self.other_player.capitalize()}?", True, Colors.TEXT_WHITE)
            screen.blit(label3, (dialog_rect.x + 25, dialog_rect.y + 200 + num_other_rows * 52 + 35))
            
            room_start_y = other_start_y + num_other_rows * 52 + 50
            for i, room in enumerate(ROOMS):
                x = start_x + (i % 2) * (btn_width + 15)
                y = room_start_y + (i // 2) * 52
                self._draw_room_button(screen, small_font, room, x, y, btn_width, btn_height, room == self.other_room)
        else:
            num_other_rows = (len(other_players) + 1) // 2
            hint_y = dialog_rect.y + 200 + num_other_rows * 52 + 40
            hint = small_font.render("Select a player above to report", True, Colors.TEXT_DIM)
            screen.blit(hint, (dialog_rect.x + 25, hint_y))
            hint2 = small_font.render("their location", True, Colors.TEXT_DIM)
            screen.blit(hint2, (dialog_rect.x + 25, hint_y + 23))
            
    def _draw_room_button(self, screen, font, room, x, y, width, height, selected):
        color = ROOM_COLORS.get(room, Colors.SECONDARY)
        rect = pygame.Rect(x, y, width, height)
        
        if selected:
            bg_alpha = 220
            border_width = 3
        else:
            bg_alpha = 100
            border_width = 2
            
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surf, (*color, bg_alpha), (0, 0, width, height), border_radius=8)
        screen.blit(surf, (x, y))
        pygame.draw.rect(screen, color, rect, border_width, border_radius=8)
        
        if selected:
            check = font.render("✓", True, Colors.TEXT_WHITE)
            screen.blit(check, (x + 8, y + 10))
        
        text = font.render(room.capitalize(), True, Colors.TEXT_WHITE)
        text_x = x + width // 2 - text.get_width() // 2
        if selected:
            text_x += 8
        screen.blit(text, (text_x, y + height // 2 - text.get_height() // 2))
        
    def _draw_player_button(self, screen, font, player, x, y, width, height, selected):
        color = PLAYER_COLORS.get(player, Colors.SECONDARY)
        rect = pygame.Rect(x, y, width, height)
        
        if selected:
            bg_alpha = 200
            border_color = Colors.SUCCESS
            border_width = 3
        else:
            bg_alpha = 100
            border_color = color
            border_width = 2
            
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surf, (*color, bg_alpha), (0, 0, width, height), border_radius=8)
        screen.blit(surf, (x, y))
        pygame.draw.rect(screen, border_color, rect, border_width, border_radius=8)
        
        if selected:
            check = font.render("✓", True, Colors.SUCCESS)
            screen.blit(check, (x + 8, y + height // 2 - check.get_height() // 2))
            text = font.render(player.capitalize(), True, Colors.TEXT_WHITE)
            screen.blit(text, (x + width // 2 - text.get_width() // 2 + 10, y + height // 2 - text.get_height() // 2))
        else:
            text = font.render(player.capitalize(), True, Colors.TEXT_WHITE)
            screen.blit(text, (x + width // 2 - text.get_width() // 2, y + height // 2 - text.get_height() // 2))
