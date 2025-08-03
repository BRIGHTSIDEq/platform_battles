from .base_ball import Ball
import pygame
from config import FPS  # импортируем FPS из конфига

class Poisony(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=20, color=(0, 200, 0), name="Poisony", direction=direction, hit_sound=hit_sound)
        self.damage = 1
        self.toxic_stacks = 0
        self.toxic_damage_per_sec = 10
        self.last_toxic_tick = 0
        self.platforms_poisoned = set()

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.toxic_stacks += 1
        self.platforms_poisoned.add(platform)

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        if frame_count % FPS == 0:
            for platform in list(self.platforms_poisoned):
                if platform.health > 0:
                    poison_damage = self.toxic_stacks * self.toxic_damage_per_sec
                    platform.take_damage(poison_damage)
                    game_state.hit_events.append(frame_count)
                else:
                    self.platforms_poisoned.remove(platform)
