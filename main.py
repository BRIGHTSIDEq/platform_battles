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
    """Creates ball by type"""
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
        raise ValueError(f"Unknown ball type: {ball_type}")

def cleanup():
    """Cleans up temporary files"""
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
    if os.path.exists(INTRO_AUDIO_PATH):
        os.remove(INTRO_AUDIO_PATH)
    os.makedirs(FRAMES_DIR, exist_ok=True)

def main():
    pygame.init()
    pygame.mixer.init()
    cleanup()

    # Hit sound
    try:
        hit_sound = pygame.mixer.Sound(HIT_SOUND_PATH)
        hit_sound.set_volume(0.7)
    except pygame.error:
        print(f"Could not load hit sound: {HIT_SOUND_PATH}")
        hit_sound = None

    # Ball selection
    top_type, bottom_type = get_selection()

    # Create balls
    ball_top = create_ball(top_type, WIDTH//2, 150, 'down', hit_sound=hit_sound)
    ball_bottom = create_ball(bottom_type, WIDTH//2, HEIGHT-150, 'up', hit_sound=hit_sound)

    game_state = GameState(ball_top, ball_bottom)
    renderer = Renderer(WIDTH, HEIGHT)

    # Create screen for real-time display
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Ball Battle: {ball_top.name} vs {ball_bottom.name}")

    # Generate intro audio
    intro_text = f"{ball_top.name} versus {ball_bottom.name}... Let the race begin!"
    generate_intro_audio(intro_text, INTRO_AUDIO_PATH)

    running = True
    frame_count = 0
    clock = pygame.time.Clock()
    max_frames = FPS * 90  # 90 seconds maximum
    
    # Display options
    save_frames = True  # Always save frames for video creation
    show_info = True

    print(f"Starting simulation: {ball_top.name} vs {ball_bottom.name}")
    print("Controls:")
    print("  SPACE - Pause/Resume")
    print("  I - Toggle info display")
    print("  ESC/Q - Exit")

    paused = False
    font = pygame.font.Font(None, 24)

    while running and frame_count < max_frames:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                    print("PAUSED" if paused else "RESUMED")
                elif event.key == pygame.K_i:
                    show_info = not show_info
                    print(f"Info display: {'ON' if show_info else 'OFF'}")
                elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False

        if not paused:
            game_state.update(frame_count)

        # Render frame
        screen_surface = renderer.draw(game_state)
        
        # Add additional information to screen
        if show_info:
            info_surface = screen_surface.copy()
            
            # Performance and game stats
            stats = [
            ]
            
            if paused:
                stats.append("PAUSED")
            
            # Draw stats background
            stats_bg = pygame.Surface((200, len(stats) * 25 + 10), pygame.SRCALPHA)
            pygame.draw.rect(stats_bg, (0, 0, 0, 150), (0, 0, 200, len(stats) * 25 + 10))
            info_surface.blit(stats_bg, (WIDTH - 210, 10))
            
            # Draw stats text
            for i, stat in enumerate(stats):
                color = (255, 255, 0) if stat == "PAUSED" else (255, 255, 255)
                stat_text = font.render(stat, True, color)
                info_surface.blit(stat_text, (WIDTH - 200, 20 + i * 25))
            
            screen_surface = info_surface

        # Display on screen
        screen.blit(screen_surface, (0, 0))
        pygame.display.flip()

        # Save frame
        if save_frames and not paused:
            frame_filename = os.path.join(FRAMES_DIR, f"frame_{frame_count:05d}.png")
            pygame.image.save(screen_surface, frame_filename)

        if not paused:
            frame_count += 1

        # Show progress every 10 seconds
        if frame_count % (FPS * 10) == 0 and frame_count > 0:
            print(f"Frame {frame_count}/{max_frames}, Time: {frame_count//FPS}s")
            if game_state.balls and len(game_state.balls) > 2:
                print(f"Active balls: {len(game_state.balls)}")

        # Check for winner
        if game_state.winner and not paused:
            print(f"WINNER: {game_state.winner}")
            
            # Show result for 3 more seconds
            end_time = pygame.time.get_ticks() + 3000
            while pygame.time.get_ticks() < end_time:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q, pygame.K_SPACE):
                            end_time = 0  # Break waiting
                            break
                
                screen_surface = renderer.draw(game_state)
                
                # Add completion message
                if show_info:
                    completion_text = font.render("", True, (255, 255, 0))
                    screen_surface.blit(completion_text, (WIDTH//2 - completion_text.get_width()//2, HEIGHT - 30))
                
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
    
    # Automatically create video
    if save_frames:
        print("\nCompiling video...")
        compile_video(FRAMES_DIR, INTRO_AUDIO_PATH, HIT_SOUND_PATH, game_state.hit_events, FINAL_VIDEO_PATH, FPS)
        print(f"Video saved to: {FINAL_VIDEO_PATH}")
        
        # Clean up frames automatically
        print("Cleaning up temporary files...")
        shutil.rmtree(FRAMES_DIR)
        if os.path.exists(INTRO_AUDIO_PATH):
            os.remove(INTRO_AUDIO_PATH)
        print("Cleanup complete!")
    else:
        print("Frames were not saved. Cannot create video.")

if __name__ == "__main__":
    main()