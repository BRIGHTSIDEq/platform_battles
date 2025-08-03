from .base_ball import Ball
import pygame
import math
from config import HEIGHT, WIDTH

class Laserry(Ball):
    def __init__(self, x, y, direction, hit_sound=None):
        super().__init__(x, y, radius=22, color=(255, 0, 0), name="Laserry", direction=direction, hit_sound=hit_sound)
        self.damage = 1
        self.laser_damage = 1
        self.laser_cooldown = 3  # Лазер бьёт каждые 3 кадра
        self.laser_timer = 0
        self.angle = 0  # угол в градусах
        self.rotation_speed = 8  # скорость вращения лазера
        self.laser_length = 300
        self.pulse_phase = 0  # для пульсации лазера
        self.hit_count = 0

    def update(self, platforms, game_state, frame_count):
        super().update(platforms, game_state, frame_count)

        self.laser_timer += 1
        self.pulse_phase += 0.3  # Скорость пульсации
        
        if self.laser_timer >= self.laser_cooldown:
            self.laser_timer = 0

            # Вычисляем позицию конца лазера
            rad_angle = math.radians(self.angle)
            laser_end_x = self.rect.centerx + self.laser_length * math.cos(rad_angle)
            laser_end_y = self.rect.centery - self.laser_length * math.sin(rad_angle)

            # Проверяем столкновения лазера с платформами
            for platform in platforms:
                if self.line_rect_collision((self.rect.centerx, self.rect.centery), (laser_end_x, laser_end_y), platform.rect):
                    platform.take_damage(self.laser_damage)
                    game_state.hit_events.append(frame_count)
                    
                    # Добавляем эффект попадания лазера
                    from balls.effects import HitEffect
                    hit_effect = HitEffect(platform.rect.center, max_radius=30, duration=15, color=(255, 100, 100))
                    game_state.hit_effects.append(hit_effect)

        # Вращаем лазер
        self.angle = (self.angle + self.rotation_speed) % 360

    def attack(self, platform, game_state, frame_count):
        super().attack(platform, game_state, frame_count)
        self.hit_count += 1
        self.damage += 1
        self.laser_damage += 2  # Лазер становится сильнее быстрее чем основной урон

    def draw(self, screen):
        # Рисуем основной шарик
        super().draw(screen)
        
        # Добавляем красное свечение
        center_x, center_y = self.rect.center
        glow_surf = pygame.Surface((self.radius*2.5, self.radius*2.5), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 0, 0, 60), (self.radius*1.25, self.radius*1.25), self.radius*1.25)
        screen.blit(glow_surf, (center_x - self.radius*1.25, center_y - self.radius*1.25))

        # Рисуем пульсирующий лазер
        rad_angle = math.radians(self.angle)
        start_pos = self.rect.center
        end_pos = (
            int(self.rect.centerx + self.laser_length * math.cos(rad_angle)),
            int(self.rect.centery - self.laser_length * math.sin(rad_angle))
        )
        
        # Проверяем, не выходит ли лазер за границы экрана
        if end_pos[0] < 0:
            end_pos = (0, start_pos[1] + (0 - start_pos[0]) * math.tan(math.pi - rad_angle))
        elif end_pos[0] > WIDTH:
            end_pos = (WIDTH, start_pos[1] + (WIDTH - start_pos[0]) * math.tan(math.pi - rad_angle))
        
        if end_pos[1] < 0:
            end_pos = (start_pos[0] + (0 - start_pos[1]) / math.tan(math.pi/2 - rad_angle), 0)
        elif end_pos[1] > HEIGHT:
            end_pos = (start_pos[0] + (HEIGHT - start_pos[1]) / math.tan(math.pi/2 - rad_angle), HEIGHT)
        
        # Пульсация лазера
        pulse_intensity = abs(math.sin(self.pulse_phase))
        laser_thickness = int(3 + 2 * pulse_intensity)
        laser_brightness = int(200 + 55 * pulse_intensity)
        
        # Рисуем лазер с пульсирующим эффектом
        laser_color = (laser_brightness, 0, 0)
        
        # Внешний толстый лазер (слабее)
        pygame.draw.line(screen, (laser_brightness//2, 0, 0), start_pos, end_pos, laser_thickness + 2)
        # Внутренний яркий лазер
        pygame.draw.line(screen, laser_color, start_pos, end_pos, laser_thickness)
        # Центральная яркая линия
        pygame.draw.line(screen, (255, 150, 150), start_pos, end_pos, 1)

    def line_rect_collision(self, p1, p2, rect):
        """Проверяет пересечение линии с прямоугольником"""
        return rect.clipline(p1, p2)