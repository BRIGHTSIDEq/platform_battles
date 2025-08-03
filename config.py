# config.py

# Настройки экрана и видео (вертикальный формат для Shorts/TikTok)
WIDTH = 720
HEIGHT = 1280
FPS = 60

# Цвета (RGB)
BLACK = (0 , 0 , 0)
WHITE = (255, 255, 255)
DIVIDER_COLOR = (200, 200, 200)
PLATFORM_COLOR = (220, 220, 220)
PLATFORM_BORDER_COLOR = (150, 150, 150)
BACKGROUND_COLOR = (0 , 0 , 102)
# Настройки игры
PLATFORM_HEALTH = {
    10000: 500,
    5000: 2000,
    1000: 5000
}
PLATFORM_HEIGHT = 55
PLATFORM_GAP = 10 # Промежуток между платформами

# Пути (остаются без изменений)
FONT_PATH = "assets/fonts/BebasNeue-Regular.ttf"
OUTPUT_DIR = "output"
FRAMES_DIR = f"{OUTPUT_DIR}/frames"
FINAL_VIDEO_PATH = f"{OUTPUT_DIR}/final_video.mp4"
INTRO_AUDIO_PATH = f"{OUTPUT_DIR}/intro.mp3"
HIT_SOUND_PATH = "assets/sounds/ball_s.mp3"
BACKGROUND_MUSIC_PATH = "assets/sounds/braz_phonk.mp3"  # можно mp3, но лучше ogg
WIN_SOUND_PATH = "assets/sounds/victory_sound.mp3"
ONE_PUNCHY_TEXTURE_PATH = "assets/balls/punchy.png"