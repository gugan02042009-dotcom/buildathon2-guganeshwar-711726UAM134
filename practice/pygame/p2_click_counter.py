
import pygame

pygame.init()

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Click Counter")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 72)

clicks = 0
circles = []

running = True

while running:

    # 1. EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            clicks += 1
            circles.append(event.pos)

    # 2. DRAW
    screen.fill((30, 30, 46))

    text = font.render(
        f"Clicks: {clicks}", True, (255, 255, 255)
    )

    screen.blit(text, text.get_rect(center=(400, 300)))

    for pos in circles:
        pygame.draw.circle(
            screen, (255, 200, 0), pos, 10
        )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

