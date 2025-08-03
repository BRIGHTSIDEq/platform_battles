import pygame
from config import *

class Platform:
    def __init__(self, y, health, score):
        self.rect = pygame.Rect(0, y, WIDTH, PLATFORM_HEIGHT)
        self.max_health = health
        self.health = health
        self.score = score
        self.poisoned_damage = 0

    def take_damage(self, amount):
        self.health -= amount
        if self.health < 0:
            self.health = 0

    def get_health_percent(self):
        return self.health / self.max_health if self.max_health > 0 else 0

class GameState:
    def __init__(self, ball_top, ball_bottom):
        self.ball_top = ball_top
        self.ball_bottom = ball_bottom
        self.platforms_top = []
        self.platforms_bottom = []
        self.hit_events = []
        self.hit_effects = []  # Для визуальных эффектов ударов
        self.balls = [ball_top, ball_bottom]  # Для возможных дубликатов
        self.winner = None
        self._setup_platforms()

    def _setup_platforms(self):
        start_y_top = (HEIGHT // 2) - PLATFORM_GAP - PLATFORM_HEIGHT
        for score, health in sorted(PLATFORM_HEALTH.items()):
            self.platforms_top.append(Platform(start_y_top, health, score))
            start_y_top -= (PLATFORM_HEIGHT + PLATFORM_GAP)

        start_y_bottom = (HEIGHT // 2) + PLATFORM_GAP
        for score, health in sorted(PLATFORM_HEALTH.items()):
            self.platforms_bottom.append(Platform(start_y_bottom, health, score))
            start_y_bottom += (PLATFORM_HEIGHT + PLATFORM_GAP)
    
    def add_ball(self, ball):
        """Добавляет новый шарик в игру (для Duplicator)"""
        self.balls.append(ball)

    def update(self, frame_count):
        if self.winner:
            return

        # Обновляем все шары
        balls_to_remove = []
        for ball in self.balls:
            if ball.direction == 'down':
                ball.update(self.platforms_top, self, frame_count)
            else:
                ball.update(self.platforms_bottom, self, frame_count)
            
            # Проверяем, не вышел ли шарик за границы (для клонов)
            if (ball.rect.bottom < -100 or ball.rect.top > HEIGHT + 100 or
                ball.rect.right < -100 or ball.rect.left > WIDTH + 100):
                balls_to_remove.append(ball)
        
        # Удаляем шарики, которые вышли за границы
        for ball in balls_to_remove:
            if ball != self.ball_top and ball != self.ball_bottom:  # Не удаляем основные шарики
                self.balls.remove(ball)

        # Обновляем эффекты ударов
        self.hit_effects = [effect for effect in self.hit_effects if not effect.is_done()]
        for effect in self.hit_effects:
            effect.update()

        # Обновляем платформы, удаляем уничтоженные
        self.platforms_top = [p for p in self.platforms_top if p.health > 0]
        self.platforms_bottom = [p for p in self.platforms_bottom if p.health > 0]

        # Проверка победителя
        top_finished = all(p.health <= 0 for p in self.platforms_top)
        bottom_finished = all(p.health <= 0 for p in self.platforms_bottom)

        if top_finished and bottom_finished:
            self.winner = "Draw!"
        elif top_finished:
            self.winner = self.ball_top.name
        elif bottom_finished:
            self.winner = self.ball_bottom.name