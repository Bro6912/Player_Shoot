import pygame
import random
import math
import time
import os
import json

# Initialize Pygame
pygame.init()

# Get the directory of the current script
script_dir = os.path.dirname(os.path.abspath(__file__))

# ================== CONFIGURATION SECTION ==================
# All adjustable settings in one place for easy future changes

# SCREEN SETTINGS
screen_width = 800
screen_height = 600
FPS = 60
game_title = "Goli Hanni Game"

# PLAYER SETTINGS
player_width = 50
player_height = 50
player_speed = 5
player_health = 100
player_ammo = 50

# ZOMBIE SETTINGS
zombie_speed = 1.5
zombie_size = 50
initial_zombie_count = 5

# BULLET SETTINGS
bullet_speed = 7
bullet_size = 5

# FONT SIZES
font_sizes = {
    "title": 100,
    "menu": 28,
    "small": 12,
    "button": 28,
    "leaderboard_score": 18,
    "leaderboard_button": 24,
}

# UI POSITIONS (buttons and elements)
ui_positions = {
    # Menu buttons
    "menu_start_button": (300, 180, 200, 60),
    "menu_highscores_button": (300, 280, 200, 60),
    "menu_quit_button": (300, 380, 200, 60),
    
    # Name input buttons
    "name_input_start_button": (300, 380, 200, 60),
    "name_input_back_button": (300, 460, 200, 60),
    
    # End screen buttons
    "end_restart_button": (300, 360, 200, 60),
    "end_menu_button": (300, 440, 200, 60),
    
    # Leaderboard buttons
    "leaderboard_reset_button": (150, 520, 150, 60),
    "leaderboard_back_button": (500, 520, 150, 60),
    
    # Menu title position
    "menu_title_y": 80,
    "name_input_title_y": 60,
    "name_input_box": (250, 190, 300, 60),
    "leaderboard_title_y": 50,
    "leaderboard_headers_y": 110,
}

# TEXT AND LABELS
text_labels = {
    "menu_start": "START GAME",
    "menu_highscores": "HIGH SCORES",
    "menu_quit": "QUIT",
    "name_input_title": "ENTER YOUR NAME",
    "name_input_instruction": "Type your name (max 15 characters)",
    "end_title_won": "YOU WON!",
    "end_title_died": "YOU DIED!",
    "leaderboard_title": "HIGH SCORES",
    "leaderboard_reset": "RESET SCORES",
    "leaderboard_back": "BACK TO MENU",
    "leaderboard_rank": "Rank",
    "leaderboard_name": "Name",
    "leaderboard_time": "Time",
    "leaderboard_bullets": "Bullets",
}

# ============================================================

# Colors - RGB format for our game
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GRAY = (64, 64, 64)
LIGHT_GRAY = (96, 96, 96)
GREEN = (0, 200, 0)
YELLOW = (255, 255, 0)

# Set up the game window
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption(game_title)
clock = pygame.time.Clock()

# Create fonts using configuration
font_large = pygame.font.Font(None, font_sizes["title"])
font_medium = pygame.font.Font(None, font_sizes["menu"])
font_small = pygame.font.Font(None, font_sizes["small"])
font_button = pygame.font.Font(None, font_sizes["button"])
font_leaderboard = pygame.font.Font(None, font_sizes["leaderboard_score"])
font_leaderboard_button = pygame.font.Font(None, font_sizes["leaderboard_button"])

# Load background image
try:
    background_path = os.path.join(script_dir, "assets/Backround.png")
    background = pygame.image.load(background_path).convert()
    background = pygame.transform.scale(background, (screen_width, screen_height))
    print("Background loaded successfully!")
except Exception as e:
    background = None
    print(f"Warning: Could not load Backround.png: {e}")

# Load the player sprite
try:
    player_img = pygame.image.load(os.path.join(script_dir, "assets/pixil-frame-0")).convert_alpha()
    player_img = pygame.transform.scale(player_img, (player_width, player_height))
except Exception as e:
    player_img = None
    print(f"Warning: Could not load pixil-frame-0: {e}")

