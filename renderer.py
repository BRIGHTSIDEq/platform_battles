import pygame
from config import *

class Renderer:
    def __init__(self, width, height):
        pygame.init()
        self.screen = pygame.Surface((width, height))
        self.font_large = pygame.font.Font(FONT_PATH, 60)
        self.font_medium = pygame.font.Font(FONT_PATH, 40)
        self.font_small = pygame.font.Font(FONT_PATH, 28)

    def draw_text(self, text, font, color, x, y, center=True):
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x,y)
        self.screen.blit(text_surface, text_rect)

    def draw(self, game_state):
        self.screen.fill(BACKGROUND_COLOR)

        # Draw platforms
        self.draw_platforms(game_state.platforms_top)
        self.draw_platforms(game_state.platforms_bottom)

        # Draw all hit effects BEFORE balls
        for effect in game_state.hit_effects:
            effect.draw(self.screen)

        # Draw all balls
        for ball in game_state.balls:
            ball.draw(self.screen)

        # TOP BALL UI (clean and minimal)
        top_ball = game_state.ball_top
        self.draw_text(top_ball.name.upper(), self.font_large, top_ball.color, WIDTH // 2, 60)
        
        # Top ball main stat (damage)
        damage_text = f"DMG: {top_ball.damage}"
        self.draw_text(damage_text, self.font_medium, (255, 255, 255), WIDTH // 2, 110)
        
        # Additional stats for specific balls
        top_stats = self.get_ball_display_stats(top_ball)
        if top_stats:
            self.draw_text(top_stats, self.font_small, (200, 200, 200), WIDTH // 2, 140)

        # BOTTOM BALL UI (clean and minimal)
        bottom_ball = game_state.ball_bottom
        self.draw_text(bottom_ball.name.upper(), self.font_large, bottom_ball.color, WIDTH // 2, HEIGHT - 110)
        
        # Bottom ball main stat (damage)
        damage_text = f"DMG: {bottom_ball.damage}"
        self.draw_text(damage_text, self.font_medium, (255, 255, 255), WIDTH // 2, HEIGHT - 60)
        
        # Additional stats for specific balls
        bottom_stats = self.get_ball_display_stats(bottom_ball)
        if bottom_stats:
            self.draw_text(bottom_stats, self.font_small, (200, 200, 200), WIDTH // 2, HEIGHT - 30)

        # Victory screen
        if game_state.winner and game_state.winner != "Draw!":
            winner_text = f"{game_state.winner.upper()}"
            # Dark background
            winner_bg = pygame.Surface((WIDTH, 120), pygame.SRCALPHA)
            pygame.draw.rect(winner_bg, (0, 0, 0, 200), (0, 0, WIDTH, 120))
            self.screen.blit(winner_bg, (0, HEIGHT//2 - 60))
            
            self.draw_text(winner_text, self.font_large, (255, 215, 0), WIDTH/2, HEIGHT/2 - 20)
            self.draw_text("WINS!", self.font_medium, (255, 255, 255), WIDTH/2, HEIGHT/2 + 20)
        elif game_state.winner == "Draw!":
            draw_bg = pygame.Surface((WIDTH, 80), pygame.SRCALPHA)
            pygame.draw.rect(draw_bg, (0, 0, 0, 200), (0, 0, WIDTH, 80))
            self.screen.blit(draw_bg, (0, HEIGHT//2 - 40))
            
            self.draw_text("DRAW!", self.font_large, (200, 200, 200), WIDTH/2, HEIGHT/2)

        return self.screen

    def get_ball_display_stats(self, ball):
        """Get the most important stat to display for each ball type"""
        if ball.name == "SpeedySlam":
            speed = abs(ball.vx) + abs(ball.vy)
            return f"SPD: {speed:.1f}"
        elif ball.name == "Laserry":
            return f"LASER: {ball.laser_damage}"
        elif ball.name == "Duplicator":
            clones_until = 5 - (ball.hit_count % 5)
            return f"CLONE IN: {clones_until}"
        elif ball.name == "Gravislam":
            return f"GRAVITY: {ball.gravity:.1f}"
        elif ball.name == "Poisony":
            active_stacks = sum(ball.poison_stacks.values()) if hasattr(ball, 'poison_stacks') else 0
            return f"POISON: {active_stacks}"
        elif ball.name == "TenSlammy":
            return f"x{ball.hit_multiplier}"
        elif ball.name == "OnePunchy":
            return "INSTANT KILL"
        return ""

    def draw_platforms(self, platforms):
        for i, p in enumerate(platforms):
            health_percent = p.get_health_percent()
            
            # Platform color based on health
            if health_percent > 0.7:
                health_color = (255, 255, 255)  # White when healthy
            elif health_percent > 0.3:
                health_color = (255, 200, 100)  # Yellow when damaged
            else:
                health_color = (255, 100, 100)  # Red when critical
            
            pygame.draw.rect(self.screen, health_color, p.rect)
            pygame.draw.rect(self.screen, (100, 100, 100), p.rect, 3)
            
            # Simple HP display
            hp_text = f"HP: {int(p.health)}"
            self.draw_text(hp_text, self.font_small, (0, 0, 0), p.rect.centerx, p.rect.centery)