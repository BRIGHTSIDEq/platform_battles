# balls/ten_slammy.py
from .base_ball import Ball
import pygame

class TenSlammy(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=22, color=(255, 100, 0), name="TenSlammy", direction=direction, hit_sound=hit_sound)
        self.base_damage = 1
        self.hit_multiplier = 10
        self.damage = self.base_damage * self.hit_multiplier
        self.trail = []  # Позиции для трейла из 10 шариков
        self.hit_count = 0

    def attack(self, platform, game_state, frame_count):
        # Основной удар
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        self.base_damage += 1
        self.damage = self.base_damage * self.hit_multiplier
        
        # TenSlammy получает дополнительный отскок от силы 10 шариков
        self.vy *= 1.1  # Дополнительное ускорение от множественных ударов

    def update(self, platforms, game_state, frame_count):
        # Стандартный апдейт для главного шарика
        super().update(platforms, game_state, frame_count)

        # Обновляем трейл - добавляем текущую позицию
        self.trail.append(self.rect.center)
        if len(self.trail) > self.hit_multiplier:
            self.trail.pop(0)

        # Дополнительные "удары следов" - каждый шарик в трейле может атаковать
        for i, pos in enumerate(self.trail[:-1]):  # Исключаем последнюю позицию (главный шарик)
            trail_rect = pygame.Rect(pos[0] - self.radius, pos[1] - self.radius, self.radius * 2, self.radius * 2)
            for platform in platforms:
                if trail_rect.colliderect(platform.rect):
                    # Урон от трейл-шарика = базовый урон (без множителя)
                    platform.take_damage(self.base_damage)
                    game_state.hit_events.append(frame_count)
                    
                    # Добавляем эффект удара для трейл-шарика
                    from balls.effects import HitEffect
                    hit_effect = HitEffect(pos, max_radius=25, duration=15, color=(255, 150, 50))
                    game_state.hit_effects.append(hit_effect)

    def draw(self, screen):
        # Рисуем трейл из 10 шариков
        for i, pos in enumerate(self.trail):
            if i == len(self.trail) - 1:
                # Главный шарик - рисуем обычно
                super().draw(screen)
                
                # Добавляем свечение к главному шарику
                glow_surf = pygame.Surface((self.radius*2.5, self.radius*2.5), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (255, 150, 0, 80), (self.radius*1.25, self.radius*1.25), self.radius*1.25)
                screen.blit(glow_surf, (pos[0] - self.radius*1.25, pos[1] - self.radius*1.25))
            else:
                # Трейл-шарики
                trail_index = len(self.trail) - 1 - i
                alpha = max(50, 255 - trail_index * 25)  # Прозрачность уменьшается для более старых позиций
                radius = max(8, self.radius - trail_index * 1)  # Размер уменьшается
                
                # Создаём поверхность с альфа-каналом
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                
                # Цвет варьируется от оранжевого до красного
                color_shift = trail_index * 15
                trail_color = (255, max(100 - color_shift, 50), 0, alpha)
                pygame.draw.circle(surf, trail_color, (radius, radius), radius)
                
                # Внутренний яркий круг
                if radius > 4:
                    inner_radius = radius - 2
                    inner_color = (255, max(150 - color_shift, 100), 50, alpha)
                    pygame.draw.circle(surf, inner_color, (radius, radius), inner_radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Показываем урон главного шарика
        if len(self.trail) > 0:
            center_x, center_y = self.trail[-1]
            font = pygame.font.Font(None, 18)
            text = font.render(f"{self.base_damage}x{self.hit_multiplier}", True, (255, 255, 255))
            text_rect = text.get_rect(center=(center_x, center_y + self.radius + 15))
            
            # Подложка для текста
            pygame.draw.rect(screen, (0, 0, 0, 150), text_rect.inflate(4, 2))
            screen.blit(text, text_rect)