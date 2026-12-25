"""
NEON RUSH - Python Arcade Racing Game
-------------------------------------
Install:  py -m pip install pygame
Run:      py neon_rush.py

CONTROLS
A / LEFT       Move left
D / RIGHT      Move right
SPACE / ENTER  Start or restart
P              Pause / resume
ESC            Quit
"""

import asyncio
import random
from pathlib import Path

import pygame


# -------------------- INITIAL SETUP --------------------

pygame.init()

WIDTH = 800
HEIGHT = 700
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON RUSH")
clock = pygame.time.Clock()

# -------------------- COLORS --------------------

BLACK = (5, 8, 20)
ROAD = (24, 29, 47)
ROAD_LINE = (75, 220, 235)
WHITE = (245, 248, 255)
GREY = (145, 160, 185)
CYAN = (40, 230, 235)
PINK = (255, 70, 145)
YELLOW = (255, 215, 75)
RED = (255, 85, 95)
GREEN = (90, 235, 150)
PURPLE = (160, 115, 255)

# -------------------- ROAD SETTINGS --------------------

ROAD_LEFT = 160
ROAD_RIGHT = 640
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

LANE_COUNT = 3
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT
PLAYER_Y = HEIGHT - 115

PLAYER_WIDTH = 46
PLAYER_HEIGHT = 78

BEST_SCORE_FILE = Path(__file__).with_name("neon_rush_best.txt")

# -------------------- FONTS --------------------

FONT = pygame.font.SysFont("consolas", 24, bold=True)
SMALL_FONT = pygame.font.SysFont("consolas", 17)
BIG_FONT = pygame.font.SysFont("consolas", 54, bold=True)
TITLE_FONT = pygame.font.SysFont("consolas", 66, bold=True)


def lane_center(lane):
    """Return the horizontal center of a lane."""
    return ROAD_LEFT + lane * LANE_WIDTH + LANE_WIDTH // 2


def draw_text(text, font, color, center):
    """Draw centered text on the game screen."""
    image = font.render(str(text), True, color)
    rect = image.get_rect(center=center)
    screen.blit(image, rect)


def draw_panel(rect, border_color=CYAN):
    """Draw a dark panel with a neon border."""
    pygame.draw.rect(screen, (12, 18, 36), rect, border_radius=16)
    pygame.draw.rect(screen, border_color, rect, 2, border_radius=16)


# -------------------- PLAYER CAR --------------------

class Player:
    def __init__(self):
        self.lane = 1
        self.x = float(lane_center(self.lane))
        self.rect = pygame.Rect(
            0, 0, PLAYER_WIDTH, PLAYER_HEIGHT
        )
        self.rect.center = (int(self.x), PLAYER_Y)

    def move(self, direction):
        """Move one lane left or right."""
        self.lane += direction
        self.lane = max(0, min(LANE_COUNT - 1, self.lane))

    def update(self):
        """Smoothly move toward the selected lane."""
        target_x = lane_center(self.lane)
        self.x += (target_x - self.x) * 0.22
        self.rect.center = (round(self.x), PLAYER_Y)

    def draw(self):
        x, y = self.rect.center

        # Neon glow
        glow = pygame.Surface((100, 110), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (30, 220, 235, 45), (10, 10, 80, 90))
        screen.blit(glow, (x - 50, y - 55))

        # Wheels
        for wheel_x in (x - 25, x + 19):
            pygame.draw.rect(
                screen, BLACK,
                (wheel_x, y - 25, 6, 18), border_radius=3
            )
            pygame.draw.rect(
                screen, BLACK,
                (wheel_x, y + 10, 6, 18), border_radius=3
            )

        # Car body
        pygame.draw.rect(
            screen, CYAN,
            (x - 21, y - 39, 42, 78), border_radius=10
        )

        # Windows
        pygame.draw.rect(
            screen, (17, 48, 73),
            (x - 14, y - 23, 28, 22), border_radius=6
        )
        pygame.draw.rect(
            screen, (17, 48, 73),
            (x - 14, y + 8, 28, 16), border_radius=5
        )

        # Lights
        pygame.draw.rect(screen, WHITE, (x - 16, y - 34, 9, 5))
        pygame.draw.rect(screen, WHITE, (x + 7, y - 34, 9, 5))
        pygame.draw.rect(screen, PINK, (x - 23, y - 12, 4, 14))
        pygame.draw.rect(screen, PINK, (x + 19, y - 12, 4, 14))


