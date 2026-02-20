import pygame
import subprocess
import sys
import os
import time
import re
from typing import List, Dict, Optional

from .constants import (
    WIDTH, HEIGHT, FPS, PLAYERS, ROOMS, ASSET_DIR,
    RULES_FILE, FACTS_FILE, COMBINED_FILE, MACE4_PREAMBLE,
    PLAYER_SPRITES, PLAYER_COLORS, ROOM_COLORS, Colors
)
from .components import Button, Starfield
from .player import PlayerSprite, TestimonyDialog


class AmongUsUI:
    
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Among Us – First Order Logic Solver")
        self.clock = pygame.time.Clock()
        
        self.font = pygame.font.SysFont("Segoe UI", 26)
        self.big_font = pygame.font.SysFont("Segoe UI", 48, bold=True)
        self.small_font = pygame.font.SysFont("Segoe UI", 20)
        self.title_font = pygame.font.SysFont("Segoe UI", 64, bold=True)
        
        self.phase = "input"
        self.selected_player = None
        self.result_text = ""
        self.processing_start_time = 0
        self.processing_animation_phase = 0
        
        self.sprites = self._load_sprites()
        self.players = self._create_players()
        self.dialogs = {name: TestimonyDialog(name) for name in PLAYERS}
        
        self.solve_button = Button(WIDTH - 250, HEIGHT - 80, 200, 55, "🔍 SOLVE", self.start_solving, enabled=False)
        self.reset_button = Button(WIDTH - 250, HEIGHT - 150, 200, 55, "↻ RESET", self.reset_game)
        
        self.starfield = Starfield(WIDTH, HEIGHT, 200)
        
        self.dialog_rect = pygame.Rect(50, 130, 340, 480)
        self.bubble_y = 380
        
    def _load_sprites(self):
        sprites = {}
        for player, file in PLAYER_SPRITES.items():
            path = os.path.join(ASSET_DIR, file)
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                sprites[player] = pygame.transform.scale(img, (140, 140))
            else:
                surf = pygame.Surface((140, 140), pygame.SRCALPHA)
                pygame.draw.circle(surf, PLAYER_COLORS.get(player, (100, 100, 100)), (70, 70), 60)
                sprites[player] = surf
        return sprites
        
    def _create_players(self):
        players = []
        start_x = 550
        spacing = 200
        y = 580
        
        for i, name in enumerate(PLAYERS):
            x = start_x + i * spacing
            players.append(PlayerSprite(name, self.sprites[name], x, y))
        return players
        
    def _update_solve_button(self):
        all_have_testimony = all(p.own_room is not None for p in self.players)
        self.solve_button.enabled = all_have_testimony
        
    def reset_game(self):
        for player in self.players:
            player.clear_testimony()
            player.selected = False
        for dialog in self.dialogs.values():
            dialog.own_room = None
            dialog.other_player = None
            dialog.other_room = None
            dialog.visible = False
        self.selected_player = None
        self.phase = "input"
        self.result_text = ""
        self._update_solve_button()
        
    def start_solving(self):
        if not self.solve_button.enabled:
            return
            
        self.phase = "processing"
        self.processing_start_time = time.time()
        self.processing_animation_phase = 0
        

    def _write_facts_file(self):
        with open(FACTS_FILE, "w") as f:
            f.write("% AUTO-GENERATED TESTIMONIES\n\n")
            for player in self.players:
                if player.own_room:
                    f.write(f"Says({player.name},inroom({player.name},{player.own_room})).\n")
                if player.other_player and player.other_room:
                    f.write(f"Says({player.name},inroom({player.other_player},{player.other_room})).\n")
                    
    def _combine_logic_files(self):
        with open(COMBINED_FILE, "w") as out:
            out.write(MACE4_PREAMBLE)
            out.write("\n")
            with open(RULES_FILE, "r") as rules:
                out.write(rules.read())
                out.write("\n\n")
            with open(FACTS_FILE, "r") as facts:
                out.write(facts.read())
                out.write("\n\nend_of_list.\n")
                
    def _parse_constant_functions(self, output: str, constants: List[str]) -> Dict[str, int]:
        const_map: Dict[str, int] = {}
        for c in constants:
            m = re.search(rf"function\(\s*{re.escape(c)}\s*,\s*\[\s*(\d+)\s*\]\s*\)", output)
            if m:
                const_map[c] = int(m.group(1))
        return const_map
        
    def _parse_unary_relation_vector(self, output: str, pred: str) -> List[int]:
        m = re.search(
            rf"relation\(\s*{re.escape(pred)}\(_\)\s*,\s*\[\s*([0-9,\s]+?)\s*\]\s*\)",
            output
        )
        if not m:
            return []
        nums = re.findall(r"\d+", m.group(1))
        return [int(x) for x in nums]
        
    def _extract_impostor_name(self, output: str) -> Optional[str]:
        const_map = self._parse_constant_functions(output, PLAYERS)
        imp_vec = self._parse_unary_relation_vector(output, "Impostor")
        
        if not const_map or not imp_vec:
            return None
        try:
            impostor_elem = imp_vec.index(1)
        except ValueError:
            return None
            
        for name, elem in const_map.items():
            if elem == impostor_elem:
                return name
        return None
                    
    def _run_solver(self):
        self._write_facts_file()
        self._combine_logic_files()
        
        try:
            result = subprocess.run(
                ["mace4", "-f", COMBINED_FILE],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=30
            )
            
            if "Fatal error" in result.stderr:
                return f"ERROR: {result.stderr}"
                
            impostor = self._extract_impostor_name(result.stdout)
            if impostor:
                return f"Impostor is: {impostor}"
            else:
                return "NO MODEL FOUND"
                
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except FileNotFoundError:
            return "ERROR: mace4 not found in PATH"
        except Exception as e:
            return f"ERROR: {str(e)}"
            

    def _draw_header(self):
        title_text = "EMERGENCY MEETING"
        title_surf = self.title_font.render(title_text, True, Colors.ACCENT)
        title_x = WIDTH // 2 - title_surf.get_width() // 2
        self.screen.blit(title_surf, (title_x, 20))
        
        subtitle = self.font.render("Click a player to enter their testimony", True, Colors.TEXT_GRAY)
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 90))
        
        phase_colors = {
            "input": Colors.WARNING,
            "processing": Colors.ACCENT,
            "resolution": Colors.SUCCESS
        }
        phase_text = f"Phase: {self.phase.upper()}"
        phase_surf = self.small_font.render(phase_text, True, phase_colors.get(self.phase, Colors.TEXT_WHITE))
        pygame.draw.rect(self.screen, (*phase_colors.get(self.phase, Colors.SECONDARY), 60), 
                        (25, 25, phase_surf.get_width() + 24, 34), border_radius=6)
        self.screen.blit(phase_surf, (37, 32))
        
    def _draw_instructions(self):
        instructions = [
            "🎮 How to Play:",
            "",
            "1. Click on a player below",
            "2. Select their room location",
            "3. Optionally report another",
            "   player's location",
            "4. Repeat for all 4 players",
            "5. Click SOLVE to find the",
            "   Impostor!"
        ]
        
        panel_x = WIDTH - 320
        panel_y = 130
        panel_width = 300
        panel_height = 280
        
        panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (*Colors.PANEL_BG, 200), (0, 0, panel_width, panel_height), border_radius=12)
        pygame.draw.rect(panel_surf, Colors.PANEL_BORDER, (0, 0, panel_width, panel_height), 2, border_radius=12)
        self.screen.blit(panel_surf, (panel_x, panel_y))
        
        for i, line in enumerate(instructions):
            color = Colors.TEXT_WHITE if i == 0 else Colors.TEXT_GRAY
            text = self.small_font.render(line, True, color)
            self.screen.blit(text, (panel_x + 15, panel_y + 15 + i * 28))
            
    def _draw_testimony_summary(self):
        panel_x = WIDTH - 320
        panel_y = 430
        panel_width = 300
        panel_height = 320
        
        panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (*Colors.PANEL_BG, 200), (0, 0, panel_width, panel_height), border_radius=12)
        pygame.draw.rect(panel_surf, Colors.PANEL_BORDER, (0, 0, panel_width, panel_height), 2, border_radius=12)
        self.screen.blit(panel_surf, (panel_x, panel_y))
        
        title = self.font.render("📝 Testimonies", True, Colors.TEXT_WHITE)
        self.screen.blit(title, (panel_x + 15, panel_y + 15))
        
        pygame.draw.line(self.screen, Colors.PANEL_BORDER,
                        (panel_x + 10, panel_y + 50), (panel_x + panel_width - 10, panel_y + 50), 2)
        
        y = panel_y + 60
        for player in self.players:
            color = PLAYER_COLORS.get(player.name, Colors.TEXT_WHITE)
            name_text = self.small_font.render(f"{player.name.capitalize()}:", True, color)
            self.screen.blit(name_text, (panel_x + 15, y))
            
            if player.own_room:
                room_color = ROOM_COLORS.get(player.own_room, Colors.TEXT_GRAY)
                testimony = f"In {player.own_room.capitalize()}"
                testimony_text = self.small_font.render(testimony, True, room_color)
                self.screen.blit(testimony_text, (panel_x + 100, y))
                
                if player.other_player and player.other_room:
                    saw_text = self.small_font.render(
                        f"Saw {player.other_player.capitalize()} in",
                        True, Colors.TEXT_GRAY
                    )
                    self.screen.blit(saw_text, (panel_x + 30, y + 24))
                    
                    room_text = self.small_font.render(
                        f"{player.other_room.capitalize()}",
                        True, ROOM_COLORS.get(player.other_room, Colors.TEXT_GRAY)
                    )
                    self.screen.blit(room_text, (panel_x + 175, y + 24))
                    y += 30
            else:
                no_testimony = self.small_font.render("No testimony", True, Colors.TEXT_DIM)
                self.screen.blit(no_testimony, (panel_x + 100, y))
                
            y += 45
            
    def _draw_input_phase(self):
        self.screen.fill(Colors.BG_DARK)
        self.starfield.draw(self.screen)
        
        self._draw_header()
        
        platform_rect = pygame.Rect(500, 700, 780, 10)
        pygame.draw.rect(self.screen, Colors.SECONDARY, platform_rect, border_radius=5)
        
        room_label = self.small_font.render("THE SKELD - CAFETERIA", True, Colors.TEXT_DIM)
        self.screen.blit(room_label, (520, 720))
        
        for player in self.players:
            show_bubble = (self.selected_player != player.name)
            player.draw(self.screen, self.small_font, show_bubble)
            
        if self.selected_player:
            dialog = self.dialogs[self.selected_player]
            dialog.draw(self.screen, self.font, self.small_font, self.dialog_rect)
            
        self._draw_instructions()
        self._draw_testimony_summary()
        
        self.solve_button.draw(self.screen, self.font)
        self.reset_button.draw(self.screen, self.font)
        
    def _draw_processing_phase(self):
        self.screen.fill(Colors.BG_DARKER)
        self.starfield.update()
        self.starfield.draw(self.screen)
        
        self.processing_animation_phase += 0.1
        
        center_x, center_y = WIDTH // 2, HEIGHT // 2 - 60
        
        for i in range(5):
            radius = (self.processing_animation_phase * 60 + i * 60) % 250
            alpha = max(0, 220 - radius)
            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*Colors.ACCENT, int(alpha)), (center_x, center_y), int(radius), 4)
            self.screen.blit(surf, (0, 0))
            
        dots = "." * (int(self.processing_animation_phase) % 4)
        scan_texts = [
            f"Scanning Bio-signals{dots}",
            f"Analyzing Testimonies{dots}",
            f"Running Mace4 Solver{dots}",
            f"Computing Logic Model{dots}"
        ]
        
        current_text = scan_texts[int(self.processing_animation_phase / 2.5) % len(scan_texts)]
        
        text = self.big_font.render(current_text, True, Colors.ACCENT)
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100))
        self.screen.blit(text, text_rect)
        
        progress_width = 400
        progress_x = WIDTH // 2 - progress_width // 2
        progress_y = HEIGHT // 2 + 170
        
        pygame.draw.rect(self.screen, Colors.SECONDARY, (progress_x, progress_y, progress_width, 10), border_radius=5)
        
        elapsed = time.time() - self.processing_start_time
        progress = min(1.0, elapsed / 2.5)
        pygame.draw.rect(self.screen, Colors.ACCENT, (progress_x, progress_y, int(progress_width * progress), 10), border_radius=5)
        
        if elapsed > 2.5:
            output = self._run_solver()
            
            if "Impostor is:" in output:
                impostor = output.strip().split(":")[-1].strip()
                self.result_text = f"{impostor.upper()} WAS THE IMPOSTOR"
            else:
                self.result_text = "NO CONSISTENT MODEL FOUND"
                
            self.phase = "resolution"
            
    def _draw_resolution_phase(self):
        self.screen.fill(Colors.BG_DARKER)
        self.starfield.update()
        self.starfield.draw(self.screen)
        
        center_x, center_y = WIDTH // 2, HEIGHT // 2
        
        title = self.title_font.render("EJECTION RESULT", True, Colors.TEXT_WHITE)
        title_rect = title.get_rect(center=(center_x, 120))
        self.screen.blit(title, title_rect)
        
        result_color = Colors.ACCENT if "IMPOSTOR" in self.result_text else Colors.WARNING
        
        glow_surf = pygame.Surface((700, 120), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*result_color, 50), (0, 0, 700, 120), border_radius=16)
        self.screen.blit(glow_surf, (center_x - 350, center_y - 60))
        
        result = self.big_font.render(self.result_text, True, result_color)
        result_rect = result.get_rect(center=(center_x, center_y))
        self.screen.blit(result, result_rect)
        
        if "WAS THE IMPOSTOR" in self.result_text:
            impostor_name = self.result_text.split()[0].lower()
            if impostor_name in self.sprites:
                sprite = self.sprites[impostor_name]
                sprite_rect = sprite.get_rect(center=(center_x, center_y + 150))
                self.screen.blit(sprite, sprite_rect)
                
        prompt = self.font.render("Press SPACE to play again, or ESC to exit", True, Colors.TEXT_GRAY)
        prompt_rect = prompt.get_rect(center=(center_x, HEIGHT - 100))
        self.screen.blit(prompt, prompt_rect)

    
    def _handle_input_events(self, events, mouse_pos):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.selected_player:
                    dialog = self.dialogs[self.selected_player]
                    if self.dialog_rect.collidepoint(mouse_pos):
                        dialog.handle_click(mouse_pos, self.dialog_rect)
                        
                        player = next(p for p in self.players if p.name == self.selected_player)
                        player.own_room = dialog.own_room
                        player.other_player = dialog.other_player
                        player.other_room = dialog.other_room
                        player.update_bubble(self.bubble_y)
                        return
                
                clicked_player = None
                for player in self.players:
                    if player.rect.collidepoint(mouse_pos):
                        clicked_player = player.name
                        break
                        
                if clicked_player:
                    if self.selected_player == clicked_player:
                        self.dialogs[clicked_player].visible = False
                        self.selected_player = None
                    else:
                        if self.selected_player:
                            self.dialogs[self.selected_player].visible = False
                        self.selected_player = clicked_player
                        self.dialogs[clicked_player].visible = True
                        
    def run(self):
        running = True
        
        while running:
            self.clock.tick(FPS)
            mouse_pos = pygame.mouse.get_pos()
            
            events = pygame.event.get()
            
            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                    
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.selected_player:
                            self.dialogs[self.selected_player].visible = False
                            self.selected_player = None
                        else:
                            running = False
                    elif event.key == pygame.K_SPACE and self.phase == "resolution":
                        self.reset_game()
                        
            if self.phase == "input":
                for player in self.players:
                    player.update(mouse_pos)
                    player.selected = (player.name == self.selected_player)
                    
                self._handle_input_events(events, mouse_pos)
                self.solve_button.update(mouse_pos, events)
                self.reset_button.update(mouse_pos, events)
                self.starfield.update()
                self._update_solve_button()
                self._draw_input_phase()
                
            elif self.phase == "processing":
                self._draw_processing_phase()
                
            elif self.phase == "resolution":
                self._draw_resolution_phase()
                
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()
