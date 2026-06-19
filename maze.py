import pygame
import numpy as np
import heapq
from collections import deque
import time
import random
import os
import sys

# ========================== File Path Helpers ==========================

def resource_path(relative_path):
    """
    Works both when running normally with Python and when bundled with PyInstaller.
    Use this for read-only assets such as images.
    """
    try:
        base_path = sys._MEIPASS  # PyInstaller temporary folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def app_data_path(filename):
    """
    Safe path for files created/updated by the app, such as results.txt.
    When bundled as .exe, save beside the executable.
    """
    if getattr(sys, "frozen", False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, filename)


# ========================== Pygame Initialization ==========================

pygame.init()

# ========================== Constants ==========================

WIDTH, HEIGHT = 700, 760
GRID_TOP_MARGIN = 20
GRID_MAX_PIXEL_SIZE = 650
MAX_GRID_SIZE = 65

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 190, 0)
RED = (255, 0, 0)
BLUE = (0, 80, 255)
GRAY = (200, 200, 200)
YELLOW = (255, 220, 0)
BUTTON_COLOR = (100, 100, 100)
BUTTON_HOVER_COLOR = (150, 150, 150)
DARK_TEXT = (25, 25, 25)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Solver Game")


# ========================== Start Screen Image ==========================

def load_start_screen_image():
    """
    Load field1.png if it exists.
    If the image is missing, show a simple fallback background instead of crashing.
    """
    try:
        image = pygame.image.load(resource_path("field1.png"))
        return pygame.transform.scale(image, (WIDTH, HEIGHT))
    except Exception:
        fallback = pygame.Surface((WIDTH, HEIGHT))
        fallback.fill((20, 25, 35))
        font_big = pygame.font.SysFont(None, 58)
        font_small = pygame.font.SysFont(None, 32)

        title = font_big.render("AI Maze Solver", True, WHITE)
        subtitle = font_small.render("A*, BFS and DFS pathfinding visualization", True, GRAY)

        fallback.blit(title, title.get_rect(center=(WIDTH // 2, 180)))
        fallback.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 240)))
        return fallback


start_screen_image = load_start_screen_image()


# ========================== Utility Functions ==========================

