"""Отрисовка фона, орбит и небесных тел."""

from __future__ import annotations

import math
import random

import pygame

from src.models.solar_system import OUTERMOST_ORBIT_RADIUS, Planet, SolarSystem


BACKGROUND = (7, 11, 24)
TEXT = (218, 227, 244)
MUTED_TEXT = (128, 145, 171)


class Renderer:
    """Рисует Солнечную систему и панель управления."""

    def __init__(self, size: tuple[int, int]) -> None:
        """Подготовить шрифты, звёздное поле и прозрачные слои."""
        self.width, self.height = size
        available_radius = min(self.width * 0.44, self.height * 0.42)
        self.scale = available_radius / OUTERMOST_ORBIT_RADIUS
        self.center = (self.width // 2, self.height // 2)
        self.title_font = pygame.font.SysFont("Arial", 27, bold=True)
        self.body_font = pygame.font.SysFont("Arial", 14)
        self.small_font = pygame.font.SysFont("Arial", 12)
        self.starfield = pygame.Surface(size)
        self.effects = pygame.Surface(size, pygame.SRCALPHA)
        self._create_starfield()

    def _create_starfield(self) -> None:
        """Создать неподвижный фон со случайно расположенными звёздами."""
        self.starfield.fill(BACKGROUND)
        generator = random.Random(14)
        for _ in range(230):
            x = generator.randrange(self.width)
            y = generator.randrange(self.height)
            brightness = generator.randrange(65, 165)
            radius = generator.choice((1, 1, 1, 2))
            pygame.draw.circle(
                self.starfield, (brightness, brightness + 8, brightness + 28),
                (x, y), radius,
            )

    def draw(
        self,
        screen: pygame.Surface,
        system: SolarSystem,
        paused: bool,
        speed: float,
    ) -> None:
        """Нарисовать небесные тела, орбиты и строки управления."""
        screen.blit(self.starfield, (0, 0))
        self.effects.fill((0, 0, 0, 0))
        center = self.center

        self._draw_header(screen)
        self._draw_orbits(self.effects, system)
        self._draw_asteroids(self.effects, system, center)
        self._draw_sun(self.effects, center)

        for planet in system.planets:
            position = self._planet_position(system, planet)
            self._draw_planet(self.effects, planet, position)
            self._draw_moons(self.effects, system, planet, position)

        screen.blit(self.effects, (0, 0))
        self._draw_labels(screen, system, center)
        self._draw_legend(screen, system)
        self._draw_controls(screen, system, paused, speed)

    def _planet_position(
        self, system: SolarSystem, planet: Planet
    ) -> tuple[float, float]:
        """Перевести положение планеты из координат модели в пиксели экрана."""
        x, y = system.planet_position(planet, (0.0, 0.0))
        return (
            self.center[0] + x * self.scale,
            self.center[1] + y * self.scale,
        )

    def _draw_header(self, screen: pygame.Surface) -> None:
        """Нарисовать заголовок и краткое пояснение."""
        screen.blit(self.title_font.render("СОЛНЕЧНАЯ СИСТЕМА", True, TEXT), (30, 24))
        screen.blit(
            self.body_font.render(
                "Орбиты, спутники и пояс астероидов", True, MUTED_TEXT
            ),
            (32, 59),
        )

    def _draw_orbits(self, surface: pygame.Surface, system: SolarSystem) -> None:
        """Показать круговые орбиты полупрозрачными тонкими линиями."""
        center = self.center
        for planet in system.planets:
            pygame.draw.circle(
                surface,
                (123, 150, 191, 52),
                center,
                round(planet.orbit_radius * self.scale),
                1,
            )
        pygame.draw.circle(
            surface, (196, 164, 121, 70), center,
            round(system.asteroid_inner_radius * self.scale), 1,
        )
        pygame.draw.circle(
            surface, (196, 164, 121, 70), center,
            round(system.asteroid_outer_radius * self.scale), 1,
        )

    def _draw_asteroids(
        self, surface: pygame.Surface, system: SolarSystem, center: tuple[int, int]
    ) -> None:
        """Отрисовать вращающийся разреженный пояс небольших астероидов."""
        for asteroid in system.asteroids:
            x = round(
                center[0]
                + math.cos(asteroid.angle) * asteroid.orbit_radius * self.scale
            )
            y = round(
                center[1]
                + math.sin(asteroid.angle) * asteroid.orbit_radius * self.scale
            )
            color = (*asteroid.color, asteroid.alpha)
            pygame.draw.circle(
                surface, color, (x, y), max(1, round(asteroid.radius * self.scale))
            )

    def _draw_sun(self, surface: pygame.Surface, center: tuple[int, int]) -> None:
        """Нарисовать солнце с мягким полупрозрачным свечением."""
        for radius, alpha in ((66, 10), (51, 17), (39, 28), (29, 48)):
            pygame.draw.circle(
                surface, (255, 158, 56, alpha), center,
                max(1, round(radius * self.scale)),
            )
        sun_radius = max(7, round(20 * self.scale))
        pygame.draw.circle(surface, (255, 194, 91, 255), center, sun_radius)
        pygame.draw.circle(
            surface, (255, 225, 153, 255),
            (center[0] - max(1, round(5 * self.scale)),
             center[1] - max(1, round(6 * self.scale))),
            max(3, round(9 * self.scale)),
        )
        pygame.draw.circle(
            surface, (255, 244, 203, 210),
            (center[0] - max(1, round(7 * self.scale)),
             center[1] - max(1, round(8 * self.scale))),
            max(2, round(4 * self.scale)),
        )

    def _draw_planet(
        self,
        surface: pygame.Surface,
        planet: Planet,
        position: tuple[float, float],
    ) -> None:
        """Нарисовать планету, её полупрозрачный ореол и кольца Сатурна."""
        x, y = round(position[0]), round(position[1])
        planet_radius = max(2, round(planet.radius * self.scale))
        color = (*planet.color, planet.alpha)
        pygame.draw.circle(
            surface,
            (*planet.color, 28),
            (x, y),
            planet_radius + max(2, round(8 * self.scale)),
        )
        if planet.name == "Сатурн":
            pygame.draw.ellipse(
                surface, (229, 211, 164, 175),
                pygame.Rect(
                    x - round(27 * self.scale), y - round(8 * self.scale),
                    round(54 * self.scale), max(4, round(16 * self.scale)),
                ),
                2,
            )
            pygame.draw.ellipse(
                surface, (185, 155, 116, 140),
                pygame.Rect(
                    x - round(24 * self.scale), y - round(6 * self.scale),
                    round(48 * self.scale), max(3, round(12 * self.scale)),
                ),
                1,
            )
        pygame.draw.circle(surface, color, (x, y), planet_radius)
        highlight = tuple(min(255, channel + 52) for channel in planet.color)
        pygame.draw.circle(
            surface, (*highlight, min(planet.alpha, 205)),
            (x - max(1, planet_radius // 3), y - max(1, planet_radius // 3)),
            max(1, planet_radius // 3),
        )

    def _draw_moons(
        self,
        surface: pygame.Surface,
        system: SolarSystem,
        planet: Planet,
        position: tuple[float, float],
    ) -> None:
        """Нарисовать спутники и их тонкие орбиты вокруг планеты."""
        px, py = round(position[0]), round(position[1])
        for moon in planet.moons:
            pygame.draw.circle(
                surface,
                (196, 211, 234, 65),
                (px, py),
                round(moon.orbit_radius * self.scale),
                1,
            )
            model_position = system.moon_position(
                (
                    planet.orbit_radius * math.cos(planet.angle),
                    planet.orbit_radius * math.sin(planet.angle),
                ),
                moon,
            )
            moon_position = (
                self.center[0] + model_position[0] * self.scale,
                self.center[1] + model_position[1] * self.scale,
            )
            pygame.draw.circle(
                surface, (*moon.color, moon.alpha),
                (
                    round(moon_position[0]),
                    round(moon_position[1]),
                ),
                max(1, round(moon.radius * self.scale)),
            )

    def _draw_labels(
        self, screen: pygame.Surface, system: SolarSystem, center: tuple[int, int]
    ) -> None:
        """Подписать Солнце и планеты рядом с их текущим положением."""
        sun_label = self.small_font.render("Солнце", True, (255, 219, 158))
        screen.blit(sun_label, (center[0] - sun_label.get_width() // 2, center[1] + 29))
        for planet in system.planets:
            x, y = self._planet_position(system, planet)
            label = self.small_font.render(planet.name, True, (187, 199, 219))
            screen.blit(
                label,
                (
                    round(x) + max(2, round(planet.radius * self.scale)) + 4,
                    round(y) - 7,
                ),
            )

    def _draw_legend(self, screen: pygame.Surface, system: SolarSystem) -> None:
        """Показать сводку числа планет, спутников и астероидов."""
        planets = sum(planet.name != "Плутон" for planet in system.planets)
        dwarf_planets = sum(planet.name == "Плутон" for planet in system.planets)
        moons = sum(len(planet.moons) for planet in system.planets)
        lines = (
            ("СОСТАВ СИСТЕМЫ", TEXT),
            (f"Планеты                 {planets}", MUTED_TEXT),
            (f"Карликовые планеты   {dwarf_planets}", MUTED_TEXT),
            (f"Спутники                 {moons}", MUTED_TEXT),
            (f"Астероиды              {len(system.asteroids)}", MUTED_TEXT),
        )
        box = pygame.Rect(self.width - 218, 25, 190, 142)
        pygame.draw.rect(screen, (13, 20, 37), box, border_radius=12)
        pygame.draw.rect(screen, (68, 87, 119), box, 1, border_radius=12)
        for index, (text, color) in enumerate(lines):
            font = self.body_font if index == 0 else self.small_font
            screen.blit(
                font.render(text, True, color),
                (box.x + 14, box.y + 10 + 23 * index),
            )

    def _draw_controls(
        self,
        screen: pygame.Surface,
        system: SolarSystem,
        paused: bool,
        speed: float,
    ) -> None:
        """Нарисовать состояние анимации и подсказки управления."""
        panel = pygame.Rect(20, self.height - 60, self.width - 40, 42)
        pygame.draw.rect(screen, (12, 19, 35), panel, border_radius=12)
        pygame.draw.rect(screen, (54, 71, 101), panel, 1, border_radius=12)
        state = "ПАУЗА" if paused else "АНИМАЦИЯ"
        state_color = (251, 202, 117) if paused else (118, 224, 174)
        screen.blit(
            self.body_font.render(state, True, state_color),
            (panel.x + 15, panel.y + 12),
        )
        screen.blit(
            self.small_font.render(f"Скорость: {speed:.1f}×", True, TEXT),
            (panel.x + 120, panel.y + 14),
        )
        date_text = f"Дата: {system.current_date_text}"
        screen.blit(
            self.small_font.render(date_text, True, TEXT),
            (panel.x + 235, panel.y + 14),
        )
        hint = (
            "Space — пауза • ↑/↓ — скорость • ←/→ — день • PgUp/PgDn — месяц • "
            "Shift+PgUp/PgDn — год • F11 — экран • Esc — выход"
        )
        hint_surface = self.small_font.render(hint, True, MUTED_TEXT)
        screen.blit(
            hint_surface,
            (panel.right - hint_surface.get_width() - 15, panel.y + 14),
        )
