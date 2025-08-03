# balls/speedyslam.py
from .base_ball import Ball

class SpeedySlam(Ball):
    def __init__(self, x, y, radius, color, name, direction, hit_sound=None):
        super().__init__(x, y, radius, color, name, direction, hit_sound=hit_sound)
        self.base_damage = 1
        self.damage = self.base_damage
        self.speed_multiplier = 1.04# Немного ускоряем после удара

    def attack(self, platform, game_state, frame_count):
        # Используем базовую атаку для регистрации удара и звука
        super().attack(platform, game_state, frame_count)
        # Увеличиваем скорость и урон после каждого удара
        self.vy *= self.speed_multiplier # Увеличиваем скорость отскока
        self.base_damage += 1
        self.damage = self.base_damage