def get_cell_size(grid_size):
    return max(4, GRID_MAX_PIXEL_SIZE // max(1, grid_size))


def get_grid_origin(grid_size):
    cell_size = get_cell_size(grid_size)
    grid_pixel_size = cell_size * grid_size
    left = (WIDTH - grid_pixel_size) // 2
    top = GRID_TOP_MARGIN
    return left, top, cell_size, grid_pixel_size


def pixel_to_grid(pos, grid_size):
    mouse_x, mouse_y = pos
    left, top, cell_size, grid_pixel_size = get_grid_origin(grid_size)

    if not (left <= mouse_x < left + grid_pixel_size and top <= mouse_y < top + grid_pixel_size):
        return None

    col = (mouse_x - left) // cell_size
    row = (mouse_y - top) // cell_size

    if 0 <= row < grid_size and 0 <= col < grid_size:
        return int(row), int(col)

    return None


def heuristics(a, b):
    return abs(b[0] - a[0]) + abs(b[1] - a[1])


def reconstruct_path(came_from, current):
    path = []
    while current in came_from and came_from[current] is not None:
        path.append(current)
        current = came_from[current]
    return path[::-1]


def is_valid(grid, node):
    x, y = node
    return 0 <= x < len(grid) and 0 <= y < len(grid[0]) and grid[x][y] == 0


# ========================== Pathfinding Algorithms ==========================

def astar(grid, start, goal):
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    came_from = {start: None}
    gscore = {start: 0}
    fscore = {start: heuristics(start, goal)}
    openlist = [(fscore[start], start)]
    visited = set()
    iterations = 0

    while openlist:
        iterations += 1
        current = heapq.heappop(openlist)[1]

        if current in visited:
            continue
        visited.add(current)

        if current == goal:
            return reconstruct_path(came_from, current), iterations

        for dx, dy in directions:
            neighbor = (current[0] + dx, current[1] + dy)
            if is_valid(grid, neighbor):
                temp_gscore = gscore[current] + 1
                if temp_gscore < gscore.get(neighbor, float("inf")):
                    came_from[neighbor] = current
                    gscore[neighbor] = temp_gscore
                    fscore[neighbor] = temp_gscore + heuristics(neighbor, goal)
                    heapq.heappush(openlist, (fscore[neighbor], neighbor))

    return [], iterations


def bfs(grid, start, goal):
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    queue = deque([start])
    came_from = {start: None}
    iterations = 0

    while queue:
        iterations += 1
        current = queue.popleft()

        if current == goal:
            return reconstruct_path(came_from, current), iterations

        for dx, dy in directions:
            neighbor = (current[0] + dx, current[1] + dy)
            if is_valid(grid, neighbor) and neighbor not in came_from:
                queue.append(neighbor)
                came_from[neighbor] = current

    return [], iterations


def dfs(grid, start, goal):
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    stack = [start]
    came_from = {start: None}
    iterations = 0

    while stack:
        iterations += 1
        current = stack.pop()

        if current == goal:
            return reconstruct_path(came_from, current), iterations

        for dx, dy in directions:
            neighbor = (current[0] + dx, current[1] + dy)
            if is_valid(grid, neighbor) and neighbor not in came_from:
                stack.append(neighbor)
                came_from[neighbor] = current

    return [], iterations


# ========================== Pygame GUI ==========================

def draw_grid(grid, path, start, goal, message=None):
    screen.fill(WHITE)

    grid_size = len(grid)
    left, top, cell_size, grid_pixel_size = get_grid_origin(grid_size)

    for row in range(grid_size):
        for col in range(grid_size):
            color = WHITE

            if grid[row][col] == 1:
                color = BLACK
            elif (row, col) == start:
                color = RED
            elif (row, col) == goal:
                color = BLUE
            elif (row, col) in path:
                color = GREEN

            pygame.draw.rect(
                screen,
                color,
                (
                    left + col * cell_size,
                    top + row * cell_size,
                    max(1, cell_size - 1),
                    max(1, cell_size - 1),
                ),
            )

    # Draw grid border
    pygame.draw.rect(screen, GRAY, (left, top, grid_pixel_size, grid_pixel_size), 2)

    # Message area
    if message:
        msg_font = pygame.font.SysFont(None, 30)
        msg_text = msg_font.render(message, True, RED)
        screen.blit(msg_text, (50, 675))

    # Draw the "Go" button
    go_button_rect = pygame.Rect(220, 710, 100, 40)
    back_button_rect = pygame.Rect(380, 710, 150, 40)

    mouse_pos = pygame.mouse.get_pos()

    pygame.draw.rect(
        screen,
        BUTTON_HOVER_COLOR if go_button_rect.collidepoint(mouse_pos) else BUTTON_COLOR,
        go_button_rect,
        border_radius=6,
    )

    pygame.draw.rect(
        screen,
        BUTTON_HOVER_COLOR if back_button_rect.collidepoint(mouse_pos) else BUTTON_COLOR,
        back_button_rect,
        border_radius=6,
    )

    font = pygame.font.SysFont(None, 36)
    go_text = font.render("Go", True, WHITE)
    back_text = font.render("Start", True, WHITE)

    screen.blit(go_text, go_text.get_rect(center=go_button_rect.center))
    screen.blit(back_text, back_text.get_rect(center=back_button_rect.center))

    pygame.display.flip()

    return go_button_rect, back_button_rect


def draw_menu(input_text, message=None):
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 50)
    small_font = pygame.font.SysFont(None, 28)

    text = font.render(f"Enter Grid Size (1-{MAX_GRID_SIZE}):", True, BLACK)
    screen.blit(text, (50, 100))

    pygame.draw.rect(screen, BLACK, (50, 200, 600, 50), 2)
    input_surface = font.render(input_text, True, BLACK)
    screen.blit(input_surface, (60, 210))

    help_text = small_font.render("Press Enter after typing the grid size.", True, DARK_TEXT)
    screen.blit(help_text, (50, 270))

    if message:
        msg_text = small_font.render(message, True, RED)
        screen.blit(msg_text, (50, 315))

    pygame.display.flip()


