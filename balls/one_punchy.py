from .base_ball import Ball
import pygame
import math
import random

class OnePunchy(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=30, color=(255, 165, 0), name="One Punchy", direction=direction, hit_sound=hit_sound)
        self.damage = 999999  # Огромный урон - ломает всё с одного удара
        self.vx = random.uniform(-1, 1)  # Очень медленный по X
        self.vy = 0
        self.gravity = 0.3  # Медленная гравитация
        
    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        # OnePunchy получает слабый отскок из-за огромной силы удара
        self.vy *= 0.9  # Меньше отскок, так как вся энергия идёт в разрушение
        
    def draw(self, screen):
        # Рисуем кулак внутри шарика
        center_x, center_y = self.rect.center
        
        # Основной шарик (оранжевый)
        pygame.draw.circle(screen, self.color, (center_x, center_y), self.radius)
        pygame.draw.circle(screen, (200, 100, 0), (center_x, center_y), self.radius, 3)
        
        # Рисуем кулак
        fist_color = (139, 69, 19)  # Коричневый цвет кожи
        
        # Основа кулака
        fist_rect = pygame.Rect(center_x - 12, center_y - 8, 24, 16)
        pygame.draw.ellipse(screen, fist_color, fist_rect)
        
        # Костяшки (4 маленьких круга)
        knuckle_positions = [
            (center_x - 8, center_y - 2),
            (center_x - 3, center_y - 4),
            (center_x + 2, center_y - 4),
            (center_x + 7, center_y - 2)
        ]
        
        for pos in knuckle_positions:
            pygame.draw.circle(screen, (120, 60, 15), pos, 3)
            pygame.draw.circle(screen, (100, 50, 10), pos, 2)
        
        # Большой палец
        thumb_pos = (center_x - 10, center_y + 4)
        pygame.draw.circle(screen, fist_color, thumb_pos, 4)
        pygame.draw.circle(screen, (120, 60, 15), thumb_pos, 3)