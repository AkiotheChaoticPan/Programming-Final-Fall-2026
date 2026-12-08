import sys
import os

from gui.menu import *
from gui.world import World
from player import Player
from slime import Slime


class Game:

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Isometric RPG")

        self.clock = pygame.time.Clock()
        self.menu = Menu()

        self.world = World()
        self.world.draw_collision_map()

        self.player = Player(self.world)

        self.slimes = []
        self.spawn_timer = 0
        self.spawn_interval = 10

        self.state = "menu"
        self.running = True

        self.score = 0

        # load background music once
        self.play_music("Title.ogg")

    def draw_score(self):
        font = pygame.font.Font(None, 36)
        text = font.render(f"Score: {self.score}", True, WHITE)
        hea = font.render(f"Health: {self.player.health}", True, WHITE)
        self.screen.blit(text, (20, 20))
        self.screen.blit(hea, (20, 40))

    def play_music(self, filename):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            music_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "assets", "music", filename
            )

            pygame.mixer.music.stop()
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)

        except pygame.error as error:
            print("Music error:", error)

    def enter_death_state(self):
        if self.state != "dead":
            self.state = "dead"
            self.play_music("Dead.ogg")

    def draw_death_screen(self):
        self.screen.fill((0, 0, 0))

        font = pygame.font.Font(None, 64)
        small_font = pygame.font.Font(None, 32)

        title = font.render("YOU DIED", True, (255, 0, 0))
        restart = small_font.render("Press R to Restart", True, (255, 255, 255))
        quit_text = small_font.render("Press ESC to Quit", True, (255, 255, 255))
        score_text = small_font.render("Your final score is: " + str(self.score), True, (255, 255, 255))

        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))
        self.screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, 250))
        self.screen.blit(quit_text, (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 300))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 350))

    def spawn_slime(self):
        x = 10
        y = 10

        self.slimes.append(Slime(self.world, x, y))

    # running the game
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            events = pygame.event.get()

            # handle events
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.KEYDOWN:

                    if self.state == "dead":
                        if event.key == pygame.K_r:
                            self.player = Player(self.world)
                            self.slimes = []
                            self.spawn_timer = 0
                            self.score = 0
                            self.state = "game"
                            self.play_music("Caves.ogg")

                        elif event.key == pygame.K_ESCAPE:
                            self.running = False

                    elif self.state == "game":
                        if event.key == pygame.K_SPACE:
                            self.player.attack()
                        if event.key == pygame.K_ESCAPE:
                            self.state = "menu"

            # menu
            if self.state == "menu":
                result = self.menu.input(events)

                if result == "game":
                    self.state = "game"
                    self.play_music("Caves.ogg")

                elif result == "quit":
                    self.running = False

                self.menu.draw(self.screen)

            # game running
            elif self.state == "game":
                self.screen.fill(BLACK)

                self.player.update(dt, self.screen)

                for slime in self.slimes:
                    if slime.health > 0:
                        slime.update(dt, self.player)

                        if self.player.check_fireball_collision(slime):
                            self.score += 100
                self.spawn_timer += dt

                if self.spawn_timer >= self.spawn_interval:
                    self.spawn_slime()
                    self.spawn_timer = 0

                for slime in self.slimes:
                    if slime.health > 0:
                        slime.update(dt, self.player)

                self.world.draw(self.screen)

                for slime in self.slimes:
                    if slime.health > 0:
                        slime.draw(self.screen)

                if self.player.health <= 0:
                    self.enter_death_state()
                else:
                    self.player.draw(self.screen)
                    self.player.draw_attack(self.screen)
                    self.draw_score()


            # death screen
            elif self.state == "dead":
                self.draw_death_screen()

            pygame.display.flip()

        pygame.mixer.music.stop()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
