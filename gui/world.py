import pygame
import pytmx
from pytmx.util_pygame import load_pygame
from gui.settings import *

class World:

    def __init__(self):
        self.base_map = load_pygame("assets/tiles/map.tmx")
        self.width = self.base_map.width * self.base_map.tilewidth
        self.height = self.base_map.height * self.base_map.tileheight

        self.collision_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.collision_surface.fill(BLACK)

    # grid coordinates to screen coordinates
    def grid_to_screen(self, x, y):

        screen_x = (x - y) * (TILE_WIDTH / 2)
        screen_x += SCREEN_WIDTH / 2

        screen_y = (x + y) * (TILE_HEIGHT / 2)
        screen_y += 400

        return screen_x, screen_y

    # screen to grid (this exists solely for checking where the player is in the world)
    def screen_to_grid(self, screen_x, screen_y):
        screen_x -= SCREEN_WIDTH / 2
        screen_y -= 400

        x = (screen_x / (TILE_WIDTH / 2) +
             screen_y / (TILE_HEIGHT / 2)) / 2

        y = (screen_y / (TILE_HEIGHT / 2) -
             screen_x / (TILE_WIDTH / 2)) / 2

        return x, y

    def draw_collision_map(self):
        self.collision_surface.fill(BLACK)

        for layer in self.base_map.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile = self.base_map.get_tile_image_by_gid(gid)

                    if tile:
                        screen_x, screen_y = self.grid_to_screen(x, y)
                        self.collision_surface.blit(
                            tile,
                            (int(screen_x - TILE_WIDTH / 2),
                             int(screen_y - TILE_HEIGHT / 2))
                        )

    def is_outside_map(self, x, y):
        return (
                x < 0 or
                y < 0 or
                x >= self.base_map.width or
                y >= self.base_map.height
        )

    # really detection for boundaries, the walls were very buggy so they were removed
    def is_wall(self, x, y):
        screen_x, screen_y = self.grid_to_screen(x, y)

        pixel_x = round(screen_x)
        pixel_y = round(screen_y)

        if (pixel_x < 0 or pixel_y < 0 or
                pixel_x >= SCREEN_WIDTH or
                pixel_y >= SCREEN_HEIGHT):
            return True

        color = self.collision_surface.get_at(
            (pixel_x, pixel_y)
        )[:3]

        return color == BLACK

    # death tile, if touching die
    # references the file layered "death", minor delays with checking death, i gave up it mostly works
    def is_death_tile(self, x, y):
        tile_x = round(x)
        tile_y = round(y)

        if (
                tile_x >= self.base_map.width or
                tile_y >= self.base_map.height):
            return False

        death_layer = self.base_map.get_layer_by_name("death")

        return death_layer.data[tile_y][tile_x] != 0


    # draw the tiled map file
    def draw(self, screen):

        for layer in self.base_map.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile = self.base_map.get_tile_image_by_gid(gid)
                    if tile:
                        screen_x, screen_y = self.grid_to_screen(x, y)
                        screen.blit(tile, (screen_x - TILE_WIDTH / 2, screen_y - TILE_HEIGHT / 2))