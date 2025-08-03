# balls/effects.py

import pygame
import math
import random

class HitEffect:
    def __init__(self, pos, max_radius=50, duration=15, color=(255, 220, 120)):
        self.pos = pos
        self.max_radius = max_radius
        self.duration = duration
        self.age = 0
        self.color = color
        self.particles = []
        
        # Создаём частицы для более красивого эффекта
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            self.particles.append({
                'x': pos[0],
                'y': pos[1],
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'life': duration
            })

    def update(self):
        self.age += 1
        
        # Обновляем частицы
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vx'] *= 0.95  # Замедление
            particle['vy'] *= 0.95
            particle['life'] -= 1

    def draw(self, screen):
        if self.age >= self.duration:
            return
            
        progress = self.age / self.duration
        
        # Основной расширяющийся круг
        radius = int(self.max_radius * progress)
        alpha = int(255 * (1 - progress) * 0.8)
        
        if alpha > 0 and radius > 0:
            surface = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
            
            # Внешний круг
            pygame.draw.circle(
                surface,
                (*self.color, alpha // 3),
                (radius * 2, radius * 2),
                radius
            )
            
            # Внутренний яркий круг
            inner_radius = max(1, radius // 2)
            pygame.draw.circle(
                surface,
                (*self.color, alpha),
                (radius * 2, radius * 2),
                inner_radius
            )
            
            screen.blit(surface, (self.pos[0] - radius * 2, self.pos[1] - radius * 2))
        
        # Рисуем частицы
        for particle in self.particles:
            if particle['life'] > 0:
                particle_alpha = int(255 * (particle['life'] / self.duration))
                if particle_alpha > 0:
                    particle_surf = pygame.Surface((6, 6), pygame.SRCALPHA)
                    pygame.draw.circle(
                        particle_surf,
                        (*self.color, particle_alpha),
                        (3, 3),
                        3
                    )
                    screen.blit(particle_surf, (int(particle['x']) - 3, int(particle['y']) - 3))

    def is_done(self):
        return self.age >= self.duration

class PoisonEffect:
    """Специальный эффект для ядовитых ударов"""
    def __init__(self, pos, duration=30):
        self.pos = pos
        self.duration = duration
        self.age = 0
        self.bubbles = []
        
        # Создаём ядовитые пузырьки
        for _ in range(6):
            self.bubbles.append({
                'x': pos[0] + random.randint(-20, 20),
                'y': pos[1] + random.randint(-20, 20),
                'radius': random.randint(3, 8),
                'life': duration + random.randint(-5, 5)
            })
    
    def update(self):
        self.age += 1
        for bubble in self.bubbles:
            bubble['y'] -= 1  # Пузырьки поднимаются вверх
            bubble['life'] -= 1
    
    def draw(self, screen):
        for bubble in self.bubbles:
            if bubble['life'] > 0:
                alpha = int(255 * (bubble['life'] / self.duration))
                if alpha > 0:
                    surf = pygame.Surface((bubble['radius']*2, bubble['radius']*2), pygame.SRCALPHA)
                    pygame.draw.circle(surf, (0, 255, 0, alpha), (bubble['radius'], bubble['radius']), bubble['radius'])
                    pygame.draw.circle(surf, (100, 255, 100, alpha), (bubble['radius'], bubble['radius']), bubble['radius']//2)
                    screen.blit(surf, (int(bubble['x']) - bubble['radius'], int(bubble['y']) - bubble['radius']))
    
    def is_done(self):
        return all(bubble['life'] <= 0 for bubble in self.bubbles)

class LaserHitEffect:
    """Специальный эффект для лазерных ударов"""
    def __init__(self, pos, duration=20):
        self.pos = pos
        self.duration = duration
        self.age = 0
        
    def update(self):
        self.age += 1
        
    def draw(self, screen):
        if self.age >= self.duration:
            return
            
        progress = self.age / self.duration
        alpha = int(255 * (1 - progress))
        
        # Крестообразная вспышка
        size = int(30 * (1 - progress))
        if size > 0 and alpha > 0:
            # Горизонтальная линия
            surf_h = pygame.Surface((size*2, 6), pygame.SRCALPHA)
            pygame.draw.rect(surf_h, (255, 100, 100, alpha), (0, 0, size*2, 6))
            screen.blit(surf_h, (self.pos[0] - size, self.pos[1] - 3))
            
            # Вертикальная линия
            surf_v = pygame.Surface((6, size*2), pygame.SRCALPHA)
            pygame.draw.rect(surf_v, (255, 100, 100, alpha), (0, 0, 6, size*2))
            screen.blit(surf_v, (self.pos[0] - 3, self.pos[1] - size))
    
    def is_done(self):
        return self.age >= self.duration