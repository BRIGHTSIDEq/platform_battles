from .base_ball import Ball
import pygame
import random
from config import FPS

class PoisonBlot: # Renamed from PoisonDot
    def __init__(self, pos, max_age=480):  # 8 seconds at 60 FPS
        self.pos = pos
        self.age = 0
        self.max_age = max_age
        # Create a more blot-like appearance with multiple circles
        self.blot_parts = []
        for _ in range(random.randint(4, 6)):
            self.blot_parts.append({
                'offset_x': random.randint(-12, 12),
                'offset_y': random.randint(-12, 12),
                'radius': random.randint(5, 15)
            })
        
    def update(self):
        self.age += 1
        
    def draw(self, screen):
        if self.is_expired():
            return
        
        # Transparency decreases over time
        progress = self.age / self.max_age
        alpha = int(120 * (1 - progress)) # Lower base alpha for better blending
        
        # Draw each part of the blot
        for part in self.blot_parts:
            surf = pygame.Surface((part['radius']*2, part['radius']*2), pygame.SRCALPHA)
            
            # Draw circles to create a blot effect
            pygame.draw.circle(surf, (0, 150, 0, alpha), (part['radius'], part['radius']), part['radius'])
            pygame.draw.circle(surf, (0, 200, 0, alpha), (part['radius'], part['radius']), part['radius'] * 0.7)
            
            screen.blit(surf, (self.pos[0] + part['offset_x'] - part['radius'], self.pos[1] + part['offset_y'] - part['radius']))
        
    def is_expired(self):
        return self.age >= self.max_age

class Poisony(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=20, color=(0, 200, 0), name="Poisony", direction=direction, hit_sound=hit_sound)
        self.damage = 5  # Reduced direct damage to emphasize poison
        self.poison_stacks = {}  # Dictionary platform -> poison stack count
        self.poison_damage_per_stack = 1.5  # Increased poison damage to make stacking more effective
        self.poison_blots = []  # Visual poison blots
        self.last_poison_tick = 0
        self.total_poison_stacks = 0

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        
        # Increase poison stacks for this platform
        if platform not in self.poison_stacks:
            self.poison_stacks[platform] = 0
        self.poison_stacks[platform] += 1
        self.total_poison_stacks += 1
        
        # Add visual poison blot
        self.poison_blots.append(PoisonBlot(platform.rect.center))

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)
        
        # Update poison blots
        self.poison_blots = [blot for blot in self.poison_blots if not blot.is_expired()]
        for blot in self.poison_blots:
            blot.update()
        
        # Every second deal poison damage
        if frame_count > 0 and frame_count % FPS == 0:
            platforms_to_remove = []
            for platform, stacks in self.poison_stacks.items():
                if platform.health > 0:
                    poison_damage = stacks * self.poison_damage_per_stack
                    platform.take_damage(poison_damage)
                    # No need to add hit_events here, as it would spam the sound
                    
                    # Add small visual effects when poison ticks
                    from balls.effects import PoisonEffect
                    effect_pos = (platform.rect.centerx, platform.rect.centery + (10 if self.direction == 'down' else -10))
                    game_state.hit_effects.append(PoisonEffect(effect_pos, duration=30))
                else:
                    platforms_to_remove.append(platform)
            
            # Remove dead platforms from dictionary
            for platform in platforms_to_remove:
                if platform in self.poison_stacks:
                    del self.poison_stacks[platform]

    def draw(self, screen):
        # Draw all poison blots on platforms first (so they are behind the ball)
        for blot in self.poison_blots:
            blot.draw(screen)

        # Draw main ball
        super().draw(screen)
        
        # Add poisonous glow
        center_x, center_y = self.rect.center
        
        # Outer green glow
        glow_surf = pygame.Surface((self.radius*2.3, self.radius*2.3), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (0, 255, 0, 60), (self.radius*1.15, self.radius*1.15), self.radius*1.15)
        screen.blit(glow_surf, (center_x - self.radius*1.15, center_y - self.radius*1.15))
        
        # Poisonous bubbles inside
        for i in range(2):
            bubble_x = center_x + random.randint(-self.radius//3, self.radius//3)
            bubble_y = center_y + random.randint(-self.radius//3, self.radius//3)
            bubble_radius = random.randint(2, 3)
            pygame.draw.circle(screen, (100, 255, 100), (bubble_x, bubble_y), bubble_radius)
    
    def get_stats(self):
        """Return Poisony specific statistics"""
        active_stacks = sum(self.poison_stacks.values())
        return {
            "Damage": self.damage,
            "Active Stacks": active_stacks,
            "Total Stacks": self.total_poison_stacks,
            "DPS": f"{active_stacks * self.poison_damage_per_stack:.1f}"
        }