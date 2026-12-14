
import pygame
import random
import math
import os

# ==========================================
# GALACTIC DEFENDER - PROFESSIONAL EDITION
# ==========================================

pygame.init()

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GALACTIC DEFENDER - Level 3")

clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("arial", 24, bold=True)
small_font = pygame.font.SysFont("arial", 17)
big_font = pygame.font.SysFont("arial", 65, bold=True)
medium_font = pygame.font.SysFont("arial", 38, bold=True)

# Colours
BLACK = (5, 5, 20)
WHITE = (255, 255, 255)
CYAN = (0, 230, 255)
BLUE = (50, 120, 255)
RED = (255, 60, 80)
PURPLE = (170, 60, 255)
YELLOW = (255, 220, 40)
GREEN = (60, 255, 130)

# Game settings
PLAYER_SPEED = 6
BULLET_SPEED = 10
MAX_LEVEL = 5

HIGH_SCORE_FILE = "highscore.txt"

# ==========================================
# HIGH SCORE SYSTEM
# ==========================================

def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as file:
            return int(file.read().strip())
    except (FileNotFoundError, ValueError):
        return 0


high_score = load_high_score()


def save_high_score():
    global high_score

    if score > high_score:
        high_score = score

        with open(HIGH_SCORE_FILE, "w") as file:
            file.write(str(high_score))


# ==========================================
# BACKGROUND STARS
# ==========================================

stars = []

for i in range(120):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 3)
    ])


def draw_background():
    screen.fill(BLACK)

    for star in stars:
        x, y, speed = star

        pygame.draw.circle(
            screen, WHITE, (x, y), speed
        )

        star[1] += speed

        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)


# ==========================================
# GAME VARIABLES
# ==========================================

def reset_game():
    global player, bullets, enemies
    global enemy_bullets, powerups, particles
    global score, lives, level, kills
    global boss, boss_bullets
    global shoot_timer, enemy_timer
    global shield_timer, rapid_timer
    global hit_timer, boss_shot_timer

    player = pygame.Rect(425, 540, 50, 55)

    bullets = []
    enemies = []
    enemy_bullets = []
    powerups = []
    particles = []

    score = 0
    lives = 3
    level = 1
    kills = 0

    boss = None
    boss_bullets = []

    shoot_timer = 0
    enemy_timer = 0

    shield_timer = 0
    rapid_timer = 0
    hit_timer = 0

    boss_shot_timer = 0


# ==========================================
# TEXT FUNCTION
# ==========================================

def draw_text(text, the_font, color, x, y):
    image = the_font.render(text, True, color)
    rect = image.get_rect(center=(x, y))
    screen.blit(image, rect)


# ==========================================
# PARTICLE EFFECTS
# ==========================================

def create_explosion(x, y, color):
    for i in range(18):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 5)

        particles.append([
            float(x),
            float(y),
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            30,
            color
        ])


