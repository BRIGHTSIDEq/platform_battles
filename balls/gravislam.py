from .base_ball import Ball
import pygame
import math

class Gravislam(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=25, color=(255, 255, 0), name="Gravislam", direction=direction, hit_sound=hit_sound)
        self.gravity = 0.3
        self.base_gravity = 0.5
        self.damage = 2 # Damage is always 1
        self.hit_count = 0
        self.echo_positions = []
        self.echo_timer = 0
        self.gravity_effect = 0

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        # self.damage += 2 # <-- This line has been removed to keep damage at 1.
        
        # Increase gravity with each hit (gravitational pull effect)
        self.gravity_effect += 0.01
        self.gravity = self.base_gravity + self.gravity_effect
        
        # For Gravislam reduce bounce to create "gravitational pull" effect
        self.vy *= 0.6  # Reduced bounce for gravitational effect
        
        # Add position for echo effect
        self.echo_positions.append(self.rect.center)
        if len(self.echo_positions) > 6:  # Fewer echo trails
            self.echo_positions.pop(0)

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        
        # Constantly update echo positions
        self.echo_timer += 1
        if self.echo_timer % 4 == 0:  # Every 4 frames add echo
            self.echo_positions.append(self.rect.center)
            if len(self.echo_positions) > 8:
                self.echo_positions.pop(0)

    def draw(self, screen):
        # Draw echo effect
        for i, pos in enumerate(self.echo_positions):
            if i < len(self.echo_positions) - 1:
                alpha = max(30, 200 - i * 30)
                radius = max(5, self.radius - i * 2)
                
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                
                color_intensity = max(100, 255 - i * 25)
                echo_color = (color_intensity, color_intensity, 0, alpha)
                pygame.draw.circle(surf, echo_color, (radius, radius), radius)
                
                if radius > 3:
                    inner_radius = max(1, radius - 2)
                    inner_color = (255, 255, 150, alpha)
                    pygame.draw.circle(surf, inner_color, (radius, radius), inner_radius)
                
                screen.blit(surf, (pos[0] - radius, pos[1] - radius))
        
        # Draw main ball
        super().draw(screen)
        
        # Add glowing effect to main ball
        center_x, center_y = self.rect.center
        
        glow_intensity = min(80, 40 + int(self.gravity_effect * 20))
        glow_surf = pygame.Surface((self.radius*2.5, self.radius*2.5), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 255, 0, glow_intensity), (self.radius*1.25, self.radius*1.25), self.radius*1.25)
        screen.blit(glow_surf, (center_x - self.radius*1.25, center_y - self.radius*1.25))
        
        pygame.draw.circle(screen, (255, 255, 200), (center_x, center_y), self.radius//2)
    
    def get_stats(self):
        """Return Gravislam specific statistics"""
        return {
            "Damage": self.damage,
            "Gravity": f"{self.gravity:.2f}", # Show more precision for gravity
            "Hits": self.hit_count,
            "G-Effect": f"{self.gravity_effect:.2f}"
        }