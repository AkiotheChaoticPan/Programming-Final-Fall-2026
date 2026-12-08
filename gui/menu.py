from gui.settings import *

class Menu:

    def __init__(self):
        self.font = pygame.font.Font(None, 60)
        self.small_font = pygame.font.Font(None, 36)

        self.state = "title"
        self.volume = 0.5
        self.buttons = ["Start Game", "Settings", "Quit"]
        self.selected = 0

    def draw_text(self, screen, text, font, x, y):
        image = font.render(text, True, WHITE)
        rect = image.get_rect(center=(x, y))
        screen.blit(image, rect)

    def draw(self, screen):

        screen.fill(BLACK)

        if self.state == "title":
            self.draw_text(
                screen, "GAME TITLE \n WASD TO MOVE, SPACE TO ATTACK",
                self.font, SCREEN_WIDTH // 2, 150
            )

            # bahaba
            for i, button in enumerate(self.buttons):
                color = WHITE if i == self.selected else (120, 120, 120)

                image = self.small_font.render(button, True, color)
                rect = image.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 60))
                screen.blit(image, rect)


        elif self.state == "settings":
            self.draw_text(
                screen, "SETTINGS",
                self.font, SCREEN_WIDTH // 2, 150
            )

            self.draw_text(
                screen,
                f"Music Volume: {int(self.volume * 100)}%",
                self.small_font,
                SCREEN_WIDTH // 2,
                250
            )

            self.draw_text(
                screen, "LEFT / RIGHT to adjust",
                self.small_font, SCREEN_WIDTH // 2, 300
            )

            self.draw_text(
                screen, "Press ESC to return",
                self.small_font, SCREEN_WIDTH // 2, 350
            )

    def input(self, events):

        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.state == "title":

                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.buttons)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.buttons)
                    elif event.key == pygame.K_RETURN:

                        if self.selected == 0:
                            return "game"
                        elif self.selected == 1:
                            self.state = "settings"
                        elif self.selected == 2:
                            return "quit"


                elif self.state == "settings":

                    if event.key == pygame.K_LEFT:

                        self.volume = max(0.0, self.volume - 0.1)

                        pygame.mixer.music.set_volume(self.volume)


                    elif event.key == pygame.K_RIGHT:

                        self.volume = min(1.0, self.volume + 0.1)

                        pygame.mixer.music.set_volume(self.volume)


                    elif event.key == pygame.K_ESCAPE:
                        self.state = "title"

        return None