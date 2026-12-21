import cv2
import numpy as np
import pygame
import random
import time
from pathlib import Path

# ---------------- SETTINGS ----------------

FILE = "photo.jpg"

WIDTH = 1000
HEIGHT = 650

FONT_SIZE = 10
ANIMATION_TIME = 3

ASCII_CHARS = " .:-=+*#%@"

BACKGROUND = (0, 0, 0)

# ------------------------------------------

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ASCII Magic | Suryash")

clock = pygame.time.Clock()

font = pygame.font.SysFont(
    "Menlo",
    FONT_SIZE,
    bold=True
)

path = Path(__file__).parent / FILE

if not path.exists():
    pygame.quit()
    raise FileNotFoundError(f"File nahi mili: {path}")

is_video = path.suffix.lower() in (
    ".mp4", ".mov", ".avi", ".mkv"
)

cap = None

# Read photo or video

if is_video:

    cap = cv2.VideoCapture(str(path))

    success, frame = cap.read()

    if not success:
        cap.release()
        pygame.quit()
        raise ValueError("Video open nahi hui")

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not np.isfinite(fps) or fps <= 0:
        fps = 30

else:

    frame = cv2.imread(str(path))

    if frame is None:
        pygame.quit()
        raise ValueError("Photo open nahi hui")

    fps = 30


# Calculate character dimensions

char_width, char_height = font.size("M")

original_height, original_width = frame.shape[:2]

scale = min(
    WIDTH / original_width,
    HEIGHT / original_height
)

cols = max(1, int(original_width * scale / char_width))
rows = max(1, int(original_height * scale / char_height))

offset_x = (WIDTH - cols * char_width) // 2
offset_y = (HEIGHT - rows * char_height) // 2


# Prepare ASCII characters

characters = []

for i, char in enumerate(ASCII_CHARS):

    brightness = int(
        255 * i / (len(ASCII_CHARS) - 1)
    )

    color = (
        brightness,
        brightness,
        brightness
    )

    surface = font.render(char, True, color)

    characters.append(surface)


# Convert image into ASCII values

def convert_to_ascii(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    small = cv2.resize(
        gray,
        (cols, rows),
        interpolation=cv2.INTER_AREA
    )

    normalized = small.astype(np.float32) / 255

    normalized = np.power(normalized, 0.75)

    indices = (
        normalized * (len(ASCII_CHARS) - 1)
    ).astype(np.int32)

    return indices


# Generate random particle positions

def create_particles():

    particles = []

    for row in range(rows):

        for col in range(cols):

            start_x = random.randint(0, WIDTH)
            start_y = random.randint(0, HEIGHT)

            target_x = offset_x + col * char_width
            target_y = offset_y + row * char_height

            delay = random.uniform(0, 0.3)

            particles.append(
                (
                    start_x,
                    start_y,
                    target_x,
                    target_y,
                    delay
                )
            )

    return particles


particles = create_particles()

ascii_frame = convert_to_ascii(frame)

start_time = time.monotonic()
next_frame = start_time + ANIMATION_TIME

running = True

# Main animation loop

while running:

    now = time.monotonic()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_r:

                particles = create_particles()
                start_time = now
                next_frame = now + ANIMATION_TIME

                if is_video:

                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

                    success, frame = cap.read()

                    if success:
                        ascii_frame = convert_to_ascii(frame)

    elapsed = now - start_time

    progress = min(
        elapsed / ANIMATION_TIME,
        1.0
    )

    # Play video after particle animation

    if is_video and progress >= 1 and now >= next_frame:

        success, frame = cap.read()

        if not success:

            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            success, frame = cap.read()

        if success:
            ascii_frame = convert_to_ascii(frame)

        next_frame = now + 1 / fps

    screen.fill(BACKGROUND)

    # Draw ASCII particles

    index = 0

    for row in range(rows):

        for col in range(cols):

            value = ascii_frame[row, col]

            sx, sy, tx, ty, delay = particles[index]

            index += 1

            if value == 0:
                continue

            if progress < 1:

                t = (progress - delay) / (1 - delay)

                t = max(0, min(1, t))

                # Smooth animation

                t = t * t * (3 - 2 * t)

                x = sx + (tx - sx) * t
                y = sy + (ty - sy) * t

            else:

                x = tx
                y = ty

            screen.blit(
                characters[value],
                (int(x), int(y))
            )

    pygame.display.flip()

    clock.tick(60)


# Close program

if cap is not None:
    cap.release()

pygame.quit()