def update_particles():
    for particle in particles[:]:

        particle[0] += particle[2]
        particle[1] += particle[3]
        particle[4] -= 1

        if particle[4] <= 0:
            particles.remove(particle)
            continue

        pygame.draw.circle(
            screen,
            particle[5],
            (int(particle[0]), int(particle[1])),
            max(1, particle[4] // 7)
        )


# ==========================================
# PLAYER DRAWING
# ==========================================

def draw_player():

    # Shield effect
    if shield_timer > 0:
        pygame.draw.circle(
            screen,
            CYAN,
            player.center,
            42,
            3
        )

    # Spaceship body
    pygame.draw.polygon(
        screen,
        BLUE,
        [
            (player.centerx, player.top),
            (player.left, player.bottom),
            (player.centerx, player.bottom - 15),
            (player.right, player.bottom)
        ]
    )

    # Cockpit
    pygame.draw.ellipse(
        screen,
        CYAN,
        (player.centerx - 9, player.centery - 10, 18, 22)
    )

    # Engine flame
    flame_length = random.randint(10, 22)

    pygame.draw.polygon(
        screen,
        YELLOW,
        [
            (player.centerx - 8, player.bottom - 3),
            (player.centerx, player.bottom + flame_length),
            (player.centerx + 8, player.bottom - 3)
        ]
    )


# ==========================================
# ENEMY DRAWING
# ==========================================

def draw_enemy(enemy):

    pygame.draw.circle(
        screen,
        RED,
        enemy.center,
        enemy.width // 2
    )

    pygame.draw.circle(
        screen,
        PURPLE,
        enemy.center,
        enemy.width // 3
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (enemy.centerx - 7, enemy.centery - 3),
        3
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (enemy.centerx + 7, enemy.centery - 3),
        3
    )


# ==========================================
# BOSS SYSTEM
# ==========================================

def create_boss():
    global boss

    boss = {
        "rect": pygame.Rect(330, 55, 240, 110),
        "health": 20 + level * 8,
        "max_health": 20 + level * 8,
        "direction": 1
    }


def draw_boss():

    if boss is None:
        return

    rect = boss["rect"]

    pygame.draw.rect(
        screen,
        PURPLE,
        rect,
        border_radius=25
    )

    pygame.draw.rect(
        screen,
        RED,
        (rect.x + 30, rect.y + 25, 180, 30),
        border_radius=12
    )

    pygame.draw.circle(
        screen,
        CYAN,
        (rect.centerx - 65, rect.centery),
        13
    )

    pygame.draw.circle(
        screen,
        CYAN,
        (rect.centerx + 65, rect.centery),
        13
    )

    # Boss health bar
    bar_width = 300
    health_ratio = boss["health"] / boss["max_health"]

    pygame.draw.rect(
        screen,
        RED,
        (300, 15, bar_width, 14)
    )

    pygame.draw.rect(
        screen,
        GREEN,
        (300, 15, int(bar_width * health_ratio), 14)
    )

    draw_text(
        "BOSS HEALTH",
        small_font,
        WHITE,
        WIDTH // 2,
        43
    )


# ==========================================
# POWER-UP SYSTEM
# ==========================================

def create_powerup(x, y):
    kind = random.choice(["rapid", "shield", "life"])

    powerups.append({
        "rect": pygame.Rect(x, y, 30, 30),
        "type": kind
    })


def draw_powerups():

    for item in powerups:

        rect = item["rect"]

        if item["type"] == "rapid":
            color = YELLOW
            symbol = "R"

        elif item["type"] == "shield":
            color = CYAN
            symbol = "S"

        else:
            color = GREEN
            symbol = "+"

        pygame.draw.circle(
            screen,
            color,
            rect.center,
            15
        )

        draw_text(
            symbol,
            small_font,
            BLACK,
            rect.centerx,
            rect.centery
        )


# ==========================================
# HUD
# ==========================================

def draw_hud():

    draw_text(
        f"Score: {score}",
        font,
        WHITE,
        75,
        25
    )

    draw_text(
        f"Lives: {lives}",
        font,
        GREEN,
        810,
        25
    )

    draw_text(
        f"LEVEL {level}",
        font,
        YELLOW,
        WIDTH // 2,
        80 if boss else 25
    )

    if shield_timer > 0:
        draw_text(
            "SHIELD ACTIVE",
            small_font,
            CYAN,
            100,
            60
        )

    if rapid_timer > 0:
        draw_text(
            "RAPID FIRE",
            small_font,
            YELLOW,
            100,
            85
        )


# ==========================================
# RESET GAME
# ==========================================

reset_game()

state = "menu"
running = True


# ==========================================
# MAIN GAME LOOP
# ==========================================

while running:

    dt = clock.tick(60)

    # ======================================
    # EVENTS
    # ======================================

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if state == "menu":

                if event.key == pygame.K_RETURN:
                    reset_game()
                    state = "playing"

                elif event.key == pygame.K_i:
                    state = "instructions"

            elif state == "instructions":

                if event.key in (pygame.K_RETURN, pygame.K_BACKSPACE):
                    state = "menu"

            elif state == "playing":

                if event.key == pygame.K_p:
                    state = "paused"

            elif state == "paused":

                if event.key == pygame.K_p:
                    state = "playing"

                elif event.key == pygame.K_r:
                    reset_game()
                    state = "playing"

                elif event.key == pygame.K_m:
                    state = "menu"

            elif state in ("game_over", "victory"):

                if event.key == pygame.K_RETURN:
                    reset_game()
                    state = "playing"

                elif event.key == pygame.K_m:
                    state = "menu"

    # ======================================
    # UPDATE GAME
    # ======================================

    if state == "playing":

        keys = pygame.key.get_pressed()

        # Player movement
        if keys[pygame.K_LEFT]:
            player.x -= PLAYER_SPEED

        if keys[pygame.K_RIGHT]:
            player.x += PLAYER_SPEED

        if keys[pygame.K_UP]:
            player.y -= PLAYER_SPEED

        if keys[pygame.K_DOWN]:
            player.y += PLAYER_SPEED

        player.clamp_ip(screen.get_rect())

        # Timers
        shoot_timer = max(0, shoot_timer - dt)
        shield_timer = max(0, shield_timer - dt)
        rapid_timer = max(0, rapid_timer - dt)
        hit_timer = max(0, hit_timer - dt)

        # Shooting
        fire_delay = 110 if rapid_timer > 0 else 250

        if keys[pygame.K_SPACE] and shoot_timer <= 0:

            bullets.append(
                pygame.Rect(
                    player.centerx - 4,
                    player.top,
                    8,
                    20
                )
            )

            shoot_timer = fire_delay

        # Move bullets
        for bullet in bullets[:]:

            bullet.y -= BULLET_SPEED

            if bullet.bottom < 0:
                bullets.remove(bullet)

        # Spawn enemies
        enemy_timer += dt

        if boss is None:

            spawn_delay = max(350, 1100 - level * 120)

            if enemy_timer >= spawn_delay:

                enemies.append(
                    pygame.Rect(
                        random.randint(20, WIDTH - 60),
                        -45,
                        40,
                        40
                    )
                )

                enemy_timer = 0

        # Move enemies
        for enemy in enemies[:]:

            enemy.y += 2 + level

            if enemy.bottom >= HEIGHT:

                enemies.remove(enemy)
                lives -= 1

            elif enemy.colliderect(player):

                enemies.remove(enemy)
                lives -= 1

        # Enemy and player collision protection
        # (Shield protects from contact damage.)
        if shield_timer > 0:
            pass

        # Bullet and enemy collision
        for bullet in bullets[:]:

            for enemy in enemies[:]:

                if bullet.colliderect(enemy):

                    bullets.remove(bullet)
                    enemies.remove(enemy)

                    score += 10
                    kills += 1

                    create_explosion(
                        enemy.centerx,
                        enemy.centery,
                        RED
                    )

                    if random.random() < 0.18:
                        create_powerup(
                            enemy.centerx,
                            enemy.centery
                        )

                    break

        # Boss appears after enough enemies
        if kills >= 10 and boss is None:

            enemies.clear()
            bullets.clear()
            create_boss()

        # Boss movement and shooting
        if boss is not None:

            boss["rect"].x += boss["direction"] * (2 + level // 2)

            if boss["rect"].left <= 0 or boss["rect"].right >= WIDTH:
                boss["direction"] *= -1

            boss_shot_timer += dt

            if boss_shot_timer >= max(350, 850 - level * 70):

                boss_bullets.append(
                    pygame.Rect(
                        boss["rect"].centerx - 6,
                        boss["rect"].bottom,
                        12,
                        22
                    )
                )

                boss_shot_timer = 0

            # Boss bullet collision
            for bullet in boss_bullets[:]:

                bullet.y += 5 + level

                if bullet.top > HEIGHT:
                    boss_bullets.remove(bullet)

                elif bullet.colliderect(player):

                    boss_bullets.remove(bullet)

                    if shield_timer <= 0 and hit_timer <= 0:
                        lives -= 1
                        hit_timer = 1000

            # Player bullets hit boss
            for bullet in bullets[:]:

                if bullet.colliderect(boss["rect"]):

                    bullets.remove(bullet)
                    boss["health"] -= 1

                    create_explosion(
                        bullet.centerx,
                        bullet.centery,
                        YELLOW
                    )

                    if boss["health"] <= 0:

                        create_explosion(
                            boss["rect"].centerx,
                            boss["rect"].centery,
                            PURPLE
                        )

                        score += 200 * level

                        boss = None
                        boss_bullets.clear()
                        level += 1
                        kills = 0
                        enemy_timer = 0

                        if level > MAX_LEVEL:
                            save_high_score()
                            state = "victory"

                        break

        # Power-up movement
        for item in powerups[:]:

            item["rect"].y += 3

            if item["rect"].top > HEIGHT:
                powerups.remove(item)

            elif item["rect"].colliderect(player):

                kind = item["type"]

                if kind == "rapid":
                    rapid_timer = 8000

                elif kind == "shield":
                    shield_timer = 8000

                elif kind == "life":
                    lives = min(5, lives + 1)

                powerups.remove(item)

        # Player contact damage
        for enemy in enemies[:]:

            if enemy.colliderect(player):

                enemies.remove(enemy)

                if shield_timer <= 0 and hit_timer <= 0:
                    lives -= 1
                    hit_timer = 1000

        # Game over
        if lives <= 0:
            save_high_score()
            state = "game_over"

    # ======================================
    # DRAW
    # ======================================

    draw_background()

    if state == "menu":

        draw_text(
            "GALACTIC",
            big_font,
            CYAN,
            WIDTH // 2,
            190
        )

        draw_text(
            "DEFENDER",
            big_font,
            PURPLE,
            WIDTH // 2,
            260
        )

        draw_text(
            "PROFESSIONAL SPACE SHOOTER",
            font,
            YELLOW,
            WIDTH // 2,
            325
        )

        draw_text(
            "ENTER - PLAY GAME",
            font,
            GREEN,
            WIDTH // 2,
            405
        )

        draw_text(
            "I - INSTRUCTIONS",
            font,
            WHITE,
            WIDTH // 2,
            450
        )

        draw_text(
            "ESC - QUIT",
            small_font,
            WHITE,
            WIDTH // 2,
            495
        )

        draw_text(
            f"BEST SCORE: {high_score}",
            font,
            YELLOW,
            WIDTH // 2,
            550
        )

    elif state == "instructions":

        draw_text(
            "HOW TO PLAY",
            big_font,
            CYAN,
            WIDTH // 2,
            140
        )

        instructions = [
            "Arrow keys - Move spaceship",
            "SPACE - Shoot enemies",
            "P - Pause game",
            "Collect R - Rapid fire",
            "Collect S - Shield",
            "Collect + - Extra life",
            "Defeat the boss to advance",
            "Complete all 5 levels to win"
        ]

        for i, line in enumerate(instructions):

            draw_text(
                line,
                font,
                WHITE,
                WIDTH // 2,
                230 + i * 40
            )

        draw_text(
            "ENTER - RETURN TO MENU",
            font,
            GREEN,
            WIDTH // 2,
            590
        )

    elif state == "playing":

        # Player
        if hit_timer <= 0 or (hit_timer // 100) % 2 == 0:
            draw_player()

        # Player bullets
        for bullet in bullets:

            pygame.draw.rect(
                screen,
                CYAN,
                bullet,
                border_radius=5
            )

        # Enemies
        for enemy in enemies:
            draw_enemy(enemy)

        # Boss
        draw_boss()

        # Boss bullets
        for bullet in boss_bullets:

            pygame.draw.rect(
                screen,
                RED,
                bullet,
                border_radius=5
            )

        # Powerups
        draw_powerups()

        # Effects
        update_particles()

        # HUD
        draw_hud()

        draw_text(
            "P - PAUSE",
            small_font,
            WHITE,
            WIDTH // 2,
            HEIGHT - 15
        )

    elif state == "paused":

        draw_text(
            "GAME PAUSED",
            big_font,
            YELLOW,
            WIDTH // 2,
            220
        )

        draw_text(
            "P - RESUME",
            font,
            GREEN,
            WIDTH // 2,
            320
        )

        draw_text(
            "R - RESTART",
            font,
            WHITE,
            WIDTH // 2,
            370
        )

        draw_text(
            "M - MAIN MENU",
            font,
            WHITE,
            WIDTH // 2,
            420
        )

    elif state == "game_over":

        draw_text(
            "GAME OVER",
            big_font,
            RED,
            WIDTH // 2,
            220
        )

        draw_text(
            f"FINAL SCORE: {score}",
            font,
            WHITE,
            WIDTH // 2,
            310
        )

        draw_text(
            f"BEST SCORE: {high_score}",
            font,
            YELLOW,
            WIDTH // 2,
            360
        )

        draw_text(
            "ENTER - PLAY AGAIN",
            font,
            GREEN,
            WIDTH // 2,
            430
        )

        draw_text(
            "M - MAIN MENU",
            font,
            WHITE,
            WIDTH // 2,
            475
        )

    elif state == "victory":

        draw_text(
            "VICTORY!",
            big_font,
            GREEN,
            WIDTH // 2,
            210
        )

        draw_text(
            "GALAXY SAVED!",
            medium_font,
            CYAN,
            WIDTH // 2,
            290
        )

        draw_text(
            f"FINAL SCORE: {score}",
            font,
            WHITE,
            WIDTH // 2,
            360
        )

        draw_text(
            f"BEST SCORE: {high_score}",
            font,
            YELLOW,
            WIDTH // 2,
            410
        )

        draw_text(
            "ENTER - PLAY AGAIN",
            font,
            GREEN,
            WIDTH // 2,
            485
        )

        draw_text(
            "M - MAIN MENU",
            font,
            WHITE,
            WIDTH // 2,
            530
        )

    pygame.display.flip()

pygame.quit()
