import pygame
import math
import time

from .constants import Colors


class Button:
    
    def __init__(self, x, y, width, height, text, callback=None, enabled=True):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.enabled = enabled
        self.hovered = False
        self.pressed = False
        
    def update(self, mouse_pos, events):
        self.hovered = self.rect.collidepoint(mouse_pos) and self.enabled
        
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.hovered:
                    self.pressed = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.pressed and self.hovered and self.callback:
                    self.callback()
                self.pressed = False
                
    def draw(self, screen, font):
        if not self.enabled:
            color = Colors.SECONDARY
            text_color = Colors.TEXT_DIM
        elif self.pressed:
            color = Colors.BUTTON_GRADIENT_END
            text_color = Colors.TEXT_WHITE
        elif self.hovered:
            color = Colors.PRIMARY_HOVER
            text_color = Colors.TEXT_WHITE
        else:
            color = Colors.PRIMARY
            text_color = Colors.TEXT_WHITE
            
        if self.enabled and self.hovered:
            glow_surf = pygame.Surface((self.rect.width + 16, self.rect.height + 16), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*Colors.PRIMARY, 60), (0, 0, self.rect.width + 16, self.rect.height + 16), border_radius=12)
            screen.blit(glow_surf, (self.rect.x - 8, self.rect.y - 8))
        
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, Colors.PANEL_BORDER, self.rect, 2, border_radius=8)
        
        text_surf = font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)


class SpeechBubble:    
    def __init__(self, text, x, y):
        self.text = text
        self.x = x
        self.y = y
        self.animation_phase = 0
        
    def update(self):
        self.animation_phase += 0.05
            
    def draw(self, screen, font):
        lines = self.text.split('\n')
        max_width = max(font.size(line)[0] for line in lines) + 40
        bubble_height = len(lines) * 26 + 30
        
        float_offset = math.sin(self.animation_phase) * 2
        
        bubble_x = self.x - max_width // 2
        bubble_y = self.y - bubble_height - 20 + float_offset
        
        bubble_surf = pygame.Surface((max_width + 4, bubble_height + 25), pygame.SRCALPHA)
        
        pygame.draw.rect(bubble_surf, (*Colors.BUBBLE_BG, 240), 
                        (2, 2, max_width, bubble_height), 
                        border_radius=12)
        pygame.draw.rect(bubble_surf, (*Colors.BUBBLE_BORDER, 255), 
                        (2, 2, max_width, bubble_height), 
                        2, border_radius=12)
        
        tail_points = [
            (max_width // 2 - 10, bubble_height + 2),
            (max_width // 2 + 10, bubble_height + 2),
            (max_width // 2, bubble_height + 16)
        ]
        pygame.draw.polygon(bubble_surf, (*Colors.BUBBLE_BG, 240), tail_points)
        
        for i, line in enumerate(lines):
            text_surf = font.render(line, True, Colors.TEXT_WHITE)
            bubble_surf.blit(text_surf, (20, 16 + i * 26))
        
        screen.blit(bubble_surf, (bubble_x - 2, bubble_y - 2))


class Starfield:
    
    def __init__(self, width, height, num_stars=150):
        self.stars = []
        for i in range(num_stars):
            x = pygame.math.Vector2(
                width * (hash(str(i)) % 1000) / 1000,
                height * (hash(str(i * 7)) % 1000) / 1000
            )
            size = 1 + (hash(str(i * 13)) % 3)
            speed = 0.15 + (hash(str(i * 17)) % 5) / 15
            brightness = 100 + (hash(str(i * 23)) % 155)
            self.stars.append({'pos': x, 'size': size, 'speed': speed, 'brightness': brightness})
        self.width = width
        self.height = height
        
    def update(self):
        for star in self.stars:
            star['pos'].x -= star['speed']
            if star['pos'].x < 0:
                star['pos'].x = self.width
                star['pos'].y = self.height * (hash(str(time.time() + star['brightness'])) % 1000) / 1000
                
    def draw(self, screen):
        for star in self.stars:
            b = min(255, star['brightness'])
            color = (b, b, min(255, b + 30))
            pygame.draw.circle(screen, color, (int(star['pos'].x), int(star['pos'].y)), star['size'])
