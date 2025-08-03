# balls/speedyslam.py
from .base_ball import Ball
import pygame
import random

class SpeedySlam(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=18, color=(255, 50, 50), name="SpeedySlam", direction=direction, hit_sound=hit_sound)
        self.base_damage = 1
        self.damage = self.base_damage
        self.speed_multiplier = 1.1  # Ускорение после удара
        self.max_speed = 15  # Максимальная скорость
        self.speed_trail = []  # для визуального эффекта скорости
        self.hit_count = 0

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        
        # Увеличиваем скорость и урон после каждого удара
        self.vy *= self.speed_multiplier if abs(self.vy) < self.max_speed else 1
        self.vx *= self.speed_multiplier if abs(self.vx) < self.max_speed else 1
        
        self.base_damage += 1
        self.damage = self.base_damage

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        
        # Обновляем след скорости
        self.speed_trail.append(self.rect.center)
        if len(self.speed_trail) > 8:
            self.speed_trail.pop(0)

    def draw(self, screen):
        # Рисуем след скорости
        for i, pos in enumerate(self.speed_trail):
            if i < len(self.speed_trail) - 1:  # Не рисуем для текущей позиции
                alpha = max(30, 255 - i * 30)
                radius = max(2, self.radius - i * 2)
                
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                # Красный след с градиентом
                trail_color = (255, max(50, 200 - i * 25), max(50, 200 - i * 25), alpha)
                pygame.draw.circle(surf, trail_color, (radius, radius), radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Рисуем основной шарик
        super().draw(screen)
        
        # Добавляем эффект скорости
        center_x, center_y = self.rect.center
        
        # Огненное свечение (интенсивность зависит от скорости)
        speed = abs(self.vx) + abs(self.vy)
        glow_intensity = min(100, int(speed * 8))
        
        if glow_intensity > 20:
            glow_surf = pygame.Surface((self.radius*3, self.radius*3), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 100, 0, glow_intensity), (self.radius*1.5, self.radius*1.5), self.radius*1.5)
            screen.blit(glow_surf, (center_x - self.radius*1.5, center_y - self.radius*1.5))
        
        # Показываем скорость в центре
        if self.hit_count > 0:
            font = pygame.font.Font(None, 16)
            text = font.render(f"{self.hit_count}", True, (255, 255, 255))
            text_rect = text.get_rect(center=(center_x, center_y))
            screen.blit(text, text_rect)