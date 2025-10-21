import pygame
import numpy as np
import heapq
from collections import deque
import time
import random
import os

# ========================== Pygame Initialization ==========================
pygame.init()

# Constants
CELL_SIZE = 12  # Reduced cell size to fit larger grids
WIDTH, HEIGHT = 700, 700
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (200, 200, 200)
YELLOW = (255, 255, 0)
BUTTON_COLOR = (100, 100, 100)
BUTTON_HOVER_COLOR = (150, 150, 150)

# Load the picture for the start screen
start_screen_image = pygame.image.load("field1.png")  # Replace with your image file path
start_screen_image = pygame.transform.scale(start_screen_image, (WIDTH, HEIGHT))  # Resize to fit the screen

# ========================== Utility Functions ==========================

def heuristics(a, b):
    return abs(b[0] - a[0]) + abs(b[1] - a[1])

def reconstruct_path(came_from, current):
    path = []
    while current in came_from:
        path.append(current)
        current = came_from[current]
    return path[::-1]

def is_valid(grid, node):
    x, y = node
    return 0 <= x < len(grid) and 0 <= y < len(grid[0]) and grid[x][y] == 0

# ========================== Pathfinding Algorithms ==========================

def astar(grid, start, goal):
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]  # 8-connected
    came_from = {}
    gscore = {start: 0}
    fscore = {start: heuristics(start, goal)}
    openlist = [(fscore[start], start)]
    iterations = 0
    
    while openlist:
        iterations += 1
        current = heapq.heappop(openlist)[1]
        if current == goal:
            return reconstruct_path(came_from, current), iterations
        for dx, dy in directions:
            neighbor = (current[0] + dx, current[1] + dy)
            if is_valid(grid, neighbor):
                temp_gscore = gscore[current] + 1
                if temp_gscore < gscore.get(neighbor, float('inf')):
                    came_from[neighbor] = current
                    gscore[neighbor] = temp_gscore
                    fscore[neighbor] = temp_gscore + heuristics(neighbor, goal)
                    heapq.heappush(openlist, (fscore[neighbor], neighbor))
    return [], iterations

def bfs(grid, start, goal):
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]  # 8-connected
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
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]  # 8-connected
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
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            color = WHITE
            if grid[row][col] == 1:
                color = BLACK
            elif (row, col) == start:
                color = RED
            elif (row, col) == goal:
                color = BLUE
            elif (row, col) in path:
                color = GREEN
            pygame.draw.rect(screen, color, (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1))
    
    # Draw grid lines
    for row in range(len(grid) + 1):
        pygame.draw.line(screen, GRAY, (0, row * CELL_SIZE), (WIDTH, row * CELL_SIZE))
    for col in range(len(grid[0]) + 1):
        pygame.draw.line(screen, GRAY, (col * CELL_SIZE, 0), (col * CELL_SIZE, HEIGHT))
    
    # Draw the "Go" button
    go_button_rect = pygame.Rect(300, 650, 100, 40)  # Position and size of the button
    mouse_pos = pygame.mouse.get_pos()
    if go_button_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, BUTTON_HOVER_COLOR, go_button_rect)  # Hover effect
    else:
        pygame.draw.rect(screen, BUTTON_COLOR, go_button_rect)
    
    font = pygame.font.SysFont(None, 40)
    text = font.render("Go", True, WHITE)
    screen.blit(text, (330, 660))
    
    # Draw the "Back to Start" button
    back_button_rect = pygame.Rect(450, 650, 150, 40)  # Position and size of the button
    if back_button_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, BUTTON_HOVER_COLOR, back_button_rect)  # Hover effect
    else:
        pygame.draw.rect(screen, BUTTON_COLOR, back_button_rect)
    
    text = font.render("Start", True, WHITE)
    screen.blit(text, (460, 660))
    
    # Display message if any
    if message:
        msg_font = pygame.font.SysFont(None, 36)
        msg_text = msg_font.render(message, True, RED)
        screen.blit(msg_text, (50, 620))
    
    pygame.display.flip()
    return go_button_rect, back_button_rect

def draw_menu(input_text):
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 55)
    text = font.render("Enter Grid Size (1-65):", True, BLACK)
    screen.blit(text, (50, 100))
    
    # Draw the input box
    pygame.draw.rect(screen, BLACK, (50, 200, 600, 50), 2)
    input_surface = font.render(input_text, True, BLACK)
    screen.blit(input_surface, (60, 210))
    
    pygame.display.flip()

def draw_algorithm_menu():
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 55)
    text = font.render("Select Algorithm:", True, BLACK)
    screen.blit(text, (50, 100))
    text = font.render("1. A*", True, BLACK)
    screen.blit(text, (50, 150))
    text = font.render("2. BFS", True, BLACK)
    screen.blit(text, (50, 200))
    text = font.render("3. DFS", True, BLACK)
    screen.blit(text, (50, 250))
    pygame.display.flip()

