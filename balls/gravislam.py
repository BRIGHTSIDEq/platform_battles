from .base_ball import Ball
import pygame
import math

class Gravislam(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=25, color=(255, 255, 0), name="Gravislam", direction=direction, hit_sound=hit_sound)
        self.gravity = 0.6
        self.base_gravity = 0.6
        self.damage = 1
        self.hit_count = 0
        self.echo_positions = []
        self.echo_timer = 0

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        self.damage += 2  # Урон растёт быстрее
        
        # Увеличиваем гравитацию с каждым ударом (присасывание)
        self.gravity = self.base_gravity + self.hit_count * 0.2
        
        # Для Gravislam уменьшаем отскок, так как он должен "присасываться"
        # Переопределяем отскок после базовой атаки
        self.vy *= 0.7  # Уменьшаем отскок для эффекта присасывания
        
        # Добавляем позицию для эффекта эхо
        self.echo_positions.append(self.rect.center)
        if len(self.echo_positions) > 8:  # Больше эхо-следов
            self.echo_positions.pop(0)

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        
        # Постоянно обновляем эхо-позиции
        self.echo_timer += 1
        if self.echo_timer % 3 == 0:  # Каждые 3 кадра добавляем эхо
            self.echo_positions.append(self.rect.center)
            if len(self.echo_positions) > 12:
                self.echo_positions.pop(0)

    def draw(self, screen):
        # Рисуем эхо-эффект
        for i, pos in enumerate(self.echo_positions):
            if i < len(self.echo_positions) - 1:  # Не рисуем эхо для текущей позиции
                # Чем старше эхо, тем прозрачнее
                alpha = max(30, 255 - i * 25)
                radius = max(5, self.radius - i * 2)
                
                # Создаём поверхность с альфа-каналом
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                
                # Рисуем жёлтое эхо с градиентом
                color_intensity = max(100, 255 - i * 20)
                echo_color = (color_intensity, color_intensity, 0, alpha)
                pygame.draw.circle(surf, echo_color, (radius, radius), radius)
                
                # Внутренний светящийся круг
                if radius > 3:
                    inner_radius = max(1, radius - 3)
                    inner_color = (255, 255, 150, alpha)
                    pygame.draw.circle(surf, inner_color, (radius, radius), inner_radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Рисуем основной шарик
        super().draw(screen)
        
        # Добавляем светящийся эффект к основному шарику
        center_x, center_y = self.rect.center
        
        # Внешнее свечение
        glow_surf = pygame.Surface((self.radius*3, self.radius*3), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 255, 0, 60), (self.radius*1.5, self.radius*1.5), self.radius*1.5)
        screen.blit(glow_surf, (center_x - self.radius*1.5, center_y - self.radius*1.5))
        
        # Внутреннее ядро
        pygame.draw.circle(screen, (255, 255, 200), (center_x, center_y), self.radius//2)