def draw_algorithm_menu():
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 55)

    title = font.render("Select Algorithm:", True, BLACK)
    screen.blit(title, (50, 100))

    options = ["1. A*", "2. BFS", "3. DFS"]
    for i, option in enumerate(options):
        text = font.render(option, True, BLACK)
        screen.blit(text, (50, 170 + i * 60))

    small_font = pygame.font.SysFont(None, 30)
    note = small_font.render("Press 1, 2, or 3 to select an algorithm.", True, DARK_TEXT)
    screen.blit(note, (50, 390))

    pygame.display.flip()


def draw_start_results_buttons():
    screen.blit(start_screen_image, (0, 0))

    start_button_rect = pygame.Rect(250, 310, 220, 55)
    results_button_rect = pygame.Rect(250, 390, 220, 55)
    mouse_pos = pygame.mouse.get_pos()

    pygame.draw.rect(
        screen,
        BUTTON_HOVER_COLOR if start_button_rect.collidepoint(mouse_pos) else BUTTON_COLOR,
        start_button_rect,
        border_radius=8,
    )

    pygame.draw.rect(
        screen,
        BUTTON_HOVER_COLOR if results_button_rect.collidepoint(mouse_pos) else BUTTON_COLOR,
        results_button_rect,
        border_radius=8,
    )

    font = pygame.font.SysFont(None, 38)
    start_text = font.render("Start Game", True, WHITE)
    results_text = font.render("Results", True, WHITE)

    screen.blit(start_text, start_text.get_rect(center=start_button_rect.center))
    screen.blit(results_text, results_text.get_rect(center=results_button_rect.center))

    pygame.display.flip()

    return start_button_rect, results_button_rect


# ========================== Results Handling ==========================

def save_results_to_file(algorithm_name, iterations, time_taken, path, start, goal):
    with open(app_data_path("results.txt"), "a", encoding="utf-8") as file:
        file.write("\n=== New Result ===\n")
        file.write(f"Algorithm: {algorithm_name}\n")
        file.write(f"Iterations: {iterations}\n")
        file.write(f"Time Taken: {time_taken:.4f} seconds\n")
        file.write(f"Start: {start}\n")
        file.write(f"Goal: {goal}\n")
        file.write(f"Path Length: {len(path)}\n")


def get_last_result():
    try:
        with open(app_data_path("results.txt"), "r", encoding="utf-8") as file:
            lines = file.readlines()
            if lines:
                return "".join(lines[-8:])
    except FileNotFoundError:
        pass

    return "No results found"


def display_results():
    last_result = get_last_result()
    screen.fill(WHITE)

    title_font = pygame.font.SysFont(None, 46)
    font = pygame.font.SysFont(None, 30)

    title = title_font.render("Latest Result", True, BLACK)
    screen.blit(title, (50, 35))

    y_pos = 100
    for line in last_result.split("\n"):
        if line.strip():
            text = font.render(line, True, BLACK)
            screen.blit(text, (50, y_pos))
            y_pos += 32

    back_button_rect = pygame.Rect(300, 690, 120, 45)
    pygame.draw.rect(screen, BUTTON_COLOR, back_button_rect, border_radius=6)

    back_text = font.render("Back", True, WHITE)
    screen.blit(back_text, back_text.get_rect(center=back_button_rect.center))

    pygame.display.flip()

    return back_button_rect


# ========================== Grid Generation ==========================