# -------------------- TRAFFIC --------------------

class TrafficCar:
    COLORS = [RED, YELLOW, PURPLE, GREEN]

    def __init__(self, lane, speed):
        self.lane = lane
        self.x = lane_center(lane)
        self.y = -90
        self.speed = speed
        self.color = random.choice(self.COLORS)
        self.rect = pygame.Rect(0, 0, 44, 72)
        self.rect.center = (self.x, self.y)

    def update(self, road_speed):
        self.y += self.speed + road_speed
        self.rect.center = (self.x, round(self.y))

    def draw(self):
        x, y = self.rect.center

        # Wheels
        for wheel_x in (x - 24, x + 19):
            pygame.draw.rect(
                screen, BLACK,
                (wheel_x, y - 23, 6, 16), border_radius=2
            )
            pygame.draw.rect(
                screen, BLACK,
                (wheel_x, y + 8, 6, 16), border_radius=2
            )

        # Body and windows
        pygame.draw.rect(
            screen, self.color,
            (x - 20, y - 36, 40, 72), border_radius=9
        )
        pygame.draw.rect(
            screen, (35, 43, 65),
            (x - 13, y - 22, 26, 18), border_radius=5
        )
        pygame.draw.rect(
            screen, (35, 43, 65),
            (x - 13, y + 7, 26, 14), border_radius=4
        )

        # Rear lights
        pygame.draw.rect(screen, YELLOW, (x - 15, y + 28, 8, 4))
        pygame.draw.rect(screen, YELLOW, (x + 7, y + 28, 8, 4))


# -------------------- PARTICLES --------------------

