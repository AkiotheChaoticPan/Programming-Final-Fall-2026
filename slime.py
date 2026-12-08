import pygame
import player

from gui.settings import *

class Slime:
    def __init__(self, world, x, y):
        self.world = world

        self.health = 40

        self.x = x
        self.y = y
        self.dx = 0
        self.dy = 0

        # movement variables
        self.speed = 0.5
        self.direction = "down"
        self.is_moving = False

        self.animations = {
            "back_left": [
                pygame.image.load(
                    f"assets/sprites/blue_slime/blue_slime_back_left_{i}.png"
                ).convert_alpha()
                for i in range(1, 10)
            ],
            "back_right": [
                pygame.image.load(
                    f"assets/sprites/blue_slime/blue_slime_back_right_{i}.png"
                ).convert_alpha()
                for i in range(1, 10)
            ],
            "front_left": [
                pygame.image.load(
                    f"assets/sprites/blue_slime/blue_slime_front_left_{i}.png"
                ).convert_alpha()
                for i in range(1, 10)
            ],
            "front_right": [
                pygame.image.load(
                    f"assets/sprites/blue_slime/blue_slime_front_right_{i}.png"
                ).convert_alpha()
                for i in range(1, 10)
            ]
        }

        self.current_animation = "front_right"
        self.set_animation("front_right")
        self.frame_index = 0
        self.animation_speed = 8
        self.animation_timer = 0

        self.attack_timer = 0
        self.attack_dur = 0.3
        self.attack_range = 20
        self.attack_cooldown = 1.0
        self.attack_timer = 0

        # indicates when slime is hit
        self.hit_flash_timer = 0
        self.hit_flash_duration = 0.15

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

    def update(self, dt, player):
        self.move(dt, player)
        self.animate(dt)
        self.attack(player, dt)
        self.check_death()

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt
        if self.health <= 0:
            return

    def draw(self, screen):

        if self.health <= 0:
            return


        animation = self.animations[self.current_animation]

        x, y = self.world.grid_to_screen(self.x, self.y)
        sprite = animation[self.frame_index]

        if self.hit_flash_timer > 0:
            sprite = sprite.copy()
            sprite.fill((255, 255, 255), special_flags=pygame.BLEND_RGBA_ADD)

        screen.blit(
            sprite,
            (int(x - sprite.get_width() // 2),
             int(y - sprite.get_height() + TILE_HEIGHT // 2))
        )

    def attack(self, player, dt):
        dx = player.x - self.x
        dy = player.y - self.y
        distance = (dx ** 2 + dy ** 2) ** 0.5

        if distance < 0.5:
            self.attack_timer += dt

            if self.attack_timer >= self.attack_cooldown:
                player.health -= 5
                self.attack_timer = 0

    def check_death(self):
        if self.world.is_death_tile(self.x, self.y):
            self.health = 0

    def move(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y

        distance = (dx ** 2 + dy ** 2) ** 0.5

        self.is_moving = False

        if distance > 1:
            dx /= distance
            dy /= distance

            # Set animation direction
            if abs(dx) > abs(dy):
                if dx > 0:
                    self.set_animation("front_right")
                else:
                    self.set_animation("back_left")
            else:
                if dy > 0:
                    self.set_animation("front_left")
                else:
                    self.set_animation("back_right")

            self.is_moving = True

            new_x = self.x + dx * self.speed * dt
            new_y = self.y + dy * self.speed * dt

            if (not self.world.is_wall(new_x, self.y)
                    and not self.world.is_death_tile(new_x, self.y)):
                self.x = new_x

            if (not self.world.is_wall(self.x, new_y)
                    and not self.world.is_death_tile(self.x, new_y)):
                self.y = new_y