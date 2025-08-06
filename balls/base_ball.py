import pygame
import random
from config import WIDTH, HEIGHT

class Ball:
    def __init__(self, x, y, radius, color, name, direction, hit_sound=None):
        self.rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
        self.radius = radius
        self.color = color
        self.name = name
        self.direction = direction

        self.vx = random.uniform(-2, 2)
        self.vy = 0
        self.gravity = 0.2  # Reduced gravity for more controlled movement
        self.damage = 1
        self.hit_sound = hit_sound
        
        # Physics limits
        self.max_speed = 25  # Global speed limit
        self.bounce_damping = 1.1  # Reduce speed on bounce to prevent infinite acceleration
        self.min_bounce_speed = 3  # Minimum bounce speed to keep action interesting

        self.texture = None  # для текстуры (если есть)

    def update(self, platforms, game_state, frame_count):
        # Apply gravity
        self.vy += self.gravity if self.direction == 'down' else -self.gravity

        # Apply speed limits
        self.vx = max(-self.max_speed, min(self.max_speed, self.vx))
        self.vy = max(-self.max_speed, min(self.max_speed, self.vy))

        # Movement in X
        self.rect.x += self.vx
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.vx *= -0.8  # Dampen wall bounces
            self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # Movement in Y with collision detection
        steps = max(1, int(abs(self.vy)))
        step_direction = 1 if self.vy > 0 else -1
        step_size = abs(self.vy) / steps
        
        for _ in range(steps):
            self.rect.y += step_direction * step_size
            for platform in platforms:
                if self.rect.colliderect(platform.rect):
                    if step_direction > 0:
                        self.rect.bottom = platform.rect.top
                    else:
                        self.rect.top = platform.rect.bottom
                    
                    # More controlled bounce
                    self.vy *= -self.bounce_damping
                    
                    # Ensure minimum bounce speed for entertainment
                    if abs(self.vy) < self.min_bounce_speed:
                        self.vy = self.min_bounce_speed if self.vy > 0 else -self.min_bounce_speed
                    
                    # Add stronger horizontal deflection based on impact position
                    impact_offset = self.rect.centerx - platform.rect.centerx
                    deflection_strength = impact_offset / (platform.rect.width / 2)  # -1 to 1
                    deflection_strength = max(-1, min(1, deflection_strength))  # Clamp
                    
                    # Add horizontal velocity based on impact position
                    self.vx += deflection_strength * 2.5  # Strong side deflection
                    
                    # Add some randomness for unpredictability
                    self.vx += random.uniform(-0.8, 0.8)
                    
                    self.attack(platform, game_state, frame_count)
                    return

        # Screen boundary bounces
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy = max(self.min_bounce_speed, abs(self.vy) * self.bounce_damping)
        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vy = -max(self.min_bounce_speed, abs(self.vy) * self.bounce_damping)

    def attack(self, platform, game_state, frame_count):
        platform.take_damage(self.damage)
        game_state.hit_events.append(frame_count)
        
        # Add hit effect
        from balls.effects import HitEffect
        hit_effect = HitEffect(self.rect.center, max_radius=40, duration=20, color=self.color)
        game_state.hit_effects.append(hit_effect)
        
        if self.hit_sound:
            self.hit_sound.play()

    def draw(self, screen):
        if self.texture:
            # Draw texture, scaling to fit radius
            texture_scaled = pygame.transform.smoothscale(self.texture, (self.radius*2, self.radius*2))
            screen.blit(texture_scaled, (self.rect.x, self.rect.y))
        else:
            pygame.draw.circle(screen, self.color, self.rect.center, self.radius)
    
    def get_stats(self):
        """Return ball statistics for UI display"""
        return {
            "Damage": self.damage,
            "Speed": f"{abs(self.vx) + abs(self.vy):.1f}"
        }