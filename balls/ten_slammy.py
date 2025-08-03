# balls/ten_slammy.py
from .base_ball import Ball
import pygame

class TenSlammy(Ball):
    def __init__(self, x, y, radius, color, name, direction, hit_sound=None):
        super().__init__(x, y, radius, color, name, direction, hit_sound=hit_sound)
        self.base_damage = 10
        self.hit_multiplier = 10
        self.damage = self.base_damage * self.hit_multiplier
        self.trail = []

    def attack(self, platform, game_state, frame_count):
        # Основной удар
        super().attack(platform, game_state, frame_count)
        self.base_damage += 1
        self.damage = self.base_damage * self.hit_multiplier

    def update(self, platforms, game_state, frame_count):
        # Стандартный апдейт
        super().update(platforms, game_state, frame_count)

        # Обновляем trail
        self.trail.append(self.rect.center)
        if len(self.trail) > self.hit_multiplier:
            self.trail.pop(0)

        # Дополнительные "удары следов"
        for pos in self.trail:
            trail_rect = pygame.Rect(pos[0] - self.radius, pos[1] - self.radius, self.radius * 2, self.radius * 2)
            for platform in platforms:
                if trail_rect.colliderect(platform.rect):
                    platform.take_damage(self.base_damage)
                    game_state.hit_events.append(frame_count)

    def draw(self, screen):
        for i, pos in enumerate(reversed(self.trail)):
            if i % 2 == 0:
                alpha = 255 - int((i / len(self.trail)) * 200)
                if alpha > 0:
                    s = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
                    pygame.draw.circle(s, (*self.color, alpha), (self.radius, self.radius), self.radius)
                    screen.blit(s, (pos[0] - self.radius, pos[1] - self.radius))
        super().draw(screen)