class Particle:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-4, 2)
        self.life = random.randint(18, 32)
        self.color = random.choice([CYAN, PINK, YELLOW, WHITE])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self):
        if self.life > 0:
            radius = max(1, self.life // 7)
            pygame.draw.circle(
                screen, self.color,
                (round(self.x), round(self.y)), radius
            )


# -------------------- BACKGROUND --------------------

def draw_background(road_offset):
    screen.fill(BLACK)

    # Background stars
    for i in range(45):
        x = (i * 97 + 31) % WIDTH
        y = (i * 137 + 19) % HEIGHT
        pygame.draw.circle(screen, (35, 55, 80), (x, y), 1)

    # Road
    pygame.draw.rect(
        screen, ROAD,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Neon road edges
    pygame.draw.line(
        screen, ROAD_LINE,
        (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 3
    )
    pygame.draw.line(
        screen, ROAD_LINE,
        (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 3
    )

    # Moving lane markings
    for lane_line in (
        ROAD_LEFT + LANE_WIDTH,
        ROAD_LEFT + 2 * LANE_WIDTH
    ):
        for y in range(-80, HEIGHT + 80, 90):
            marker_y = (y + road_offset) % (HEIGHT + 90) - 45
            pygame.draw.rect(
                screen, (100, 110, 135),
                (lane_line - 2, marker_y, 4, 42),
                border_radius=2
            )


# -------------------- SCORE AND SAVE --------------------

def load_best_score():
    try:
        return max(
            0,
            int(BEST_SCORE_FILE.read_text(encoding="utf-8").strip())
        )
    except (OSError, ValueError):
        return 0


def save_best_score(score):
    try:
        BEST_SCORE_FILE.write_text(str(score), encoding="utf-8")
    except OSError:
        pass


def draw_hud(score, best_score, level):
    draw_panel(pygame.Rect(18, 18, 155, 72))
    screen.blit(
        SMALL_FONT.render("SCORE", True, GREY), (32, 27)
    )
    screen.blit(
        FONT.render(f"{score:06d}", True, WHITE), (32, 48)
    )

    draw_panel(
        pygame.Rect(WIDTH - 173, 18, 155, 72), YELLOW
    )
    screen.blit(
        SMALL_FONT.render("BEST", True, GREY),
        (WIDTH - 157, 27)
    )
    screen.blit(
        FONT.render(f"{best_score:06d}", True, YELLOW),
        (WIDTH - 157, 48)
    )

    draw_text(
        f"LEVEL {level}", SMALL_FONT, CYAN,
        (WIDTH // 2, 35)
    )


# -------------------- MENUS --------------------

def draw_overlay(title, messages, accent=CYAN):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(105, 190, 590, 310)
    pygame.draw.rect(
        screen, (12, 18, 36), box, border_radius=20
    )
    pygame.draw.rect(
        screen, accent, box, 2, border_radius=20
    )

    draw_text(
        title, TITLE_FONT, accent,
        (WIDTH // 2, 255)
    )

    for index, message in enumerate(messages):
        draw_text(
            message, SMALL_FONT, WHITE,
            (WIDTH // 2, 330 + index * 38)
        )


# -------------------- GAME RESET --------------------

def reset_game():
    return {
        "player": Player(),
        "traffic": [],
        "particles": [],
        "score": 0,
        "frame": 0,
        "road_offset": 0,
        "spawn_timer": 0,
        "state": "playing",
    }


# -------------------- MAIN LOOP --------------------

async def main():
    best_score = load_best_score()

    game = reset_game()
    game["state"] = "menu"

    running = True

    while running:
        clock.tick(FPS)

        # -------- Events --------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif game["state"] in ("menu", "gameover"):
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        game = reset_game()

                elif game["state"] == "playing":
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        game["player"].move(-1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        game["player"].move(1)
                    elif event.key == pygame.K_p:
                        game["state"] = "paused"

                elif game["state"] == "paused":
                    if event.key == pygame.K_p:
                        game["state"] = "playing"

        # -------- Update --------
        if game["state"] == "playing":
            game["frame"] += 1

            player = game["player"]
            traffic = game["traffic"]
            particles = game["particles"]

            level = 1 + game["score"] // 500
            road_speed = min(9, 3 + level * 0.45)

            player.update()
            game["road_offset"] = (
                game["road_offset"] + road_speed * 2
            ) % (HEIGHT + 90)

            # Spawn traffic with space between cars
            game["spawn_timer"] += 1
            spawn_interval = max(30, 82 - level * 5)

            if game["spawn_timer"] >= spawn_interval:
                game["spawn_timer"] = 0

                available_lanes = [
                    lane for lane in range(LANE_COUNT)
                    if not any(
                        car.lane == lane and car.y < 150
                        for car in traffic
                    )
                ]

                if available_lanes:
                    lane = random.choice(available_lanes)
                    traffic.append(
                        TrafficCar(
                            lane,
                            random.uniform(0.5, 1.8)
                        )
                    )

            # Update traffic and check collisions
            for car in traffic[:]:
                car.update(road_speed)

                if car.y > HEIGHT + 70:
                    traffic.remove(car)
                    game["score"] += 25
                    continue

                player_hitbox = player.rect.inflate(-12, -12)
                traffic_hitbox = car.rect.inflate(-10, -10)

                if player_hitbox.colliderect(traffic_hitbox):
                    game["state"] = "gameover"

                    if game["score"] > best_score:
                        best_score = game["score"]
                        save_best_score(best_score)

                    for _ in range(35):
                        particles.append(
                            Particle(player.rect.centerx,
                                     player.rect.centery)
                        )
                    break

            # Increase score while playing
            if game["state"] == "playing":
                game["score"] += 1

            # Update particles
            for particle in particles[:]:
                particle.update()
                if particle.life <= 0:
                    particles.remove(particle)

        # -------- Draw --------
        draw_background(game["road_offset"])

        for car in game["traffic"]:
            car.draw()

        for particle in game["particles"]:
            particle.draw()

        if game["state"] != "gameover":
            game["player"].draw()

        score = game["score"]
        level = 1 + score // 500
        draw_hud(score, best_score, level)

        if game["state"] == "menu":
            draw_overlay("NEON RUSH", [
                "DODGE THE TRAFFIC. BEAT YOUR BEST.",
                "A / LEFT  -  MOVE LEFT",
                "D / RIGHT -  MOVE RIGHT",
                "PRESS SPACE TO START"
            ])

        elif game["state"] == "paused":
            draw_overlay("PAUSED", [
                "Take a break.",
                "Press P to resume",
                "Press ESC to quit"
            ], YELLOW)

        elif game["state"] == "gameover":
            draw_overlay("GAME OVER", [
                f"Your score: {score}",
                f"Best score: {best_score}",
                "Press SPACE to play again",
                "Press ESC to quit"
            ], PINK)

        pygame.display.flip()

    pygame.quit()
    return


if __name__ == "__main__":
    asyncio.run(main())