def generate_random_obstacles(grid, obstacle_probability=0.35):
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if random.random() < obstacle_probability:
                grid[row][col] = 1


# ========================== Main Program ==========================

def main():
    grid_size = 0
    grid = None
    start = None
    goal = None
    selected_algorithm = None
    running = True
    menu_state = "start_menu"
    input_text = ""
    path = []
    algorithm_name = ""
    message = None
    input_message = None
    clock = pygame.time.Clock()

    while running:
        if menu_state == "start_menu":
            start_button_rect, results_button_rect = draw_start_results_buttons()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if start_button_rect.collidepoint(event.pos):
                        menu_state = "grid_size"
                        input_text = ""
                        input_message = None
                        message = None

                    elif results_button_rect.collidepoint(event.pos):
                        menu_state = "show_results"

        elif menu_state == "show_results":
            back_button_rect = display_results()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if back_button_rect.collidepoint(event.pos):
                        menu_state = "start_menu"

        elif menu_state == "grid_size":
            draw_menu(input_text, input_message)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if input_text.isdigit():
                            grid_size = int(input_text)

                            if 1 <= grid_size <= MAX_GRID_SIZE:
                                grid = np.zeros((grid_size, grid_size), dtype=int)
                                generate_random_obstacles(grid)
                                menu_state = "algorithm"
                                input_message = None
                            else:
                                input_message = f"Please enter a number between 1 and {MAX_GRID_SIZE}."

                        else:
                            input_message = "Please enter a valid number."

                        input_text = ""

                    elif event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]

                    else:
                        if event.unicode.isdigit() and len(input_text) < 2:
                            input_text += event.unicode

        elif menu_state == "algorithm":
            draw_algorithm_menu()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        selected_algorithm = astar
                        algorithm_name = "A*"
                        menu_state = "editing"
                        start = None
                        goal = None
                        path = []
                        message = "Click once for Start, then click another cell for Goal."

                    elif event.key == pygame.K_2:
                        selected_algorithm = bfs
                        algorithm_name = "BFS"
                        menu_state = "editing"
                        start = None
                        goal = None
                        path = []
                        message = "Click once for Start, then click another cell for Goal."

                    elif event.key == pygame.K_3:
                        selected_algorithm = dfs
                        algorithm_name = "DFS"
                        menu_state = "editing"
                        start = None
                        goal = None
                        path = []
                        message = "Click once for Start, then click another cell for Goal."

        elif menu_state == "editing":
            go_button_rect, back_button_rect = draw_grid(grid, path, start, goal, message)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Important: check buttons BEFORE checking grid clicks
                    if go_button_rect.collidepoint(event.pos):
                        if selected_algorithm and start is not None and goal is not None:
                            start_time = time.time()
                            path, iterations = selected_algorithm(grid, start, goal)
                            time_taken = time.time() - start_time

                            save_results_to_file(algorithm_name, iterations, time_taken, path, start, goal)

                            if not path and start != goal:
                                message = "Path not found!"
                            else:
                                message = f"{algorithm_name} completed. Path length: {len(path)}"
                        else:
                            message = "Please select both Start and Goal first."

                    elif back_button_rect.collidepoint(event.pos):
                        menu_state = "start_menu"
                        start = None
                        goal = None
                        path = []
                        message = None

                    else:
                        grid_pos = pixel_to_grid(event.pos, grid_size)

                        if grid_pos is not None:
                            row, col = grid_pos

                            # Make selected start/goal cells walkable
                            grid[row][col] = 0

                            if start is None:
                                start = (row, col)
                                goal = None
                                path = []
                                message = "Start selected. Now click the Goal cell."

                            elif goal is None:
                                goal = (row, col)
                                path = []
                                message = "Goal selected. Click Go to solve."

                            else:
                                # If both are selected, clicking again starts a new selection
                                start = (row, col)
                                goal = None
                                path = []
                                message = "New Start selected. Now click the Goal cell."

        clock.tick(30)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