# Load the zombie sprite
try:
    zombie_img = pygame.image.load(os.path.join(script_dir, "assets/zombie.png")).convert_alpha()
except Exception as e:
    zombie_img = None
    print(f"Warning: Could not load zombie.png: {e}")

# Load the gun sprite
try:
    gun_img = pygame.image.load(os.path.join(script_dir, "assets/gun.png")).convert_alpha()
    gun_img = pygame.transform.scale(gun_img, (30, 30))
except Exception as e:
    gun_img = None
    print(f"Warning: Could not load gun.png: {e}")

# High Scores Manager
# Manages saving and loading high scores from a file
class HighScores:
    def __init__(self):
        self.scores_file = os.path.join(script_dir, "highscores.json")
        self.scores = self.load_scores()
    
    def load_scores(self):
        # Load high scores from file, or return empty list if file doesn't exist
        try:
            if os.path.exists(self.scores_file):
                with open(self.scores_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load high scores: {e}")
        return []
    
    def save_scores(self):
        # Save high scores to file
        try:
            with open(self.scores_file, 'w') as f:
                json.dump(self.scores, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save high scores: {e}")
    
    def add_score(self, time_survived, bullets_used, player_name="Anonymous"):
        # Add a new score and keep only top 10
        self.scores.append({
            "name": player_name,
            "time": time_survived,
            "bullets": bullets_used,
            "date": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        # Sort by time (ascending - lower is better) then by bullets used (ascending - fewer is better)
        self.scores.sort(key=lambda x: (x["time"], x["bullets"]))
        # Keep only top 10
        self.scores = self.scores[:10]
        self.save_scores()
    
    def get_top_scores(self):
        return self.scores
    
    def reset_scores(self):
        # Clear all scores and save to file
        self.scores = []
        self.save_scores()

# Player Class
# This is our hero! Handles movement and shooting
class Player:
    def __init__(self):
        self.x = screen_width // 2
        self.y = screen_height - player_height
        self.health = player_health
        self.ammo = player_ammo

    def update(self, keys):
        # Move left and right
        if keys[pygame.K_a]:
            self.x = max(0, self.x - player_speed)
        if keys[pygame.K_d]:
            self.x = min(screen_width - player_width, self.x + player_speed)
        # Move up and down
        if keys[pygame.K_w]:
            self.y = max(0, self.y - player_speed)
        if keys[pygame.K_s]:
            self.y = min(screen_height - player_height, self.y + player_speed)

    def draw(self, surface):
        if player_img:
            surface.blit(player_img, (self.x, self.y))
        else:
            pygame.draw.rect(surface, WHITE, (self.x, self.y, player_width, player_height))

    def get_center(self):
        return (self.x + player_width // 2, self.y + player_height // 2)

    def shoot(self, target_x, target_y):
        # Only shoot if we have ammo
        if self.ammo > 0:
            center_x, center_y = self.get_center()
            angle = math.atan2(target_y - center_y, target_x - center_x)
            bullet = Bullet(center_x, center_y, angle)
            bullets.append(bullet)
            self.ammo -= 1
            return True
        return False

# Bullet Class
# These are the projectiles fired by the player
class Bullet:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = bullet_speed
        self.size = bullet_size

    def update(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def draw(self, surface):
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.size)

    def is_off_screen(self):
        return (self.x < 0 or self.x > screen_width or 
                self.y < 0 or self.y > screen_height)

    def collides_with(self, zombie):
        zombie_center_x = zombie.x + zombie.size // 2
        zombie_center_y = zombie.y + zombie.size // 2
        distance = math.sqrt((self.x - zombie_center_x)**2 + (self.y - zombie_center_y)**2)
        return distance < (self.size + zombie.size // 2)

# Zombie Class
# These are the bad guys - they chase and attack the player!
class Zombie:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = zombie_speed
        self.size = zombie_size

    def update(self, player_pos):
        direction = math.atan2(player_pos[1] - (self.y + self.size // 2), 
                              player_pos[0] - (self.x + self.size // 2))
        self.x += math.cos(direction) * self.speed
        self.y += math.sin(direction) * self.speed

    def draw(self, surface):
        if zombie_img:
            # Scale the zombie image to match the size
            scaled_zombie = pygame.transform.scale(zombie_img, (self.size, self.size))
            surface.blit(scaled_zombie, (self.x, self.y))
        else:
            pygame.draw.rect(surface, RED, (self.x, self.y, self.size, self.size))

    def collides_with_player(self, player):
        zombie_center_x = self.x + self.size // 2
        zombie_center_y = self.y + self.size // 2
        player_center_x = player.x + player_width // 2
        player_center_y = player.y + player_height // 2
        distance = math.sqrt((zombie_center_x - player_center_x)**2 + (zombie_center_y - player_center_y)**2)
        return distance < (self.size // 2 + player_width // 2)

# Button Class
# For our menu - clickable buttons that do stuff
class Button:
    def __init__(self, x, y, width, height, text, callback, font=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.callback = callback
        self.hovered = False
        self.font = font if font else font_button

    def draw(self, surface):
        color = LIGHT_GRAY if self.hovered else GRAY
        pygame.draw.rect(surface, color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, WHITE, (self.x, self.y, self.width, self.height), 2)
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        surface.blit(text_surf, text_rect)

    def is_hovered(self, mouse_x, mouse_y):
        return (self.x <= mouse_x <= self.x + self.width and
                self.y <= mouse_y <= self.y + self.height)

    def click(self, mouse_x, mouse_y):
        if self.is_hovered(mouse_x, mouse_y):
            self.callback()

# Name Input Class
# Let the player enter their name before the game starts
class NameInput:
    def __init__(self):
        self.player_name = ""
        self.max_name_length = 15
        self.start_button = Button(*ui_positions["name_input_start_button"], text_labels["menu_start"], self.start_game)
        self.back_button = Button(*ui_positions["name_input_back_button"], "BACK", self.back_to_menu)
    
    def draw(self, surface):
        surface.fill(BLACK)
        # Draw title
        title = font_large.render(text_labels["name_input_title"], True, RED)
        title_rect = title.get_rect(center=(screen_width // 2, ui_positions["name_input_title_y"]))
        surface.blit(title, title_rect)
        
        # Draw input box
        box_x, box_y, box_w, box_h = ui_positions["name_input_box"]
        pygame.draw.rect(surface, WHITE, (box_x, box_y, box_w, box_h), 2)
        pygame.draw.rect(surface, GRAY, (box_x, box_y, box_w, box_h))
        
        # Draw the name text
        name_text = font_medium.render(self.player_name, True, WHITE)
        name_rect = name_text.get_rect(center=(box_x + box_w // 2, box_y + box_h // 2))
        surface.blit(name_text, name_rect)
        
        # Draw cursor
        if int(time.time() * 2) % 2 == 0:  # Blinking cursor
            cursor_x = name_rect.right + 5
            pygame.draw.line(surface, WHITE, (cursor_x, box_y + 10), (cursor_x, box_y + box_h - 10), 2)
        
        # Draw instructions
        instruction = font_leaderboard.render(text_labels["name_input_instruction"], True, YELLOW)
        instruction_rect = instruction.get_rect(center=(screen_width // 2, 310))
        surface.blit(instruction, instruction_rect)
        
        # Draw buttons
        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.start_button.hovered = self.start_button.is_hovered(mouse_x, mouse_y)
        self.back_button.hovered = self.back_button.is_hovered(mouse_x, mouse_y)
        self.start_button.draw(surface)
        self.back_button.draw(surface)
    
    def handle_key(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif event.key == pygame.K_RETURN:
                if self.player_name.strip():
                    self.start_game()
            elif len(self.player_name) < self.max_name_length:
                if event.unicode.isprintable():
                    self.player_name += event.unicode
    
    def handle_click(self, mouse_x, mouse_y):
        self.start_button.click(mouse_x, mouse_y)
        self.back_button.click(mouse_x, mouse_y)
    
    def start_game(self):
        global game_state, game_start_time, current_player_name, player, zombies, bullets
        current_player_name = self.player_name if self.player_name.strip() else "Anonymous"
        game_state = "game"
        player = Player()
        zombies = [Zombie(random.randint(100, screen_width-100), random.randint(100, screen_height-100)) for _ in range(initial_zombie_count)]
        bullets = []
        game_start_time = time.time()
        print(f"Game started with {len(zombies)} zombies for player: {current_player_name}")
    
    def back_to_menu(self):
        global game_state
        self.player_name = ""
        game_state = "menu"

# Menu Class
# The main screen where you start the game
class Menu:
    def __init__(self):
        self.start_button = Button(*ui_positions["menu_start_button"], text_labels["menu_start"], self.start_game)
        self.highscores_button = Button(*ui_positions["menu_highscores_button"], text_labels["menu_highscores"], self.show_highscores)
        self.quit_button = Button(*ui_positions["menu_quit_button"], text_labels["menu_quit"], self.quit_game, font_button)

    def draw(self, surface):
        surface.fill(BLACK)
        # Draw the title
        title = font_large.render(game_title.upper(), True, RED)
        title_rect = title.get_rect(center=(screen_width // 2, ui_positions["menu_title_y"]))
        surface.blit(title, title_rect)
        # Draw the buttons and check if they're hovered
        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.start_button.hovered = self.start_button.is_hovered(mouse_x, mouse_y)
        self.highscores_button.hovered = self.highscores_button.is_hovered(mouse_x, mouse_y)
        self.quit_button.hovered = self.quit_button.is_hovered(mouse_x, mouse_y)
        self.start_button.draw(surface)
        self.highscores_button.draw(surface)
        self.quit_button.draw(surface)

    def handle_click(self, mouse_x, mouse_y):
        self.start_button.click(mouse_x, mouse_y)
        self.highscores_button.click(mouse_x, mouse_y)
        self.quit_button.click(mouse_x, mouse_y)

    def start_game(self):
        global game_state
        game_state = "name_input"

    def show_highscores(self):
        global game_state
        game_state = "leaderboard"

    def quit_game(self):
        pygame.quit()
        exit()

# End Screen Class
# Shows when you win or lose - displays your score and buttons to play again
class EndScreen:
    def __init__(self):
        self.elapsed_time = 0
        self.player_died = False
        self.bullets_used = 0
        self.restart_button = Button(*ui_positions["end_restart_button"], "RESTART", self.restart_game)
        self.menu_button = Button(*ui_positions["end_menu_button"], "MAIN MENU", self.back_to_menu)

    def set_time(self, elapsed_time, died=False, bullets_remaining=0, player_name="Anonymous"):
        self.elapsed_time = elapsed_time
        self.player_died = died
        # Calculate bullets used (started with 50)
        self.bullets_used = player_ammo - bullets_remaining
        # Save to high scores only if player won
        if not died:
            high_scores.add_score(elapsed_time, self.bullets_used, player_name)

    def draw(self, surface):
        surface.fill(BLACK)
        # Show if you won or lost
        if self.player_died:
            title = font_large.render(text_labels["end_title_died"], True, RED)
        else:
            title = font_large.render(text_labels["end_title_won"], True, GREEN)
        title_rect = title.get_rect(center=(screen_width // 2, 60))
        surface.blit(title, title_rect)
        
        # Show how long you survived
        minutes = int(self.elapsed_time) // 60
        seconds = int(self.elapsed_time) % 60
        time_text = font_medium.render(f"Time Survived: {minutes:02d}:{seconds:02d}", True, WHITE)
        time_rect = time_text.get_rect(center=(screen_width // 2, 170))
        surface.blit(time_text, time_rect)
        
        # Show bullets used
        bullets_text = font_medium.render(f"Bullets Used: {self.bullets_used}", True, YELLOW)
        bullets_rect = bullets_text.get_rect(center=(screen_width // 2, 230))
        surface.blit(bullets_text, bullets_rect)
        
        # Draw the restart and menu buttons
        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.restart_button.hovered = self.restart_button.is_hovered(mouse_x, mouse_y)
        self.menu_button.hovered = self.menu_button.is_hovered(mouse_x, mouse_y)
        self.restart_button.draw(surface)
        self.menu_button.draw(surface)

    def handle_click(self, mouse_x, mouse_y):
        self.restart_button.click(mouse_x, mouse_y)
        self.menu_button.click(mouse_x, mouse_y)

    def restart_game(self):
        global game_state, player, zombies, bullets, game_start_time
        game_state = "game"
        player = Player()
        zombies = [Zombie(random.randint(100, screen_width-100), random.randint(100, screen_height-100)) for _ in range(initial_zombie_count)]
        bullets = []
        game_start_time = time.time()

    def back_to_menu(self):
        global game_state
        game_state = "menu"

# Leaderboard Class
# Shows the high scores menu
class Leaderboard:
    def __init__(self, high_scores):
        self.high_scores = high_scores
        self.reset_button = Button(*ui_positions["leaderboard_reset_button"], text_labels["leaderboard_reset"], self.reset_scores, font=font_leaderboard_button)
        self.back_button = Button(*ui_positions["leaderboard_back_button"], text_labels["leaderboard_back"], self.back_to_menu, font=font_leaderboard_button)
    
    def get_unique_scores(self):
        # Get scores but only show the best score for each player name
        scores = self.high_scores.get_top_scores()
        seen_names = set()
        unique_scores = []
        
        for score in scores:
            player_name = score.get("name", "Anonymous")
            if player_name not in seen_names:
                seen_names.add(player_name)
                unique_scores.append(score)
        
        return unique_scores
    
    def draw(self, surface):
        surface.fill(BLACK)
        # Draw title
        title = font_large.render(text_labels["leaderboard_title"], True, GREEN)
        title_rect = title.get_rect(center=(screen_width // 2, ui_positions["leaderboard_title_y"]))
        surface.blit(title, title_rect)
        
        # Draw column headers
        rank_text = font_medium.render(text_labels["leaderboard_rank"], True, YELLOW)
        name_text = font_medium.render(text_labels["leaderboard_name"], True, YELLOW)
        time_text = font_medium.render(text_labels["leaderboard_time"], True, YELLOW)
        bullets_text = font_medium.render(text_labels["leaderboard_bullets"], True, YELLOW)
        surface.blit(rank_text, (175, ui_positions["leaderboard_headers_y"]))
        surface.blit(name_text, (265, ui_positions["leaderboard_headers_y"]))
        surface.blit(time_text, (445, ui_positions["leaderboard_headers_y"]))
        surface.blit(bullets_text, (615, ui_positions["leaderboard_headers_y"]))
        
        # Draw scores - using unique scores (one per player)
        scores = self.get_unique_scores()
        for idx, score in enumerate(scores[:8]):  # Show top 8 unique scores
            y_pos = 160 + (idx * 40)
            rank = str(idx + 1)
            player_name = score.get("name", "Anonymous")
            minutes = int(score["time"]) // 60
            seconds = int(score["time"]) % 60
            time_str = f"{minutes:02d}:{seconds:02d}"
            bullets_str = str(score["bullets"])
            
            rank_surf = font_leaderboard.render(rank, True, WHITE)
            name_surf = font_leaderboard.render(player_name, True, WHITE)
            time_surf = font_leaderboard.render(time_str, True, WHITE)
            bullets_surf = font_leaderboard.render(bullets_str, True, WHITE)
            
            surface.blit(rank_surf, (195, y_pos))
            surface.blit(name_surf, (265, y_pos))
            surface.blit(time_surf, (455, y_pos))
            surface.blit(bullets_surf, (625, y_pos))
        
        # Draw back button
        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.back_button.hovered = self.back_button.is_hovered(mouse_x, mouse_y)
        self.reset_button.hovered = self.reset_button.is_hovered(mouse_x, mouse_y)
        self.reset_button.draw(surface)
        self.back_button.draw(surface)
    
    def handle_click(self, mouse_x, mouse_y):
        self.reset_button.click(mouse_x, mouse_y)
        self.back_button.click(mouse_x, mouse_y)
    
    def reset_scores(self):
        # Clear all high scores
        self.high_scores.reset_scores()
    
    def back_to_menu(self):
        global game_state
        game_state = "menu"

# Game state
# These variables keep track of what's happening in the game
high_scores = HighScores()
game_state = "menu"
current_player_name = "Anonymous"
menu = Menu()
name_input = NameInput()
leaderboard = Leaderboard(high_scores)
end_screen = EndScreen()
player = Player()
zombies = [Zombie(random.randint(100, screen_width-100), random.randint(100, screen_height-100)) for _ in range(initial_zombie_count)]
bullets = []
game_start_time = None

def game_loop():
    global game_state, player, zombies, bullets, game_start_time, current_player_name
    
    running = True
    while running:
        clock.tick(FPS)
        
        # Handle all the events (mouse clicks, key presses, etc)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_state == "menu":
                    menu.handle_click(event.pos[0], event.pos[1])
                elif game_state == "name_input":
                    name_input.handle_click(event.pos[0], event.pos[1])
                elif game_state == "end":
                    end_screen.handle_click(event.pos[0], event.pos[1])
                elif game_state == "leaderboard":
                    leaderboard.handle_click(event.pos[0], event.pos[1])
            elif event.type == pygame.KEYDOWN:
                # Handle name input
                if game_state == "name_input":
                    name_input.handle_key(event)
                # Press space to shoot
                elif game_state == "game" and event.key == pygame.K_SPACE:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    player.shoot(mouse_x, mouse_y)
        
        # Update what's showing based on game state
        if game_state == "menu":
            menu.draw(screen)
        elif game_state == "name_input":
            name_input.draw(screen)
        elif game_state == "leaderboard":
            leaderboard.draw(screen)
        elif game_state == "end":
            end_screen.draw(screen)
        else:
            # Check if the game is over (player died or all zombies killed)
            if player.health <= 0 or len(zombies) == 0:
                elapsed_time = time.time() - game_start_time
                player_died = player.health <= 0
                print(f"Game Over - Elapsed time: {elapsed_time:.2f}s, Zombies left: {len(zombies)}, Player died: {player_died}")
                end_screen.set_time(elapsed_time, died=player_died, bullets_remaining=player.ammo, player_name=current_player_name)
                game_state = "end"
            else:
                # Update the game - move player, zombies, bullets
                keys = pygame.key.get_pressed()
                player.update(keys)
                
                # Update zombies and check if they hit the player
                for zombie in zombies:
                    zombie.update(player.get_center())
                    if zombie.collides_with_player(player):
                        player.health = 0
                        break
                
                # Update bullets and remove ones that are off screen
                for bullet in bullets[:]:
                    bullet.update()
                    if bullet.is_off_screen():
                        bullets.remove(bullet)
                
                # Check if bullets hit zombies
                for bullet in bullets[:]:
                    for zombie in zombies[:]:
                        if bullet.collides_with(zombie):
                            if bullet in bullets:
                                bullets.remove(bullet)
                            if zombie in zombies:
                                zombies.remove(zombie)
                            break
                
                # Draw everything on screen
                if background:
                    screen.blit(background, (0, 0))
                else:
                    screen.fill(BLACK)
                
                # Draw game objects
                player.draw(screen)
                for zombie in zombies:
                    zombie.draw(screen)
                for bullet in bullets:
                    bullet.draw(screen)
                
                # Draw gun near player
                if gun_img:
                    gun_rect = gun_img.get_rect(center=player.get_center())
                    screen.blit(gun_img, gun_rect)
                
                # Draw the HUD (health and ammo display)
                health_text = font_small.render(f"Health: {player.health}", True, WHITE)
                ammo_text = font_small.render(f"Ammo: {player.ammo}", True, WHITE)
                screen.blit(health_text, (10, 10))
                screen.blit(ammo_text, (10, 40))
                
                # Draw how long you've been alive
                elapsed_time = time.time() - game_start_time
                minutes = int(elapsed_time) // 60
                seconds = int(elapsed_time) % 60
                time_text = font_small.render(f"Time: {minutes:02d}:{seconds:02d}", True, WHITE)
                time_rect = time_text.get_rect(topright=(screen_width - 10, 10))
                screen.blit(time_text, time_rect)
        
        # Update the display
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    game_loop()
