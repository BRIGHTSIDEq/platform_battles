from .base_ball import Ball
import pygame
import math
import random

class OnePunchy(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=30, color=(255, 165, 0), name="OnePunchy", direction=direction, hit_sound=hit_sound)
        self.damage = 999999  # Huge damage - destroys everything in one hit
        self.vx = random.uniform(-0.8, 0.8)  # Very slow on X
        self.vy = 0
        self.gravity = 0.05  # Slow gravity
        self.max_speed = 1  # Very slow max speed
        self.hit_count = 0
        
    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        
        # New bounce logic: A powerful, fixed rebound after a hit.
        # This makes the ball bounce strongly regardless of its slow base speed.
        if self.direction == 'down':
            self.vy = -1200  # Strong upward bounce
        else:
            self.vy = 1200  # Strong downward bounce
        
    def draw(self, screen):
        # Draw fist inside ball
        center_x, center_y = self.rect.center
        
        # Main ball (orange)
        pygame.draw.circle(screen, self.color, (center_x, center_y), self.radius)
        pygame.draw.circle(screen, (200, 100, 0), (center_x, center_y), self.radius, 3)
        
        # Redraw the fist to be larger and more centered
        fist_color = (139, 69, 19)  # Brown skin color
        
        # Fist base (larger)
        fist_rect = pygame.Rect(center_x - 15, center_y - 10, 30, 20)
        pygame.draw.ellipse(screen, fist_color, fist_rect)
        
        # Knuckles (4 larger circles)
        knuckle_positions = [
            (center_x - 9, center_y - 3),
            (center_x - 3, center_y - 5),
            (center_x + 3, center_y - 5),
            (center_x + 9, center_y - 3)
        ]
        
        for pos in knuckle_positions:
            pygame.draw.circle(screen, (120, 60, 15), pos, 4)
            pygame.draw.circle(screen, (100, 50, 10), pos, 2)
        
        # Thumb (larger)
        thumb_pos = (center_x - 12, center_y + 6)
        pygame.draw.circle(screen, fist_color, thumb_pos, 5)
        pygame.draw.circle(screen, (120, 60, 15), thumb_pos, 3)
        
        # Power aura
        if self.hit_count > 0:
            aura_surf = pygame.Surface((self.radius*3, self.radius*3), pygame.SRCALPHA)
            pygame.draw.circle(aura_surf, (255, 215, 0, 30), (self.radius*1.5, self.radius*1.5), self.radius*1.5)
            screen.blit(aura_surf, (center_x - self.radius*1.5, center_y - self.radius*1.5))

    def get_stats(self):
        """Return OnePunchy specific statistics"""
        return {
            "Damage": "999999",
            "Speed": f"{abs(self.vx) + abs(self.vy):.1f}",
            "Hits": self.hit_count,
            "Power": "MAX"
        }