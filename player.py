import pygame

from gui.settings import *

class Player:
    def __init__(self, world):
        self.world = world
        self.health = 20
        self.x = 20
        self.y = 15
        self.dx = 0
        self.dy = 0


        # movement variables
        self.speed = 5
        self.direction = "down"
        self.is_moving = False

        self.animations = {
            "back_left": [
                pygame.image.load(
                    f"assets/sprites/player/player_back_left_{i}.png"
                ).convert_alpha()
                for i in range(1, 9)
            ],
            "back_right": [
                pygame.image.load(
                    f"assets/sprites/player/player_back_right_{i}.png"
                ).convert_alpha()
                for i in range(1, 8)
            ],
            "front_left": [
                pygame.image.load(
                    f"assets/sprites/player/player_front_left_{i}.png"
                ).convert_alpha()
                for i in range(1, 11)
            ],
            "front_right": [
                pygame.image.load(
                    f"assets/sprites/player/player_front_right_{i}.png"
                ).convert_alpha()
                for i in range(1, 9)
            ]
        }

        self.current_animation = "front_right"
        self.set_animation("front_right")
        self.frame_index = 0
        self.animation_speed = 8
        self.animation_timer = 0

        # attack
        self.fireball_x = self.x
        self.fireball_y = self.y
        self.fireball_speed = 5
        self.fireball_active = False
        self.fireball_dx = 0
        self.fireball_dy = 0

        self.fireball_animation = [
            pygame.image.load(
                f"assets/sprites/fireball/fireball_{i}.png"
            ).convert_alpha()
            for i in range(1, 5)
        ]

        self.fireball_frame = 0
        self.fireball_timer = 0
        self.fireball_lifetime_timer = 0
        self.fireball_life = 1.5
        self.fireball_animation_speed = 12

        self.attack_timer = 0
        self.attack_dur = 0.3
        self.attack_range = 20

    def key_input(self):
        keys = pygame.key.get_pressed()

        self.dx = 0
        self.dy = 0
        self.is_moving = False


        if keys[pygame.K_w]:
            self.dy = -1
            self.direction = "up"
            self.is_moving = True
            self.set_animation("back_right")
        elif keys[pygame.K_s]:
            self.dy = 1
            self.direction = "down"
            self.is_moving = True
            self.set_animation("front_left")
        elif keys[pygame.K_a]:
            self.dx = -1
            self.direction = "left"
            self.is_moving = True
            self.set_animation("back_left")
        elif keys[pygame.K_d]:
            self.dx = 1
            self.direction = "right"
            self.is_moving = True
            self.set_animation("front_right")

    def animate(self, dt):
        if self.is_moving:
            self.animation_timer += dt

            if self.animation_timer >= 1 / self.animation_speed:
                self.frame_index += 1
                self.animation_timer = 0

                if self.frame_index >= len(self.animations[self.current_animation]):
                    self.frame_index = 0

        else:
            self.frame_index = 0
            self.animation_timer = 0

    # reset animation
    def set_animation(self, animation):
        if self.current_animation != animation:
            self.current_animation = animation
            self.frame_index = 0
            self.animation_timer = 0

    def update(self, dt, screen):
        self.key_input()
        self.move(dt, screen)
        self.animate(dt)
        self.check_death()

        if self.fireball_active:
            self.move_fireball(dt)
            self.animate_fireball(dt)

    def attack(self):
        if not self.fireball_active:
            self.fireball_x = self.x
            self.fireball_y = self.y

            self.fireball_dx = 0
            self.fireball_dy = 0


            if self.direction == "up":
                self.fireball_dy = -1
            elif self.direction == "down":
                self.fireball_dy = 1
            elif self.direction == "left":
                self.fireball_dx = -1
            elif self.direction == "right":
                self.fireball_dx = 1

            self.fireball_active = True
            self.fireball_frame = 0
            self.fireball_timer = 0
            self.fireball_lifetime_timer = 0

    def check_fireball_collision(self, slime):
        if self.fireball_active and slime.health > 0:
            dx = slime.x - self.fireball_x
            dy = slime.y - self.fireball_y
            distance = (dx ** 2 + dy ** 2) ** 0.5

            if distance < 0.5:
                slime.health -= 10
                slime.hit_flash_timer = slime.hit_flash_duration
                self.fireball_active = False

                if slime.health <= 0:
                    return True

        return False

    def move_fireball(self, dt):
        if self.fireball_active:
            self.fireball_x += self.fireball_dx * self.fireball_speed * dt
            self.fireball_y += self.fireball_dy * self.fireball_speed * dt

            self.fireball_lifetime_timer += dt

            if self.fireball_lifetime_timer >= self.fireball_life:
                self.fireball_active = False

    def animate_fireball(self, dt):
        if self.fireball_active:
            self.fireball_timer += dt

            if self.fireball_timer >= 1 / self.fireball_animation_speed:
                self.fireball_frame += 1
                self.fireball_timer = 0

                if self.fireball_frame >= len(self.fireball_animation):
                    self.fireball_frame = 0

    def draw_attack(self, screen):
        if self.fireball_active:
            x, y = self.world.grid_to_screen(
                self.fireball_x, self.fireball_y
            )

            sprite = self.fireball_animation[self.fireball_frame]

            screen.blit(
                sprite,
                (int(x - sprite.get_width() // 2),
                 int(y - sprite.get_height() // 2))
            )

    def check_death(self):
        if self.world.is_death_tile(self.x, self.y):
            self.health = 0

    def move(self, dt, screen):
        new_x = self.x + self.dx * self.speed * dt
        new_y = self.y + self.dy * self.speed * dt

        # collision detection against edge of map
        if not self.world.is_wall(new_x, self.y):
            self.x = new_x
        if not self.world.is_wall(self.x, new_y):
            self.y = new_y

    def draw(self, screen):
        animation = self.animations[self.current_animation]
        self.frame_index %= len(animation)

        x, y = self.world.grid_to_screen(self.x, self.y)
        sprite = animation[int(self.frame_index)]

        screen.blit(sprite, (int(x - sprite.get_width() // 2), int(y - sprite.get_height() + TILE_HEIGHT // 2))
        )