import pygame
import random
import time
from pygame import mixer

# Initialize Pygame
pygame.init()
mixer.init()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# Tetromino colors
COLORS = [
    (0, 0, 0),
    CYAN,      # I
    BLUE,      # J
    ORANGE,    # L
    YELLOW,    # O
    GREEN,     # S
    MAGENTA,   # T
    RED        # Z
]

# Tetromino shapes
SHAPES = [
    [],
    [[1, 1, 1, 1]],                         # I
    [[2, 0, 0], [2, 2, 2]],                 # J
    [[0, 0, 3], [3, 3, 3]],                 # L
    [[4, 4], [4, 4]],                       # O
    [[0, 5, 5], [5, 5, 0]],                 # S
    [[0, 6, 0], [6, 6, 6]],                 # T
    [[7, 7, 0], [0, 7, 7]]                  # Z
]

# Pre-calculate all rotations for each shape to improve performance
ROTATED_SHAPES = []
for shape in SHAPES:
    rotations = []
    if shape:  # Skip the empty shape at index 0
        # Rotation 0 (original)
        rotations.append(shape)
        
        # Rotation 1 (90 degrees)
        rot1 = [[shape[y][x] for y in range(len(shape)-1, -1, -1)] for x in range(len(shape[0]))]
        rotations.append(rot1)
        
        # Rotation 2 (180 degrees)
        rot2 = [[shape[y][x] for x in range(len(shape[0])-1, -1, -1)] for y in range(len(shape)-1, -1, -1)]
        rotations.append(rot2)
        
        # Rotation 3 (270 degrees)
        rot3 = [[shape[y][x] for y in range(len(shape))] for x in range(len(shape[0])-1, -1, -1)]
        rotations.append(rot3)
    else:
        rotations = [[], [], [], []]
    ROTATED_SHAPES.append(rotations)

# Game dimensions
CELL_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
PREVIEW_SIZE = 4

# Screen dimensions
SCREEN_WIDTH = CELL_SIZE * (GRID_WIDTH + 8)
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT
GRID_OFFSET_X = CELL_SIZE * 2
GRID_OFFSET_Y = 0
PREVIEW_OFFSET_X = CELL_SIZE * (GRID_WIDTH + 3)
PREVIEW_OFFSET_Y = CELL_SIZE * 2

# Game parameters
INITIAL_FALL_FREQUENCY = 0.8  # seconds
LEVEL_SPEEDUP = 0.1
LINES_PER_LEVEL = 10

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Advanced Tetris')

# Font
font = pygame.font.SysFont('Arial', 24)
large_font = pygame.font.SysFont('Arial', 36)
small_font = pygame.font.SysFont('Arial', 18)

