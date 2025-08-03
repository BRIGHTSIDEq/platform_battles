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

        self.vx = random.uniform(-3, 3)
        self.vy = 0
        self.gravity = 0.6
        self.damage = 1
        self.hit_sound = hit_sound

        self.texture = None  # для текстуры (если есть)

    def update(self, platforms, game_state, frame_count):
        # Применяем гравитацию
        self.vy += self.gravity if self.direction == 'down' else -self.gravity

        # Движение по X
        self.rect.x += self.vx
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.vx *= -1
            self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # Движение по Y с проверкой столкновений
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
                    
                    # Сильный отскок с увеличением скорости
                    self.vy *= -1.3  # Увеличиваем скорость отскока на 30%
                    
                    # Добавляем случайное отклонение для интересности
                    import random
                    self.vx += random.uniform(-1, 1)
                    
                    self.attack(platform, game_state, frame_count)
                    return

        # Проверка границ экрана - тоже сильнее отталкиваем
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy *= -1.2  # Сильнее отскок от верха
        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vy *= -1.2  # Сильнее отскок от низа

    def attack(self, platform, game_state, frame_count):
        platform.take_damage(self.damage)
        game_state.hit_events.append(frame_count)
        
        # Добавляем эффект удара
        from balls.effects import HitEffect
        hit_effect = HitEffect(self.rect.center, max_radius=40, duration=20, color=self.color)
        game_state.hit_effects.append(hit_effect)
        
        if self.hit_sound:
            self.hit_sound.play()

    def draw(self, screen):
        if self.texture:
            # Рисуем текстуру, масштабируя под радиус
            texture_scaled = pygame.transform.smoothscale(self.texture, (self.radius*2, self.radius*2))
            screen.blit(texture_scaled, (self.rect.x, self.rect.y))
        else:
            pygame.draw.circle(screen, self.color, self.rect.center, self.radius)