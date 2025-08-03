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

from balls.ball_selection import get_selection

def create_ball(ball_type, x, y, direction, hit_sound):
    if ball_type == "One Punchy":
        return OnePunchy(x, y, direction, hit_sound=hit_sound)
    elif ball_type == "Laserry":
        return Laserry(x, y, direction, hit_sound=hit_sound)
    elif ball_type == "Duplicator":
        return Duplicator(x, y, direction, hit_sound=hit_sound)
    elif ball_type == "Gravislam":
        return Gravislam(x, y, direction, hit_sound=hit_sound)
    elif ball_type == "Poisony":
        return Poisony(x, y, direction, hit_sound=hit_sound)
    else:
        raise ValueError(f"Неизвестный тип шара: {ball_type}")

def cleanup():
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
    if os.path.exists(INTRO_AUDIO_PATH):
        os.remove(INTRO_AUDIO_PATH)
    os.makedirs(FRAMES_DIR, exist_ok=True)

def main():
    pygame.init()
    cleanup()

    # Звук ударов
    hit_sound = pygame.mixer.Sound(HIT_SOUND_PATH)
    hit_sound.set_volume(1.0)

    # Выбор шариков
    top_type, bottom_type = get_selection()

    ball_top = create_ball(top_type, WIDTH//2, 150, 'down', hit_sound=hit_sound)
    ball_bottom = create_ball(bottom_type, WIDTH//2, HEIGHT-150, 'up', hit_sound=hit_sound)

    game_state = GameState(ball_top, ball_bottom)
    renderer = Renderer(WIDTH, HEIGHT)

    intro_text = f"{ball_top.name} versus {ball_bottom.name}... Let the race begin!"
    generate_intro_audio(intro_text, INTRO_AUDIO_PATH)

    running = True
    frame_count = 0
    clock = pygame.time.Clock()
    max_frames = FPS * 30

    while running and frame_count < max_frames:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        game_state.update(frame_count)

        screen_surface = renderer.draw(game_state)
        frame_filename = os.path.join(FRAMES_DIR, f"frame_{frame_count:05d}.png")
        pygame.image.save(screen_surface, frame_filename)

        frame_count += 1
        clock.tick(FPS)

        if game_state.winner:
            for _ in range(FPS * 2):
                screen_surface = renderer.draw(game_state)
                frame_filename = os.path.join(FRAMES_DIR, f"frame_{frame_count:05d}.png")
                pygame.image.save(screen_surface, frame_filename)
                frame_count += 1
            running = False

    compile_video(FRAMES_DIR, INTRO_AUDIO_PATH, HIT_SOUND_PATH, game_state.hit_events, FINAL_VIDEO_PATH, FPS)

    shutil.rmtree(FRAMES_DIR)

if __name__ == "__main__":
    main()