def draw_start_results_buttons():
    screen.blit(start_screen_image, (0, 0))  # Draw the start screen image
    start_button_rect = pygame.Rect(260, 300, 200, 50)  # Start Game button
    results_button_rect = pygame.Rect(260, 400, 200, 50)  # Results button
    mouse_pos = pygame.mouse.get_pos()
    
    # Draw Start Game button
    if start_button_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, BUTTON_HOVER_COLOR, start_button_rect)
    else:
        pygame.draw.rect(screen, BUTTON_COLOR, start_button_rect)
    font = pygame.font.SysFont(None, 40)
    text = font.render("Start Game", True, WHITE)
    screen.blit(text, (270, 310))
    
    # Draw Results button
    if results_button_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, BUTTON_HOVER_COLOR, results_button_rect)
    else:
        pygame.draw.rect(screen, BUTTON_COLOR, results_button_rect)
    text = font.render("Results", True, WHITE)
    screen.blit(text, (280, 410))
    
    pygame.display.flip()
    return start_button_rect, results_button_rect

def save_results_to_file(algorithm_name, iterations, time_taken, path, start, goal):
    with open("results.txt", "a") as file:  # Use "a" mode to append to the file
        file.write("\n=== New Result ===\n")
        file.write(f"Algorithm: {algorithm_name}\n")
        file.write(f"Iterations: {iterations}\n")
        file.write(f"Time Taken: {time_taken:.4f} seconds\n")
        file.write(f"Start: {start}\n")
        file.write(f"Goal: {goal}\n")
        # file.write("Path Coordinates:\n")
        # for coord in path:
        #     file.write(f"{coord},")

def get_last_result():
    try:
        with open("results.txt", "r") as file:
            lines = file.readlines()
            if len(lines) > 0:
                # Return the last 7 lines (the last result block)
                return "".join(lines[-7:])
    except FileNotFoundError:
        pass
    return "No results found"

def display_results():
    last_result = get_last_result()
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 30)
    
    # Split the result into lines and display each one
    y_pos = 50
    for line in last_result.split('\n'):
        if line.strip():  # Only display non-empty lines
            text = font.render(line, True, BLACK)
            screen.blit(text, (50, y_pos))
            y_pos += 30
    
    # Add a back button
    back_button_rect = pygame.Rect(300, 650, 100, 40)
    pygame.draw.rect(screen, BUTTON_COLOR, back_button_rect)
    text = font.render("Back", True, WHITE)
    screen.blit(text, (330, 660))
    
    pygame.display.flip()
    return back_button_rect

def generate_random_obstacles(grid, obstacle_probability=0.4):
    # Randomly fill the grid with obstacles
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if random.random() < obstacle_probability:  
                grid[row][col] = 1

def main():
    global screen
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Maze Solver Game")
    
    grid_size = 0
    grid = None
    start, goal = None, None
    selected_algorithm = None
    running = True
    editing = True
    menu_state = "start_menu"  # Start with the start menu
    input_text = ""
    path = []
    algorithm_name = ""
    iterations = 0
    time_taken = 0.0
    message = None
    
    while running:
        if menu_state == "start_menu":
            start_button_rect, results_button_rect = draw_start_results_buttons()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if start_button_rect.collidepoint(event.pos):
                        menu_state = "grid_size"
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
            draw_menu(input_text)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if input_text.isdigit():
                            grid_size = int(input_text)
                            if 1 <= grid_size <= 100:
                                grid = np.zeros((grid_size, grid_size))
                                generate_random_obstacles(grid)  # Randomly fill the grid with obstacles
                                menu_state = "algorithm"
                            input_text = ""
                    elif event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]
                    else:
                        if event.unicode.isdigit() and len(input_text) < 3:  # Limit to 3 digits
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
                    elif event.key == pygame.K_2:
                        selected_algorithm = bfs
                        algorithm_name = "BFS"
                        menu_state = "editing"
                    elif event.key == pygame.K_3:
                        selected_algorithm = dfs
                        algorithm_name = "DFS"
                        menu_state = "editing"
        elif menu_state == "editing":
            go_button_rect, back_button_rect = draw_grid(grid, path, start, goal, message)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos[1] // CELL_SIZE, event.pos[0] // CELL_SIZE
                    if x < grid_size and y < grid_size:  # Ensure click is within grid bounds
                        if start is None:
                            start = (x, y)
                            path = []  # Clear previous path when selecting new start
                            message = None
                        elif goal is None:
                            goal = (x, y)
                            path = []  # Clear previous path when selecting new goal
                            message = None
                        else:
                            # If both start and goal are already selected, clicking resets them
                            start = (x, y)
                            goal = None
                            path = []
                            message = None
                    elif go_button_rect.collidepoint(event.pos):  # Check if "Go" button is clicked
                        if selected_algorithm and start and goal:
                            start_time = time.time()
                            path, iterations = selected_algorithm(grid, start, goal)
                            time_taken = time.time() - start_time
                            save_results_to_file(algorithm_name, iterations, time_taken, path, start, goal)
                            if not path:
                                message = "Path not found!!!"
                            else:
                                message = None
                            draw_grid(grid, path, start, goal, message)
                    elif back_button_rect.collidepoint(event.pos):  # Check if "Back to Start" button is clicked
                        menu_state = "start_menu"
                        start = None
                        goal = None
                        path = []
                        message = None
    
    pygame.quit()

if __name__ == "__main__":
    main()