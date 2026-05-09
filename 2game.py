import pygame
import sys
import math
import random

pygame.init()

# ================= SCREEN =================
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RPG with Classes")
#===========ANIMATION STATES==========
def load_frames(sheet, frame_width, frame_height):
    frames = []
    sheet_width = sheet.get_width()

    for x in range(0, sheet_width, frame_width):
        frame = sheet.subsurface(pygame.Rect(x, 0, frame_width, frame_height))
        frames.append(frame)

    return frames

# ================= IMAGE =================
player_img = pygame.image.load("haha.jpeg").convert_alpha()
player_img = pygame.transform.scale(player_img, (40, 40))

enemy_sheet = pygame.image.load("enemywalk.png").convert_alpha()
enemy_frames = load_frames(enemy_sheet, 36, 33)  # adjust if needed

# ================= COLORS =================
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
DARK_RED = (150, 0, 0)
YELLOW = (255, 220, 0)
BLACK = (0, 0, 0)

# ================= FONTS =================
font = pygame.font.SysFont("Arial", 35)
big_font = pygame.font.SysFont("Arial", 70)

# ================= GAME STATES =================
START = 0
PLAYING = 1
GAME_OVER = 2

game_state = START
selected_class = None

# ================= CLASS DATA =================
CLASS_STATS = {
    "warrior": {"hp": 15, "speed": 4, "attack_type": "melee"},
    "mage": {"hp": 10, "speed": 5, "attack_type": "ranged", "proj_damage": 3},
    "rogue": {"hp": 8, "speed": 7, "attack_type": "melee"}
}

# ================= PROJECTILE =================
class Projectile:
    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.size = 8
        self.speed = 8
        self.direction = direction
        self.alive = True

    def move(self):
        if self.direction == "right":
            self.x += self.speed
        elif self.direction == "left":
            self.x -= self.speed
        elif self.direction == "up":
            self.y -= self.speed
        elif self.direction == "down":
            self.y += self.speed

        if self.x < 0 or self.x > WIDTH or self.y < 0 or self.y > HEIGHT:
            self.alive = False

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def draw(self):
        pygame.draw.circle(screen, (160, 80, 255), (int(self.x), int(self.y)), self.size)


# ================= PLAYER =================
class Fighter:
    def __init__(self, class_type):
        self.class_type = class_type
        self.reset()

    def reset(self):
        stats = CLASS_STATS[self.class_type]
        self.x = 400
        self.y = 300
        self.speed = stats["speed"]
        self.size = 40
        self.max_health = stats["hp"]
        self.health = stats["hp"]
        self.aim_direction = "right"
        self.attacking = False
        self.attack_timer = 0
        self.regen_timer = 0
        self.regen_delay = 120

    def move(self, keys):
        if keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_s]:
            self.y += self.speed
        if keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_d]:
            self.x += self.speed

    def handle_aim(self, keys):
        if keys[pygame.K_LEFT]:
            self.aim_direction = "left"
        elif keys[pygame.K_RIGHT]:
            self.aim_direction = "right"
        elif keys[pygame.K_UP]:
            self.aim_direction = "up"
        elif keys[pygame.K_DOWN]:
            self.aim_direction = "down"

    def attack(self):
        global projectiles

        stats = CLASS_STATS[self.class_type]

        if not self.attacking:
            self.attacking = True
            self.attack_timer = 10

            if stats["attack_type"] == "ranged":
                px = self.x + self.size // 2
                py = self.y + self.size // 2
                projectiles.append(Projectile(px, py, self.aim_direction))

    def update(self):
        if self.attacking:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.attacking = False

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def get_sword_rect(self):
        if not self.attacking or self.class_type == "mage":
            return None

        if self.aim_direction == "right":
            return pygame.Rect(self.x + self.size, self.y + 10, 50, 10)
        if self.aim_direction == "left":
            return pygame.Rect(self.x - 50, self.y + 10, 50, 10)
        if self.aim_direction == "up":
            return pygame.Rect(self.x + 10, self.y - 50, 10, 50)
        if self.aim_direction == "down":
            return pygame.Rect(self.x + 10, self.y + self.size, 10, 50)

    def take_damage(self):
        self.health = max(0, self.health - 1)

    def draw(self):
        screen.blit(player_img, (self.x, self.y))

        # health bar
        pygame.draw.rect(screen, DARK_RED, (self.x, self.y - 10, 40, 6))
        ratio = self.health / self.max_health
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 10, 40 * ratio, 6))

        sword = self.get_sword_rect()
        if sword:
            pygame.draw.rect(screen, RED, sword)


