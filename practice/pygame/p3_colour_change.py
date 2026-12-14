"""
🔴 HARD · Exercise P3: Colour change
Task: the background changes to a random colour each time you press SPACE.

1. Copy the code from 03-PRACTICE.md, Exercise P3, below this box, and read "How it works".
2. Run it (terminal in the practice/pygame folder):
       python p3_colour_change.py
   Close the window to stop.
3. "Your turn": add the R / G / B keys from the guide, so this file shows YOUR work.
4. Push your practice (see the end of 03-PRACTICE.md).
"""
import random

import pygame

# Put the code from the guide here.

pygame.init()

# Create window
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Colour Change")

clock = pygame.time.Clock()

# Initial background colour
background = (30, 30, 46)

running = True

while running:

    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Random colour using SPACE
            if event.key == pygame.K_SPACE:
                background = (
                    random.randint(0, 255),
                    random.randint(0, 255),
                    random.randint(0, 255)
                )

            # Red colour
            elif event.key == pygame.K_r:
                background = (255, 0, 0)

            # Green colour
            elif event.key == pygame.K_g:
                background = (0, 255, 0)

            # Blue colour
            elif event.key == pygame.K_b:
                background = (0, 0, 255)

    # DRAW
    screen.fill(background)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
