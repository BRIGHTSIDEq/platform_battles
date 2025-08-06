# balls/ten_slammy.py
from .base_ball import Ball
import pygame

class TenSlammy(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=22, color=(255, 100, 0), name="TenSlammy", direction=direction, hit_sound=hit_sound)
        self.base_damage = 10
        self.hit_multiplier = 10
        self.damage = self.base_damage * self.hit_multiplier
        self.trail = []  # Positions for trail of 10 balls
        self.hit_count = 0

    def attack(self, platform, game_state, frame_count):
        # Main hit
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        self.base_damage += 1
        self.damage = self.base_damage * self.hit_multiplier
        
        # TenSlammy gets additional bounce from force of 10 balls
        self.vy *= 1.05  # Moderate additional acceleration from multiple hits

    def update(self, platforms, game_state, frame_count):
        # Standard update for main ball
        super().update(platforms, game_state, frame_count)

        # Update trail - add current position
        self.trail.append(self.rect.center)
        if len(self.trail) > self.hit_multiplier:
            self.trail.pop(0)

        # Additional "trail hits" - each ball in trail can attack
        for i, pos in enumerate(self.trail[:-1]):  # Exclude last position (main ball)
            trail_rect = pygame.Rect(pos[0] - self.radius, pos[1] - self.radius, self.radius * 2, self.radius * 2)
            for platform in platforms:
                if trail_rect.colliderect(platform.rect):
                    # Damage from trail ball = base damage (without multiplier)
                    platform.take_damage(self.base_damage)
                    game_state.hit_events.append(frame_count)
                    
                    # Add hit effect for trail ball
                    from balls.effects import HitEffect
                    hit_effect = HitEffect(pos, max_radius=20, duration=12, color=(255, 150, 50))
                    game_state.hit_effects.append(hit_effect)

    def draw(self, screen):
        # Draw trail of 10 balls
        for i, pos in enumerate(self.trail):
            if i == len(self.trail) - 1:
                # Main ball - draw normally
                super().draw(screen)
                
                # Add glow to main ball
                glow_surf = pygame.Surface((self.radius*2.3, self.radius*2.3), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (255, 150, 0, 70), (self.radius*1.15, self.radius*1.15), self.radius*1.15)
                screen.blit(glow_surf, (pos[0] - self.radius*1.15, pos[1] - self.radius*1.15))
            else:
                # Trail balls
                trail_index = len(self.trail) - 1 - i
                alpha = max(40, 255 - trail_index * 30)  # Transparency decreases for older positions
                radius = max(6, self.radius - trail_index * 1)  # Size decreases
                
                # Create surface with alpha channel
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                
                # Color varies from orange to red
                color_shift = trail_index * 10
                trail_color = (255, max(100 - color_shift, 50), 0, alpha)
                pygame.draw.circle(surf, trail_color, (radius, radius), radius)
                
                # Inner bright circle
                if radius > 3:
                    inner_radius = radius - 1
                    inner_color = (255, max(150 - color_shift, 100), 50, alpha)
                    pygame.draw.circle(surf, inner_color, (radius, radius), inner_radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
    
    def get_stats(self):
        """Return TenSlammy specific statistics"""
        return {
            "Base DMG": self.base_damage,
            "Total DMG": self.damage,
            "Multiplier": f"x{self.hit_multiplier}",
            "Hits": self.hit_count
        }