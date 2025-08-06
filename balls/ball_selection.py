import pygame
from config import WIDTH, HEIGHT, FONT_PATH

BALL_OPTIONS = [
    "One Punchy",
    "Laserry", 
    "Duplicator",
    "Gravislam",
    "Poisony",
    "SpeedySlam",
    "TenSlammy"
]

BALL_DESCRIPTIONS = {
    "One Punchy": "Slow but destroys everything in one hit",
    "Laserry": "Rotating laser deals constant damage", 
    "Duplicator": "Creates clones every 5 hits",
    "Gravislam": "Increases gravity with each hit",
    "Poisony": "Poisons platforms with stacking damage",
    "SpeedySlam": "Gets faster with each hit",
    "TenSlammy": "10 balls in one with massive damage"
}

def draw_menu(screen, font, selected_top, selected_bottom):
    screen.fill((245, 245, 220))  # Beige background

    title_font = pygame.font.Font(FONT_PATH, 45)
    text_top = title_font.render("Choose TOP Ball:", True, (0, 0, 0))
    text_bottom = title_font.render("Choose BOTTOM Ball:", True, (0, 0, 0))
    screen.blit(text_top, (50, 20))
    screen.blit(text_bottom, (50, HEIGHT//2 + 20))

    option_font = pygame.font.Font(FONT_PATH, 32)
    desc_font = pygame.font.Font(FONT_PATH, 18)

    for i, option in enumerate(BALL_OPTIONS):
        color_top = (0, 100, 255) if i == selected_top else (0,0,0)
        color_bottom = (255, 100, 0) if i == selected_bottom else (0,0,0)
        
        # Top selection
        text = option_font.render(option, True, color_top)
        screen.blit(text, (100, 80 + i*50))
        
        # Top description
        if i == selected_top:
            desc = desc_font.render(BALL_DESCRIPTIONS[option], True, (0, 50, 150))
            screen.blit(desc, (120, 110 + i*50))
        
        # Bottom selection
        text2 = option_font.render(option, True, color_bottom)
        screen.blit(text2, (100, HEIGHT//2 + 80 + i*50))
        
        # Bottom description
        if i == selected_bottom:
            desc2 = desc_font.render(BALL_DESCRIPTIONS[option], True, (150, 50, 0))
            screen.blit(desc2, (120, HEIGHT//2 + 110 + i*50))

    instr_font = pygame.font.Font(FONT_PATH, 22)
    instr1 = instr_font.render("Use UP/DOWN arrows for top ball", True, (0,0,0))
    instr2 = instr_font.render("Use W/S for bottom ball", True, (0,0,0))
    instr3 = instr_font.render("Press ENTER to confirm", True, (0,0,0))
    screen.blit(instr1, (50, HEIGHT - 120))
    screen.blit(instr2, (50, HEIGHT - 95))
    screen.blit(instr3, (50, HEIGHT - 70))

    pygame.display.flip()

def get_selection():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ball Selection")

    selected_top = 0
    selected_bottom = 0

    clock = pygame.time.Clock()
    running = True

    while running:
        draw_menu(screen, pygame.font.Font(FONT_PATH, 32), selected_top, selected_bottom)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_top = (selected_top - 1) % len(BALL_OPTIONS)
                elif event.key == pygame.K_DOWN:
                    selected_top = (selected_top + 1) % len(BALL_OPTIONS)
                elif event.key == pygame.K_w:
                    selected_bottom = (selected_bottom - 1) % len(BALL_OPTIONS)
                elif event.key == pygame.K_s:
                    selected_bottom = (selected_bottom + 1) % len(BALL_OPTIONS)
                elif event.key == pygame.K_RETURN:
                    running = False

        clock.tick(30)
    pygame.quit()
    return BALL_OPTIONS[selected_top], BALL_OPTIONS[selected_bottom]