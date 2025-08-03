from .base_ball import Ball
import pygame
import random

class Duplicator(Ball):
    def __init__(self, x, y, direction, hit_sound=None, is_clone=False, hit_count=0):
        super().__init__(x, y, radius=20, color=(128, 0, 128), name="Duplicator", direction=direction, hit_sound=hit_sound)
        self.damage = 5  # Постоянный урон 5
        self.hit_count = hit_count
        self.is_clone = is_clone
        self.gravity = 0.6
        self.attack_cooldown = 5  # задержка между атаками в кадрах
        self.attack_timer = 0
        self.clone_trail = []  # для визуального эффекта

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        self.attack_timer += 1
        
        # Обновляем след для визуального эффекта
        self.clone_trail.append(self.rect.center)
        if len(self.clone_trail) > 5:
            self.clone_trail.pop(0)

    def attack(self, platform, game_state, frame_count):
        if self.attack_timer < self.attack_cooldown:
            return  # слишком часто атаковать нельзя

        self.attack_timer = 0
        self.hit_count += 1

        super().attack(platform, game_state, frame_count)
        
        # Duplicator получает стандартный сильный отскок
        # (базовый отскок уже применён в base_ball.py)

        # Каждые 5 ударов создаём клона
        if self.hit_count % 5 == 0:
            # Создаём клона рядом с текущим шариком
            clone_x = self.rect.x + random.randint(-50, 50)
            clone_y = self.rect.y + random.randint(-30, 30)
            
            # Убеждаемся что клон не выходит за границы
            clone_x = max(30, min(clone_x, 720 - 30))
            clone_y = max(30, min(clone_y, 1280 - 30))
            
            clone = Duplicator(
                clone_x, clone_y, 
                self.direction, 
                self.hit_sound, 
                is_clone=True, 
                hit_count=self.hit_count // 2  # Клон наследует половину опыта
            )
            
            # Клон получает похожие характеристики + дополнительную скорость от клонирования
            clone.vx = self.vx + random.uniform(-2, 2)
            clone.vy = self.vy * 1.2  # Клон получает дополнительную энергию
            
            game_state.add_ball(clone)

    def draw(self, screen):
        # Рисуем след для визуального эффекта
        for i, pos in enumerate(self.clone_trail):
            if i < len(self.clone_trail) - 1:  # Не рисуем для текущей позиции
                alpha = max(50, 200 - i * 40)
                radius = max(3, self.radius - i * 3)
                
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                trail_color = (128 + i * 20, 0, 128 + i * 20, alpha)
                pygame.draw.circle(surf, trail_color, (radius, radius), radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Рисуем основной шарик
        super().draw(screen)
        
        # Добавляем магический эффект
        center_x, center_y = self.rect.center
        
        # Фиолетовое свечение
        glow_surf = pygame.Surface((self.radius*2.2, self.radius*2.2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (128, 0, 128, 70), (self.radius*1.1, self.radius*1.1), self.radius*1.1)
        screen.blit(glow_surf, (center_x - self.radius*1.1, center_y - self.radius*1.1))
        
        # Магические искры
        import math
        for i in range(4):
            angle = (i * 90 + self.hit_count * 5) % 360
            spark_x = center_x + (self.radius - 5) * math.cos(math.radians(angle))
            spark_y = center_y + (self.radius - 5) * math.sin(math.radians(angle))
            pygame.draw.circle(screen, (200, 100, 200), (int(spark_x), int(spark_y)), 2)
        
        # Показываем количество клонов в центре
        if hasattr(self, 'hit_count') and self.hit_count > 0:
            font = pygame.font.Font(None, 20)
            text = font.render(str(self.hit_count), True, (255, 255, 255))
            text_rect = text.get_rect(center=(center_x, center_y))
            screen.blit(text, text_rect)