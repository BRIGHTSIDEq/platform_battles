import pygame
from config import *

class Renderer:
    def __init__(self, width, height):
        pygame.init()
        self.screen = pygame.Surface((width, height))
        self.font_large = pygame.font.Font(FONT_PATH, 80)
        self.font_medium = pygame.font.Font(FONT_PATH, 50)
        self.font_small = pygame.font.Font(FONT_PATH, 30)

    def draw_text(self, text, font, color, x, y, center=True):
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x,y)
        self.screen.blit(text_surface, text_rect)

    def draw(self, game_state):
        self.screen.fill(BACKGROUND_COLOR)

        divider_y = HEIGHT // 2
        pygame.draw.line(self.screen, DIVIDER_COLOR, (0, divider_y), (WIDTH, divider_y), 5)

        self.draw_platforms(game_state.platforms_top)
        self.draw_platforms(game_state.platforms_bottom)

        # Рисуем все эффекты ударов ПЕРЕД шариками
        for effect in game_state.hit_effects:
            effect.draw(self.screen)

        # Рисуем все шары
        for ball in game_state.balls:
            ball.draw(self.screen)

        # Интерфейс сверху
        self.draw_text(game_state.ball_top.name, self.font_medium, game_state.ball_top.color, WIDTH // 2, 50)
        self.draw_text(f"Dmg: {game_state.ball_top.damage}", self.font_small, (255,255,255), WIDTH // 2, 100)

        # Интерфейс снизу
        self.draw_text(game_state.ball_bottom.name, self.font_medium, game_state.ball_bottom.color, WIDTH // 2, HEIGHT - 100)
        self.draw_text(f"Dmg: {game_state.ball_bottom.damage}", self.font_small, (255,255,255), WIDTH // 2, HEIGHT - 50)

        # Показываем количество активных шариков
        if len(game_state.balls) > 2:
            clone_text = f"Clones: {len(game_state.balls) - 2}"
            self.draw_text(clone_text, self.font_small, (200, 200, 200), WIDTH // 2, HEIGHT // 2 + 40)

        # Победный экран
        if game_state.winner and game_state.winner != "Draw!":
            winner_text = f"{game_state.winner} WINS!"
            self.draw_text(winner_text, self.font_large, (255, 215, 0), WIDTH/2, HEIGHT/2)
        elif game_state.winner == "Draw!":
            self.draw_text("DRAW!", self.font_large, (200, 200, 200), WIDTH/2, HEIGHT/2)

        return self.screen

    def draw_platforms(self, platforms):
        for p in platforms:
            health_percent = p.get_health_percent()
            health_color = (255, int(255 * health_percent), int(255 * health_percent))
            pygame.draw.rect(self.screen, health_color, p.rect)
            pygame.draw.rect(self.screen, PLATFORM_BORDER_COLOR, p.rect, 4)
            
            # HP текст
            hp_text = f"HP: {int(p.health)}"
            self.draw_text(hp_text, self.font_small, (0,0,0), p.rect.centerx, p.rect.centery)