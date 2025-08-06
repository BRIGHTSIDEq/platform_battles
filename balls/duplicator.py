from .base_ball import Ball
import pygame
import random
import math
from config import WIDTH, HEIGHT

class Duplicator(Ball):
    def __init__(self, x, y, direction, hit_sound=None, is_clone=False, hit_count=0):
        super().__init__(x, y, radius=20, color=(128, 0, 128), name="Duplicator", direction=direction, hit_sound=hit_sound)
        self.damage = 3  # Moderate damage
        self.hit_count = hit_count
        self.is_clone = is_clone
        self.gravity = 0.4
        self.attack_cooldown = 8  # Longer cooldown between attacks
        self.attack_timer = 0
        self.clone_trail = []  # for visual effect

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        self.attack_timer += 1
        
        # Update trail for visual effect
        self.clone_trail.append(self.rect.center)
        if len(self.clone_trail) > 4:
            self.clone_trail.pop(0)

    def attack(self, platform, game_state, frame_count):
        if self.attack_timer < self.attack_cooldown:
            return  # Can't attack too frequently

        self.attack_timer = 0
        self.hit_count += 1

        super().attack(platform, game_state, frame_count)
        
        # Every 5 hits create a clone
        if self.hit_count > 0 and self.hit_count % 5 == 0:
            # Create clone near the current ball to avoid collision bugs
            clone_spawn_direction = random.choice([-1, 1])
            clone_x = self.rect.centerx + (self.radius * 2 * clone_spawn_direction)
            clone_y = self.rect.centery
            
            # Ensure clone doesn't go out of bounds
            clone_x = max(self.radius, min(clone_x, WIDTH - self.radius))
            
            clone = Duplicator(
                clone_x, clone_y, 
                self.direction, 
                self.hit_sound, 
                is_clone=True,
                hit_count=self.hit_count # Clone inherits hit count to continue duplicating
            )
            
            # **FIX**: Ensure the clone inherits all physics properties from the parent
            clone.damage = self.damage
            clone.gravity = self.gravity
            clone.max_speed = self.max_speed
            clone.bounce_damping = self.bounce_damping
            clone.min_bounce_speed = self.min_bounce_speed
            
            # Clone gets similar velocity + some random deviation
            clone.vx = self.vx * 0.8 + random.uniform(-1, 1)
            clone.vy = self.vy * -0.5  # Give it a small bounce
            
            game_state.add_ball(clone)

    def draw(self, screen):
        # Draw trail for visual effect
        for i, pos in enumerate(self.clone_trail):
            if i < len(self.clone_trail) - 1:
                alpha = max(40, 200 - i * 50)
                radius = max(3, self.radius - i * 3)
                
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                trail_color = (128 + i * 15, 0, 128 + i * 15, alpha)
                pygame.draw.circle(surf, trail_color, (radius, radius), radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Draw main ball
        super().draw(screen)
        
        # Add magical effect
        center_x, center_y = self.rect.center
        
        # Purple glow
        glow_surf = pygame.Surface((self.radius*2.1, self.radius*2.1), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (128, 0, 128, 60), (self.radius*1.05, self.radius*1.05), self.radius*1.05)
        screen.blit(glow_surf, (center_x - self.radius*1.05, center_y - self.radius*1.05))
        
        # Magical sparks
        if self.hit_count > 0:
            for i in range(2):
                angle = (i * 180 + self.hit_count * 3) % 360
                spark_x = center_x + (self.radius - 3) * math.cos(math.radians(angle))
                spark_y = center_y + (self.radius - 3) * math.sin(math.radians(angle))
                pygame.draw.circle(screen, (200, 100, 200), (int(spark_x), int(spark_y)), 2)
    
    def get_stats(self):
        """Return Duplicator specific statistics"""
        return {
            "Damage": self.damage,
            "Hits": self.hit_count,
            "Clone In": f"{5 - (self.hit_count % 5) if self.hit_count % 5 != 0 else 5}",
            "Is Clone": "Yes" if self.is_clone else "No"
        }