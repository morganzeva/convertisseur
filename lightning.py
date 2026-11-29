
import math
import os
import sys
import time

print("art by @nsi.uhqw", flush=True)
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame

W, H = 960, 760
FPS_RECORD = 30
DURATION = 10.0
FONT_SIZE = 10

BG = (0, 0, 0)
RAMP = " .,:;!+*ox%#@"
CYCLE = 3.2

RECORD = "--record" in sys.argv
OUT_DIR = "frames"

if RECORD:
    os.makedirs(OUT_DIR, exist_ok=True)

pygame.init()

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("lightning.py")

font = pygame.font.SysFont(
    "consolas,menlo,dejavusansmono,liberationmono,couriernew",
    FONT_SIZE,
    bold=True
)

cw, ch = font.size("M")
COLS, ROWS = W // cw, H // ch

RAMP_ARR = np.array(list(RAMP))

rng = np.random.default_rng(42)

rain = []

for i in range(250):
    rain.append((
        rng.integers(0, COLS),
        rng.integers(0, ROWS),
        rng.integers(1, 4)
    ))


def build_bolt(seed):
    """Construit un éclair avec ses ramifications."""

    gen = np.random.default_rng(seed)

    x = int(gen.integers(COLS // 2 - 15, COLS // 2 + 15))
    y = 2

    points = [(x, y)]
    branches = []

    while y < ROWS - 10:
        x += int(gen.integers(-7, 8))
        y += int(gen.integers(3, 8))

        x = max(5, min(COLS - 5, x))
        y = min(ROWS - 5, y)

        points.append((x, y))

        if gen.random() < 0.30:
            bx, by = x, y
            branch = [(bx, by)]

            for j in range(int(gen.integers(3, 8))):
                bx += int(gen.integers(-9, 10))
                by += int(gen.integers(2, 5))

                bx = max(2, min(COLS - 2, bx))
                by = min(ROWS - 2, by)

                branch.append((bx, by))

            branches.append(branch)

    return points, branches


def draw_bolt(surface, points, branches, power):
    """Dessine l'éclair avec un effet lumineux."""

    if len(points) < 2:
        return

    blue = (30, 70, 255)
    cyan = (50, 180, 255)
    white = (220, 245, 255)

    width = max(1, int(power * 4))

    # Halo lumineux
    pygame.draw.lines(
        surface,
        blue,
        False,
        points,
        width + 5
    )

    # Lumière bleue
    pygame.draw.lines(
        surface,
        cyan,
        False,
        points,
        width + 2
    )

    # Corps blanc de l'éclair
    pygame.draw.lines(
        surface,
        white,
        False,
        points,
        width
    )

    # Ramifications
    for branch in branches:

        if len(branch) < 2:
            continue

        pygame.draw.lines(
            surface,
            blue,
            False,
            branch,
            max(1, width + 2)
        )

        pygame.draw.lines(
            surface,
            cyan,
            False,
            branch,
            max(1, width)
        )


def draw_rain(surface, frame):
    """Anime les gouttes de pluie."""

    for x, y, speed in rain:

        yy = (y + frame * speed) % ROWS

        color = (15, 35, 75)

        pygame.draw.line(
            surface,
            color,
            (x, yy),
            (x - 1, yy + 2),
            1
        )


def draw_clouds(surface, power):
    """Dessine des nuages sombres."""

    color = (
        25 + int(power * 15),
        30 + int(power * 15),
        55 + int(power * 35)
    )

    for x in range(5, COLS - 5, 15):

        y = 9 + int(math.sin(x * 0.15) * 2)

        pygame.draw.arc(
            surface,
            color,
            (x, y - 3, 15, 8),
            0,
            math.pi,
            1
        )

        pygame.draw.line(
            surface,
            color,
            (x, y + 1),
            (x + 12, y + 1),
            1
        )


def lightning_power(t):
    """Calcule l'intensité des flashs."""

    local = t % CYCLE

    first = math.exp(-((local - 0.18) / 0.09) ** 2)
    second = 0.8 * math.exp(-((local - 0.43) / 0.06) ** 2)

    return min(1.0, first + second)


def render_ascii(surface):
    """Transforme l'image en caractères ASCII."""

    pixels = pygame.surfarray.array3d(surface)

    pixels = np.transpose(pixels, (1, 0, 2))

    brightness = (
        pixels[:, :, 0] * 0.299
        + pixels[:, :, 1] * 0.587
        + pixels[:, :, 2] * 0.114
    )

    brightness = brightness / 255

    chars = RAMP_ARR[
        np.clip(
            (brightness * (len(RAMP) - 1)).astype(int),
            0,
            len(RAMP) - 1
        )
    ]

    for r in range(ROWS):
        for c in range(COLS):

            value = brightness[r, c]

            if value < 0.025:
                continue

            char = str(chars[r, c])

            color = tuple(
                int(v)
                for v in pixels[r, c]
            )

            text = font.render(char, True, color)

            screen.blit(
                text,
                (c * cw, r * ch)
            )


def main():

    clock = pygame.time.Clock()

    start = time.perf_counter()
    frame = 0

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_SPACE:
                    start = time.perf_counter()
                    frame = 0

        if RECORD:
            t = frame / FPS_RECORD
        else:
            t = time.perf_counter() - start

        if RECORD and t >= DURATION:
            break

        power = lightning_power(t)

        # Surface basse résolution
        surface = pygame.Surface(
            (COLS, ROWS)
        )

        surface.fill(BG)

        # Nuages et pluie
        draw_clouds(surface, power)
        draw_rain(surface, frame)

        # Génération des éclairs
        cycle_number = int(t // CYCLE)

        points, branches = build_bolt(cycle_number + 42)

        # Apparition de l'éclair
        if power > 0.04:

            draw_bolt(
                surface,
                points,
                branches,
                power
            )

        # Transformation ASCII
        screen.fill(BG)

        render_ascii(surface)

        # Flash général
        if power > 0.65:

            overlay = pygame.Surface((W, H))
            overlay.set_alpha(int(power * 20))
            overlay.fill((100, 140, 255))

            screen.blit(
                overlay,
                (0, 0),
                special_flags=pygame.BLEND_ADD
            )

        pygame.display.flip()

        if RECORD:

            pygame.image.save(
                screen,
                f"{OUT_DIR}/f_{frame:04d}.png"
            )

        else:
            clock.tick(60)

        frame += 1

    pygame.quit()


if __name__ == "__main__":
    main()