# ================= ENEMY =================
class Enemy:
    def __init__(self):
        self.frames = enemy_frames
        self.frame_index = 0
        self.anim_timer = 0
        self.anim_speed = 6
        self.respawn()

    def respawn(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)
        self.size = 40
        self.speed = 1.5
        self.max_health = 20
        self.health = 20
        self.dead = False
        self.death_timer = 0
        self.death_anim = 0

    def move(self, player):
        if self.dead:
            return

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)

        if dist != 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def take_damage(self):
        if not self.dead:
            self.health -= 1
            if self.health <= 0:
                self.dead = True
                self.death_timer = 40
                self.death_anim = 0

    def update(self):
        if not self.dead:
            self.anim_timer += 1

            if self.anim_timer >= self.anim_speed:
                self.anim_timer = 0
                self.frame_index += 1

                if self.frame_index >= len(self.frames):
                    self.frame_index = 0
        else:
            self.death_timer -= 1
            self.death_anim += 1

            if self.death_timer <= 0:
                self.respawn()

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def draw(self):
        # DEAD ANIMATION
        if self.dead:
            alpha_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)

            shrink = max(5, self.size - self.death_anim)

            pygame.draw.circle(
                alpha_surface,
                (255, 80, 80, 180),
                (shrink // 2, shrink // 2),
                shrink // 2
            )

            screen.blit(alpha_surface, (self.x, self.y))
            return

        # NORMAL ENEMY SPRITE
        frame = self.frames[self.frame_index]
        frame = pygame.transform.scale(frame, (self.size, self.size))
        screen.blit(frame, (self.x, self.y))

        # HEALTH BAR
        pygame.draw.rect(screen, DARK_RED, (self.x, self.y - 10, 40, 6))
        ratio = self.health / self.max_health
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 10, 40 * ratio, 6))


# ================= SETUP =================
player = None
enemy = Enemy()
clock = pygame.time.Clock()
projectiles = []

# ================= SCREENS =================
def draw_start():
    screen.fill(BLACK)
    screen.blit(big_font.render("SELECT CLASS", True, WHITE), (200, 120))
    screen.blit(font.render("1 Warrior", True, GREEN), (250, 250))
    screen.blit(font.render("2 Mage", True, GREEN), (250, 300))
    screen.blit(font.render("3 Rogue", True, GREEN), (250, 350))
    screen.blit(font.render("ENTER to start", True, WHITE), (250, 450))


def draw_game_over():
    screen.fill(BLACK)

    title = big_font.render("GAME OVER", True, RED)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))

    restart = font.render("Press R to restart", True, WHITE)
    screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 300))


# ================= MAIN LOOP =================
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            if game_state == START:
                if event.key == pygame.K_1:
                    selected_class = "warrior"
                if event.key == pygame.K_2:
                    selected_class = "mage"
                if event.key == pygame.K_3:
                    selected_class = "rogue"
                if event.key == pygame.K_RETURN and selected_class:
                    player = Fighter(selected_class)
                    enemy = Enemy()
                    projectiles = []
                    game_state = PLAYING

            elif game_state == PLAYING:
                if event.key == pygame.K_SPACE:
                    player.attack()

            elif game_state == GAME_OVER:
                if event.key == pygame.K_r:
                    game_state = START

    keys = pygame.key.get_pressed()
    screen.fill(WHITE)

    if game_state == START:
        draw_start()

    elif game_state == PLAYING:
        player.handle_aim(keys)
        player.move(keys)
        player.update()

        enemy.move(player)
        enemy.update()

        for proj in projectiles[:]:
            proj.move()

            if proj.get_rect().colliderect(enemy.get_rect()):
                damage = CLASS_STATS[player.class_type].get("proj_damage", 1)
                for _ in range(damage):
                    enemy.take_damage()
                proj.alive = False

            if not proj.alive:
                projectiles.remove(proj)

        if enemy.get_rect().colliderect(player.get_rect()):
            player.take_damage()

        sword = player.get_sword_rect()
        if sword and sword.colliderect(enemy.get_rect()):
            enemy.take_damage()

        if player.health <= 0:
            game_state = GAME_OVER

        player.draw()
        enemy.draw()

        for proj in projectiles:
            proj.draw()

    elif game_state == GAME_OVER:
        draw_game_over()

    pygame.display.flip()
    clock.tick(60)