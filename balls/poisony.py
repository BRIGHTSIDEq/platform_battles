from .base_ball import Ball
import pygame
import random
from config import FPS

class PoisonDot:
    def __init__(self, pos, max_age=300):  # 5 секунд при 60 FPS
        self.pos = pos
        self.age = 0
        self.max_age = max_age
        self.radius = random.randint(2, 4)
        
    def update(self):
        self.age += 1
        
    def draw(self, screen):
        if self.age >= self.max_age:
            return
        
        # Прозрачность уменьшается со временем
        alpha = int(255 * (1 - self.age / self.max_age))
        
        # Создаём зелёную точку
        surf = pygame.Surface((self.radius*2, self.radius*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (0, 255, 0, alpha), (self.radius, self.radius), self.radius)
        pygame.draw.circle(surf, (0, 200, 0, alpha), (self.radius, self.radius), self.radius//2)
        
        screen.blit(surf, (self.pos[0] - self.radius, self.pos[1] - self.radius))
        
    def is_expired(self):
        return self.age >= self.max_age

class Poisony(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=20, color=(0, 200, 0), name="Poisony", direction=direction, hit_sound=hit_sound)
        self.damage = 1  # Базовый урон всегда 1
        self.poison_stacks = {}  # Словарь platform -> количество стаков яда
        self.poison_damage_per_stack = 2  # Урон за стак яда в секунду
        self.poison_dots = []  # Визуальные точки яда
        self.last_poison_tick = 0

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        
        # Увеличиваем стаки яда для этой платформы
        if platform not in self.poison_stacks:
            self.poison_stacks[platform] = 0
        self.poison_stacks[platform] += 1
        
        # Добавляем визуальную точку яда
        poison_pos = (
            self.rect.centerx + random.randint(-10, 10),
            self.rect.centery + random.randint(-10, 10)
        )
        self.poison_dots.append(PoisonDot(poison_pos))

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        
        # Обновляем точки яда
        self.poison_dots = [dot for dot in self.poison_dots if not dot.is_expired()]
        for dot in self.poison_dots:
            dot.update()
        
        # Каждую секунду наносим урон ядом
        if frame_count % FPS == 0:
            platforms_to_remove = []
            for platform, stacks in self.poison_stacks.items():
                if platform.health > 0:
                    poison_damage = stacks * self.poison_damage_per_stack
                    platform.take_damage(poison_damage)
                    game_state.hit_events.append(frame_count)
                    
                    # Добавляем визуальные эффекты при тике яда
                    for _ in range(min(3, stacks)):
                        poison_pos = (
                            platform.rect.centerx + random.randint(-50, 50),
                            platform.rect.centery + random.randint(-10, 10)
                        )
                        self.poison_dots.append(PoisonDot(poison_pos, max_age=60))
                else:
                    platforms_to_remove.append(platform)
            
            # Удаляем мёртвые платформы из словаря
            for platform in platforms_to_remove:
                del self.poison_stacks[platform]

    def draw(self, screen):
        # Рисуем основной шарик
        super().draw(screen)
        
        # Добавляем ядовитое свечение
        center_x, center_y = self.rect.center
        
        # Внешнее зелёное свечение
        glow_surf = pygame.Surface((self.radius*2.5, self.radius*2.5), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (0, 255, 0, 80), (self.radius*1.25, self.radius*1.25), self.radius*1.25)
        screen.blit(glow_surf, (center_x - self.radius*1.25, center_y - self.radius*1.25))
        
        # Ядовитые пузырьки внутри
        for i in range(3):
            bubble_x = center_x + random.randint(-self.radius//2, self.radius//2)
            bubble_y = center_y + random.randint(-self.radius//2, self.radius//2)
            bubble_radius = random.randint(2, 4)
            pygame.draw.circle(screen, (100, 255, 100), (bubble_x, bubble_y), bubble_radius)
        
        # Рисуем все точки яда
        for dot in self.poison_dots:
            dot.draw(screen)