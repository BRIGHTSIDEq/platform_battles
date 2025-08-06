from .base_ball import Ball
import pygame
import math
from config import HEIGHT, WIDTH

class Laserry(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=22, color=(255, 0, 0), name="Laserry", direction=direction, hit_sound=hit_sound)
        self.damage = 20
        self.laser_damage = 30
        self.laser_cooldown = 5  # Slower laser hits for better balance
        self.laser_timer = 0
        self.angle = 0  # angle in degrees
        self.rotation_speed = 4  # Slower rotation speed
        self.laser_length = 300  # Shorter laser
        self.pulse_phase = 0  # for laser pulsation
        self.hit_count = 0
        
        # Slower movement for Laserry
        self.gravity = 0.4
        self.max_speed = 10  # Slower than other balls

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)

        self.laser_timer += 1
        self.pulse_phase += 0.2  # Slower pulsation
        
        if self.laser_timer >= self.laser_cooldown:
            self.laser_timer = 0

            # Calculate laser end position
            rad_angle = math.radians(self.angle)
            laser_end_x = self.rect.centerx + self.laser_length * math.cos(rad_angle)
            laser_end_y = self.rect.centery - self.laser_length * math.sin(rad_angle)

            # Check laser collisions with platforms
            for platform in platforms:
                if self.line_rect_collision((self.rect.centerx, self.rect.centery), (laser_end_x, laser_end_y), platform.rect):
                    platform.take_damage(self.laser_damage)
                    game_state.hit_events.append(frame_count)
                    
                    # Add laser hit effect
                    from balls.effects import LaserHitEffect
                    hit_effect = LaserHitEffect(platform.rect.center, duration=15)
                    game_state.hit_effects.append(hit_effect)

        # Rotate laser slowly
        self.angle = (self.angle + self.rotation_speed) % 360

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        self.damage += 1
        self.laser_damage += 1  # Balanced laser damage growth

    def draw(self, screen):
        # Draw main ball
        super().draw(screen)
        
        # Add red glow
        center_x, center_y = self.rect.center
        glow_surf = pygame.Surface((self.radius*2.2, self.radius*2.2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 0, 0, 50), (self.radius*1.1, self.radius*1.1), self.radius*1.1)
        screen.blit(glow_surf, (center_x - self.radius*1.1, center_y - self.radius*1.1))

        # Draw pulsating laser
        rad_angle = math.radians(self.angle)
        start_pos = self.rect.center
        end_pos = (
            int(self.rect.centerx + self.laser_length * math.cos(rad_angle)),
            int(self.rect.centery - self.laser_length * math.sin(rad_angle))
        )
        
        # Clamp laser to screen boundaries
        if end_pos[0] < 0:
            end_pos = (0, start_pos[1] + (0 - start_pos[0]) * math.tan(math.pi - rad_angle))
        elif end_pos[0] > WIDTH:
            end_pos = (WIDTH, start_pos[1] + (WIDTH - start_pos[0]) * math.tan(math.pi - rad_angle))
        
        if end_pos[1] < 0:
            end_pos = (start_pos[0] + (0 - start_pos[1]) / math.tan(math.pi/2 - rad_angle), 0)
        elif end_pos[1] > HEIGHT:
            end_pos = (start_pos[0] + (HEIGHT - start_pos[1]) / math.tan(math.pi/2 - rad_angle), HEIGHT)
        
        # Laser pulsation
        pulse_intensity = abs(math.sin(self.pulse_phase))
        laser_thickness = int(2 + 1 * pulse_intensity)
        laser_brightness = int(180 + 40 * pulse_intensity)
        
        # Draw laser with pulsating effect
        laser_color = (laser_brightness, 0, 0)
        
        # Outer thick laser (weaker)
        pygame.draw.line(screen, (laser_brightness//2, 0, 0), start_pos, end_pos, laser_thickness + 1)
        # Inner bright laser
        pygame.draw.line(screen, laser_color, start_pos, end_pos, laser_thickness)
        # Central bright line
        pygame.draw.line(screen, (255, 150, 150), start_pos, end_pos, 1)

    def line_rect_collision(self, p1, p2, rect):
        """Check line-rectangle intersection"""
        return rect.clipline(p1, p2)
    
    def get_stats(self):
        """Return Laserry specific statistics"""
        return {
            "Damage": self.damage,
            "Laser DMG": self.laser_damage,
            "Hits": self.hit_count,
            "Angle": f"{self.angle:.0f}°"
        }