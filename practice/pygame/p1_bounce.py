"""
🟢 EASY · Exercise P1: Bouncing ball
Task: a ball moves diagonally and BOUNCES off all 4 walls.

1. TYPE the code from 03-PRACTICE.md, Exercise P1, below this box (replace the line that says so).
2. Run it (terminal in the practice/pygame folder):
       python p1_bounce.py
   Close the window to stop.
3. "Your turn": make the change from the guide, so this file shows YOUR work.
4. Push your practice (see the end of 03-PRACTICE.md).
"""
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bouncing Ball")
clock = pygame.time.Clock()

ball = pygame.Rect(100, 100, 60, 60)
dx, dy = 7, 6
color = (0, 180, 255)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    ball.x += dx
    ball.y += dy
    if ball.left <= 0 or ball.right >= WIDTH:
        dx = -dx
    if ball.top <= 0 or ball.bottom >= HEIGHT:
        dy = -dy

    screen.fill((20, 20, 35))
    pygame.draw.ellipse(screen, color, ball)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
