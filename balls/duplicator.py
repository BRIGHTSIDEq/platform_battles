from .base_ball import Ball

class Duplicator(Ball):
    def __init__(self, x, y, direction, hit_sound=None, is_clone=False, hit_count=0):
        super().__init__(x, y, radius=20, color=(128, 0, 128), name="Duplicator", direction=direction, hit_sound=hit_sound)
        self.damage = 1
        self.hit_count = hit_count
        self.is_clone = is_clone
        self.gravity = 0.6
        self.attack_cooldown = 10  # задержка между атаками в кадрах
        self.attack_timer = 0

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        self.attack_timer += 1

    def attack(self, platform, game_state, frame_count):
        if self.attack_timer < self.attack_cooldown:
            return  # слишком часто атаковать нельзя

        self.attack_timer = 0
        self.hit_count += 1
        self.damage = 1 + self.hit_count * 0.5

        super().attack(platform, game_state, frame_count)

        if self.hit_count % 10 == 0:
            clone = Duplicator(self.rect.x, self.rect.y, self.direction, self.hit_sound, is_clone=True, hit_count=self.hit_count)
            game_state.add_ball(clone)  # Метод должен быть реализован в game_state для добавления новых шариков
