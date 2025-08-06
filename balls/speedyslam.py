# balls/speedyslam.py
from .base_ball import Ball
import pygame
import random
import math

class SpeedySlam(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=18, color=(255, 50, 50), name="SpeedySlam", direction=direction, hit_sound=hit_sound)
        self.base_damage = 1
        self.damage = self.base_damage
        self.speed_multiplier = 1.02  # More controlled acceleration
        self.max_speed = 150  # Higher max speed for SpeedySlam
        self.speed_trail = []  # for visual effect
        self.hit_count = 0
        self.current_speed = 0

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        
        # Increase speed and damage after each hit
        if abs(self.vy) < self.max_speed:
            self.vy *= self.speed_multiplier
        if abs(self.vx) < self.max_speed:
            self.vx *= self.speed_multiplier
        
        self.base_damage += 1
        self.damage = self.base_damage

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        
        # Calculate current speed for display
        self.current_speed = abs(self.vx) + abs(self.vy)
        
        # Update speed trail
        self.speed_trail.append(self.rect.center)
        if len(self.speed_trail) > 6:
            self.speed_trail.pop(0)

    def draw(self, screen):
        # Draw speed trail
        for i, pos in enumerate(self.speed_trail):
            if i < len(self.speed_trail) - 1:  # Don't draw for current position
                alpha = max(30, 255 - i * 40)
                radius = max(2, self.radius - i * 2)
                
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                # Red trail with gradient
                trail_color = (255, max(50, 200 - i * 25), max(50, 200 - i * 25), alpha)
                pygame.draw.circle(surf, trail_color, (radius, radius), radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Draw main ball
        super().draw(screen)
        
        # Add speed effect based on current speed
        center_x, center_y = self.rect.center
        
        # Fire glow (intensity depends on speed)
        glow_intensity = min(80, int(self.current_speed * 6))
        
        if glow_intensity > 10:
            glow_surf = pygame.Surface((self.radius*2.5, self.radius*2.5), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 100, 0, glow_intensity), (self.radius*1.25, self.radius*1.25), self.radius*1.25)
            screen.blit(glow_surf, (center_x - self.radius*1.25, center_y - self.radius*1.25))
        
        # Speed sparks
        if self.current_speed > 4:
            for i in range(3):
                angle = random.uniform(0, 2 * math.pi)
                spark_distance = self.radius + random.randint(2, 8)
                spark_x = center_x + spark_distance * math.cos(angle)
                spark_y = center_y + spark_distance * math.sin(angle)
                pygame.draw.circle(screen, (255, 200, 0), (int(spark_x), int(spark_y)), 1)

    def get_stats(self):
        """Return SpeedySlam specific statistics"""
        return {
            "Damage": self.damage,
            "Speed": f"{self.current_speed:.1f}",
            "Hits": self.hit_count,
            "Max Speed": f"{self.max_speed}"
        }