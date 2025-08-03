import os
import shutil
import pygame

from config import *
from simulation import GameState
from renderer import Renderer
from audio_generator import generate_intro_audio
from video_compiler import compile_video

from balls.one_punchy import OnePunchy
from balls.laserry import Laserry
from balls.duplicator import Duplicator
from balls.gravislam import Gravislam
from balls.poisony import Poisony
from balls.speedyslam import SpeedySlam
from balls.ten_slammy import TenSlammy

from balls.ball_selection import get_selection

def create_ball(ball_type, x, y, direction, hit_sound):
    """Создаёт шарик по типу"""
    ball_classes = {
        "One Punchy": OnePunchy,
        "Laserry": Laserry,
        "Duplicator": Duplicator,
        "Gravislam": Gravislam,
        "Poisony": Poisony,
        "SpeedySlam": SpeedySlam,
        "TenSlammy": TenSlammy
    }
    
    if ball_type in ball_classes:
        return ball_classes[ball_type](x, y, direction, hit_sound=hit_sound)
    else:
        raise ValueError(f"Неизвестный тип шара: {ball_type}")

def cleanup():
    """Очищает временные файлы"""
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
    if os.path.exists(INTRO_AUDIO_PATH):
        os.remove(INTRO_AUDIO_PATH)
    os.makedirs(FRAMES_DIR, exist_ok=True)

def main():
    pygame.init()
    pygame.mixer.init()
    cleanup()

    # Звук ударов
    try:
        hit_sound = pygame.mixer.Sound(HIT_SOUND_PATH)
        hit_sound.set_volume(0.7)
    except pygame.error:
        print(f"Не удалось загрузить звук удара: {HIT_SOUND_PATH}")
        hit_sound = None

    # Выбор шариков (обновляем список доступных шариков)
    top_type, bottom_type = get_selection()

    # Создаём шарики
    ball_top = create_ball(top_type, WIDTH//2, 150, 'down', hit_sound=hit_sound)
    ball_bottom = create_ball(bottom_type, WIDTH//2, HEIGHT-150, 'up', hit_sound=hit_sound)

    game_state = GameState(ball_top, ball_bottom)
    renderer = Renderer(WIDTH, HEIGHT)

    # Создаём экран для отображения в реальном времени
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Ball Battle: {ball_top.name} vs {ball_bottom.name}")

    # Генерируем аудио для интро
    intro_text = f"{ball_top.name} versus {ball_bottom.name}... Let the race begin!"
    generate_intro_audio(intro_text, INTRO_AUDIO_PATH)

    running = True
    frame_count = 0
    clock = pygame.time.Clock()
    max_frames = FPS * 60  # 60 секунд максимум
    
    # Опции отображения
    save_frames = True  # Можно отключить для быстрого просмотра
    show_fps = True
    show_stats = True

    print(f"Начинаем симуляцию: {ball_top.name} vs {ball_bottom.name}")
    print("Управление:")
    print("  SPACE - Пауза/Возобновление")
    print("  S - Включить/выключить сохранение кадров")
    print("  F - Включить/выключить отображение FPS")
    print("  ESC/Q - Выход")
    print("  Закрытие окна - Выход")

    paused = False
    font = pygame.font.Font(None, 24)

    while running and frame_count < max_frames:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                    print("Пауза" if paused else "Возобновление")
                elif event.key == pygame.K_s:
                    save_frames = not save_frames
                    print(f"Сохранение кадров: {'ВКЛ' if save_frames else 'ВЫКЛ'}")
                elif event.key == pygame.K_f:
                    show_fps = not show_fps
                    print(f"Отображение FPS: {'ВКЛ' if show_fps else 'ВЫКЛ'}")
                elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False

        if not paused:
            game_state.update(frame_count)

        # Рендерим кадр
        screen_surface = renderer.draw(game_state)
        
        # Добавляем дополнительную информацию на экран
        if show_fps or show_stats:
            info_surface = screen_surface.copy()
            
            if show_fps:
                fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, (255, 255, 255))
                info_surface.blit(fps_text, (10, 10))
            
            if show_stats:
                # Статистика
                stats_y = 40
                stats = [
                    f"Кадр: {frame_count}",
                    f"Время: {frame_count//FPS}с",
                    f"Шариков: {len(game_state.balls)}",
                    f"Платформ сверху: {len(game_state.platforms_top)}",
                    f"Платформ снизу: {len(game_state.platforms_bottom)}",
                ]
                
                if paused:
                    stats.append("ПАУЗА")
                
                for stat in stats:
                    color = (255, 255, 0) if stat == "ПАУЗА" else (255, 255, 255)
                    stat_text = font.render(stat, True, color)
                    info_surface.blit(stat_text, (10, stats_y))
                    stats_y += 25
            
            screen_surface = info_surface

        # Отображаем на экране
        screen.blit(screen_surface, (0, 0))
        pygame.display.flip()

        # Сохраняем кадр только если нужно
        if save_frames and not paused:
            frame_filename = os.path.join(FRAMES_DIR, f"frame_{frame_count:05d}.png")
            pygame.image.save(screen_surface, frame_filename)

        if not paused:
            frame_count += 1

        # Показываем прогресс каждые 5 секунд
        if frame_count % (FPS * 5) == 0 and frame_count > 0:
            print(f"Кадр {frame_count}/{max_frames}, время: {frame_count//FPS}с")
            if game_state.balls and len(game_state.balls) > 2:
                print(f"Активных шариков: {len(game_state.balls)}")

        # Проверяем победителя
        if game_state.winner and not paused:
            print(f"Победитель: {game_state.winner}")
            
            # Показываем результат ещё 3 секунды
            end_time = pygame.time.get_ticks() + 3000
            while pygame.time.get_ticks() < end_time:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q, pygame.K_SPACE):
                            end_time = 0  # Прерываем ожидание
                            break
                
                screen_surface = renderer.draw(game_state)
                
                # Добавляем сообщение о завершении
                victory_text = font.render("Нажмите SPACE, ESC или закройте окно для выхода", True, (255, 255, 0))
                screen_surface.blit(victory_text, (WIDTH//2 - victory_text.get_width()//2, HEIGHT - 30))
                
                screen.blit(screen_surface, (0, 0))
                pygame.display.flip()
                clock.tick(FPS)
                
                if save_frames:
                    frame_filename = os.path.join(FRAMES_DIR, f"frame_{frame_count:05d}.png")
                    pygame.image.save(screen_surface, frame_filename)
                    frame_count += 1
            
            running = False

        clock.tick(FPS)

    pygame.quit()
    
    # Спрашиваем пользователя, нужно ли создавать видео
    if save_frames:
        answer = input("\nСоздать видео из записанных кадров? (y/n): ").lower().strip()
        if answer in ('y', 'yes', 'да', 'д', ''):
            print("Компилируем видео...")
            compile_video(FRAMES_DIR, INTRO_AUDIO_PATH, HIT_SOUND_PATH, game_state.hit_events, FINAL_VIDEO_PATH, FPS)
            print(f"Готово! Видео сохранено в {FINAL_VIDEO_PATH}")
        else:
            print("Видео не создано.")
        
        # Спрашиваем об очистке кадров
        cleanup_answer = input("Удалить временные кадры? (y/n): ").lower().strip()
        if cleanup_answer in ('y', 'yes', 'да', 'д', ''):
            shutil.rmtree(FRAMES_DIR)
            print("Временные файлы удалены.")
    else:
        print("Кадры не сохранялись. Видео создать нельзя.")

if __name__ == "__main__":
    main()