class Tetris:
    def __init__(self):
        self.reset()
        # Pre-render grid lines for better performance
        self.grid_surface = pygame.Surface((CELL_SIZE * GRID_WIDTH, CELL_SIZE * GRID_HEIGHT))
        self.grid_surface.set_colorkey(BLACK)  # Make black transparent
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                pygame.draw.rect(
                    self.grid_surface, 
                    GRAY, 
                    (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 
                    1
                )
        
    def reset(self):
        self.field = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.state = "start"
        self.current_piece = None
        self.next_piece = self.new_piece()
        self.game_over = False
        self.fall_frequency = INITIAL_FALL_FREQUENCY
        self.last_fall_time = time.time()
        self.fps = 0
        self.frame_count = 0
        self.fps_time = time.time()
        
    def new_piece(self):
        # Choose a random shape
        shape_idx = random.randint(1, len(SHAPES) - 1)
        # Create a new piece with the chosen shape
        new_piece = {
            'shape_idx': shape_idx,
            'color': COLORS[shape_idx],
            'x': GRID_WIDTH // 2 - len(SHAPES[shape_idx][0]) // 2,
            'y': 0,
            'rotation': 0
        }
        return new_piece
    
    def valid_position(self, shape_idx, x, y, rotation):
        # Get the rotated shape
        rotated_shape = ROTATED_SHAPES[shape_idx][rotation]
        
        # Check if the position is valid
        for row_idx, row in enumerate(rotated_shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    # Check if the cell is within the grid boundaries
                    if (y + row_idx < 0 or y + row_idx >= GRID_HEIGHT or 
                        x + col_idx < 0 or x + col_idx >= GRID_WIDTH or 
                        self.field[y + row_idx][x + col_idx]):
                        return False
        return True
    
    def merge_piece(self):
        # Merge the current piece into the field
        rotated_shape = ROTATED_SHAPES[self.current_piece['shape_idx']][self.current_piece['rotation']]
        
        for row_idx, row in enumerate(rotated_shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    self.field[self.current_piece['y'] + row_idx][self.current_piece['x'] + col_idx] = cell
    
    def clear_lines(self):
        lines_to_clear = []
        
        # Find complete lines
        for row_idx in range(GRID_HEIGHT):
            if all(self.field[row_idx]):
                lines_to_clear.append(row_idx)
        
        # Clear the lines and update score
        if lines_to_clear:
            # Create a new field with empty rows at the top
            new_field = [[0 for _ in range(GRID_WIDTH)] for _ in range(len(lines_to_clear))]
            
            # Copy rows that weren't cleared to the new field
            new_row = len(lines_to_clear)
            for row_idx in range(GRID_HEIGHT):
                if row_idx not in lines_to_clear:
                    new_field.append(self.field[row_idx])
                    new_row += 1
                    if new_row >= GRID_HEIGHT:
                        break
            
            # Update the field with the new one
            self.field = new_field[:GRID_HEIGHT]
            
            # Update score and level
            lines_count = len(lines_to_clear)
            self.lines_cleared += lines_count
            
            # Scoring system: more points for clearing multiple lines at once
            if lines_count == 1:
                self.score += 100 * self.level
            elif lines_count == 2:
                self.score += 300 * self.level
            elif lines_count == 3:
                self.score += 500 * self.level
            elif lines_count == 4:  # Tetris!
                self.score += 800 * self.level
            
            # Level up every LINES_PER_LEVEL lines
            if self.lines_cleared >= self.level * LINES_PER_LEVEL:
                self.level += 1
                self.fall_frequency = max(0.1, INITIAL_FALL_FREQUENCY - (self.level - 1) * LEVEL_SPEEDUP)
            
            return True
        return False
    
    def move(self, dx, dy):
        if not self.current_piece:
            return False
        
        new_x = self.current_piece['x'] + dx
        new_y = self.current_piece['y'] + dy
        
        if self.valid_position(
            self.current_piece['shape_idx'], 
            new_x, 
            new_y, 
            self.current_piece['rotation']
        ):
            self.current_piece['x'] = new_x
            self.current_piece['y'] = new_y
            return True
        
        # If we're trying to move down and can't, place the piece immediately
        if dy > 0:
            self.place_piece()
        
        return False
    
    def place_piece(self):
        """Place the current piece and generate the next one immediately"""
        if not self.current_piece:
            return
            
        # Merge the current piece into the field
        self.merge_piece()
        
        # Clear any completed lines
        self.clear_lines()
        
        # Get the next piece immediately
        self.current_piece = self.next_piece
        self.next_piece = self.new_piece()
        
        # Reset the fall timer to prevent immediate falling of the new piece
        self.last_fall_time = time.time()
        
        # Check if game over
        if not self.valid_position(
            self.current_piece['shape_idx'], 
            self.current_piece['x'], 
            self.current_piece['y'], 
            self.current_piece['rotation']
        ):
            self.game_over = True
    
    def rotate(self):
        if not self.current_piece or self.current_piece['shape_idx'] == 4:  # O piece doesn't rotate
            return False
        
        new_rotation = (self.current_piece['rotation'] + 1) % 4
        
        if self.valid_position(
            self.current_piece['shape_idx'], 
            self.current_piece['x'], 
            self.current_piece['y'], 
            new_rotation
        ):
            self.current_piece['rotation'] = new_rotation
            return True
        
        # Wall kick - try to adjust position if rotation fails
        for kick_x in [-1, 1, -2, 2]:
            if self.valid_position(
                self.current_piece['shape_idx'], 
                self.current_piece['x'] + kick_x, 
                self.current_piece['y'], 
                new_rotation
            ):
                self.current_piece['x'] += kick_x
                self.current_piece['rotation'] = new_rotation
                return True
        
        return False
    
    def drop(self):
        if not self.current_piece:
            return
        
        # Drop the piece as far as it can go
        while self.move(0, 1):
            pass
        
        # The piece is now placed by the move function when it can't move down
    
    def update(self):
        # Calculate FPS
        self.frame_count += 1
        if time.time() - self.fps_time > 1:
            self.fps = self.frame_count
            self.frame_count = 0
            self.fps_time = time.time()
            
        if self.state == "start":
            self.current_piece = self.next_piece
            self.next_piece = self.new_piece()
            self.state = "playing"
            
            # Check if game over immediately
            if not self.valid_position(
                self.current_piece['shape_idx'], 
                self.current_piece['x'], 
                self.current_piece['y'], 
                self.current_piece['rotation']
            ):
                self.game_over = True
        
        if self.state == "playing" and not self.game_over:
            # Auto-fall based on level
            current_time = time.time()
            if current_time - self.last_fall_time > self.fall_frequency:
                # Try to move down, if can't, place the piece
                if not self.move(0, 1):
                    # The piece is now placed by the move function
                    pass
                
                self.last_fall_time = current_time
    
    def draw(self):
        # Clear the screen
        screen.fill(BLACK)
        
        # Draw the grid (using pre-rendered grid)
        screen.blit(self.grid_surface, (GRID_OFFSET_X, GRID_OFFSET_Y))
        
        # Draw the field (filled cells)
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.field[y][x]:
                    pygame.draw.rect(
                        screen, 
                        COLORS[self.field[y][x]], 
                        (GRID_OFFSET_X + x * CELL_SIZE + 1, 
                         GRID_OFFSET_Y + y * CELL_SIZE + 1, 
                         CELL_SIZE - 2, 
                         CELL_SIZE - 2)
                    )
        
        # Draw the current piece
        if self.current_piece:
            rotated_shape = ROTATED_SHAPES[self.current_piece['shape_idx']][self.current_piece['rotation']]
            
            for row_idx, row in enumerate(rotated_shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(
                            screen, 
                            self.current_piece['color'], 
                            (GRID_OFFSET_X + (self.current_piece['x'] + col_idx) * CELL_SIZE + 1, 
                             GRID_OFFSET_Y + (self.current_piece['y'] + row_idx) * CELL_SIZE + 1, 
                             CELL_SIZE - 2, 
                             CELL_SIZE - 2)
                        )
        
        # Draw the next piece preview
        if self.next_piece:
            # Draw preview box
            pygame.draw.rect(
                screen, 
                WHITE, 
                (PREVIEW_OFFSET_X - CELL_SIZE, 
                 PREVIEW_OFFSET_Y - CELL_SIZE, 
                 PREVIEW_SIZE * CELL_SIZE + CELL_SIZE * 2, 
                 PREVIEW_SIZE * CELL_SIZE + CELL_SIZE * 2), 
                1
            )
            
            # Draw "Next" text
            next_text = font.render("NEXT", True, WHITE)
            screen.blit(next_text, (PREVIEW_OFFSET_X, PREVIEW_OFFSET_Y - CELL_SIZE * 2))
            
            # Get the shape
            shape = ROTATED_SHAPES[self.next_piece['shape_idx']][0]  # Use rotation 0 for preview
            
            # Calculate centering offsets for the preview piece
            shape_width = len(shape[0])
            shape_height = len(shape)
            offset_x = (PREVIEW_SIZE - shape_width) // 2
            offset_y = (PREVIEW_SIZE - shape_height) // 2
            
            # Draw the next piece
            for row_idx, row in enumerate(shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(
                            screen, 
                            self.next_piece['color'], 
                            (PREVIEW_OFFSET_X + (offset_x + col_idx) * CELL_SIZE + 1, 
                             PREVIEW_OFFSET_Y + (offset_y + row_idx) * CELL_SIZE + 1, 
                             CELL_SIZE - 2, 
                             CELL_SIZE - 2)
                        )
        
        # Draw score and level
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        level_text = font.render(f"Level: {self.level}", True, WHITE)
        lines_text = font.render(f"Lines: {self.lines_cleared}", True, WHITE)
        
        screen.blit(score_text, (PREVIEW_OFFSET_X, PREVIEW_OFFSET_Y + CELL_SIZE * 6))
        screen.blit(level_text, (PREVIEW_OFFSET_X, PREVIEW_OFFSET_Y + CELL_SIZE * 7))
        screen.blit(lines_text, (PREVIEW_OFFSET_X, PREVIEW_OFFSET_Y + CELL_SIZE * 8))
        
        # FPS counter
        fps_text = small_font.render(f"FPS: {self.fps}", True, WHITE)
        screen.blit(fps_text, (10, 10))
        
        # Controls
        controls_y = PREVIEW_OFFSET_Y + CELL_SIZE * 10
        controls = [
            "Controls:",
            "← → : Move",
            "↑ : Rotate",
            "↓ : Soft Drop",
            "Space : Drop",
            "P : Pause",
            "R : Restart"
        ]
        
        for i, text in enumerate(controls):
            control_text = font.render(text, True, WHITE)
            screen.blit(control_text, (PREVIEW_OFFSET_X, controls_y + i * 25))
        
        # Game over message
        if self.game_over:
            # Transparent overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = large_font.render("GAME OVER", True, RED)
            restart_text = font.render("Press R to restart", True, WHITE)
            
            screen.blit(
                game_over_text, 
                (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                 SCREEN_HEIGHT // 2 - game_over_text.get_height() // 2)
            )
            screen.blit(
                restart_text, 
                (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                 SCREEN_HEIGHT // 2 + game_over_text.get_height())
            )

def main():
    # Create the game
    game = Tetris()
    
    # Game loop
    running = True
    paused = False
    clock = pygame.time.Clock()
    
    # Key repeat variables
    key_delay = 150  # milliseconds before key starts repeating
    key_interval = 30  # milliseconds between repeats once started
    left_pressed_time = 0
    right_pressed_time = 0
    down_pressed_time = 0
    
    while running:
        current_time = pygame.time.get_ticks()
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused
                
                if event.key == pygame.K_r:
                    game.reset()
                    paused = False
                
                if not paused and not game.game_over:
                    if event.key == pygame.K_LEFT:
                        game.move(-1, 0)
                        left_pressed_time = current_time
                    elif event.key == pygame.K_RIGHT:
                        game.move(1, 0)
                        right_pressed_time = current_time
                    elif event.key == pygame.K_DOWN:
                        game.move(0, 1)
                        down_pressed_time = current_time
                    elif event.key == pygame.K_UP:
                        game.rotate()
                    elif event.key == pygame.K_SPACE:
                        game.drop()
            
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT:
                    left_pressed_time = 0
                elif event.key == pygame.K_RIGHT:
                    right_pressed_time = 0
                elif event.key == pygame.K_DOWN:
                    down_pressed_time = 0
        
        # Handle held keys for continuous movement
        if not paused and not game.game_over:
            keys = pygame.key.get_pressed()
            
            # Left key held down
            if keys[pygame.K_LEFT] and left_pressed_time > 0:
                if current_time - left_pressed_time > key_delay:
                    if (current_time - left_pressed_time - key_delay) % key_interval < 20:
                        game.move(-1, 0)
            
            # Right key held down
            if keys[pygame.K_RIGHT] and right_pressed_time > 0:
                if current_time - right_pressed_time > key_delay:
                    if (current_time - right_pressed_time - key_delay) % key_interval < 20:
                        game.move(1, 0)
            
            # Down key held down
            if keys[pygame.K_DOWN] and down_pressed_time > 0:
                if current_time - down_pressed_time > key_delay:
                    if (current_time - down_pressed_time - key_delay) % key_interval < 20:
                        game.move(0, 1)
        
        # Update game state
        if not paused and not game.game_over:
            game.update()
        
        # Draw everything
        game.draw()
        
        # Draw pause message
        if paused:
            # Semi-transparent overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            pause_text = large_font.render("PAUSED", True, WHITE)
            resume_text = font.render("Press P to resume", True, WHITE)
            
            screen.blit(
                pause_text, 
                (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 
                 SCREEN_HEIGHT // 2 - pause_text.get_height() // 2)
            )
            screen.blit(
                resume_text, 
                (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, 
                 SCREEN_HEIGHT // 2 + pause_text.get_height())
            )
        
        # Update the display
        pygame.display.flip()
        
        # Cap the frame rate
        clock.tick(60)
    
    # Quit Pygame
    pygame.quit()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"An error occurred: {e}")
        pygame.quit()