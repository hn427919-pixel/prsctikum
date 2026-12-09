"""Главный цикл и обработка управления приложением."""

import pygame

from src.models.solar_system import SolarSystem
from src.renderers.renderer import Renderer


WINDOW_SIZE = (1200, 820)
BACKGROUND_FPS = 60


class App:
    """Окно Pygame, состояние симуляции и обработка ввода."""

    def __init__(self) -> None:
        """Инициализировать окно, модель и отрисовщик."""
        pygame.init()
        self.fullscreen = True
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        pygame.display.set_caption("Солнечная система — простая анимация")
        self.clock = pygame.time.Clock()
        self.system = SolarSystem()
        self.renderer = Renderer(self.screen.get_size())
        self.paused = False
        self.speed_multiplier = 1.0

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Обработать событие; вернуть False при запросе выхода."""
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if event.key == pygame.K_SPACE:
                self.paused = not self.paused
            elif event.key == pygame.K_F11:
                self.fullscreen = not self.fullscreen
                if self.fullscreen:
                    self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    self.screen = pygame.display.set_mode(WINDOW_SIZE)
                self.renderer = Renderer(self.screen.get_size())
            elif event.key == pygame.K_r:
                self.system = SolarSystem()
            elif event.key in (pygame.K_UP, pygame.K_EQUALS, pygame.K_PLUS):
                self.speed_multiplier = min(4.0, self.speed_multiplier + 0.25)
            elif event.key in (pygame.K_DOWN, pygame.K_MINUS):
                self.speed_multiplier = max(0.25, self.speed_multiplier - 0.25)
            elif event.key == pygame.K_LEFT:
                self.system.change_date(days=-1)
            elif event.key == pygame.K_RIGHT:
                self.system.change_date(days=1)
            elif event.key == pygame.K_PAGEUP:
                if event.mod & pygame.KMOD_SHIFT:
                    self.system.change_date(years=1)
                else:
                    self.system.change_date(months=1)
            elif event.key == pygame.K_PAGEDOWN:
                if event.mod & pygame.KMOD_SHIFT:
                    self.system.change_date(years=-1)
                else:
                    self.system.change_date(months=-1)
        return True

    def run(self) -> None:
        """Выполнять цикл обработки событий, обновления и отрисовки."""
        running = True
        while running:
            for event in pygame.event.get():
                running = self.handle_event(event) and running

            delta_time = min(self.clock.tick(BACKGROUND_FPS) / 1000.0, 0.05)
            if not self.paused:
                self.system.update(delta_time, self.speed_multiplier)
            self.renderer.draw(
                self.screen,
                self.system,
                self.paused,
                self.speed_multiplier,
            )
            pygame.display.flip()

        pygame.quit()
