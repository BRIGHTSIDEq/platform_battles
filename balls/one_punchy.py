from .base_ball import Ball
import pygame

class OnePunchy(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=25, color=(255, 0, 0), name="One Punchy", direction=direction, hit_sound=hit_sound)
        self.damage = 1000000
        self.vx = 1.5 if direction == 'down' else -1.5  # маленькая скорость по X
        self.vy = 0
        try:
            self.texture = pygame.image.load("assets/balls/punchy.png").convert_alpha()
        except Exception as e:
            print(f"Не удалось загрузить текстуру кулака: {e}")
            self.texture = None
