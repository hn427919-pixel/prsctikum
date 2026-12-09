"""Модель Солнечной системы с расчётом положений на заданную дату."""

from __future__ import annotations

import math
import random
import calendar
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Optional


J2000_JULIAN_DATE = 2451545.0
SIMULATION_DAYS_PER_SECOND = 22.0
OUTERMOST_ORBIT_RADIUS = 570


@dataclass(frozen=True)
class OrbitalElements:
    """Средние элементы орбиты относительно эклиптики J2000."""

    semi_major_axis: float
    semi_major_axis_rate: float
    eccentricity: float
    eccentricity_rate: float
    inclination: float
    inclination_rate: float
    mean_longitude: float
    mean_longitude_rate: float
    longitude_perihelion: float
    longitude_perihelion_rate: float
    ascending_node: float
    ascending_node_rate: float
    epoch_julian_date: float = J2000_JULIAN_DATE
    mean_motion: Optional[float] = None


@dataclass
class Moon:
    """Спутник, движущийся вокруг планеты по условной круговой орбите."""

    orbit_radius: float
    angular_speed: float
    radius: int
    angle: float
    color: tuple[int, int, int]
    alpha: int = 220


@dataclass
class Planet:
    """Планета с визуальной орбитой и элементами для расчёта положения."""

    name: str
    orbit_radius: float
    radius: int
    angle: float
    color: tuple[int, int, int]
    elements: OrbitalElements
    alpha: int = 255
    moons: list[Moon] = field(default_factory=list)


@dataclass
class Asteroid:
    """Небольшое тело, вращающееся внутри визуального пояса астероидов."""

    orbit_radius: float
    angle: float
    angular_speed: float
    radius: int
    color: tuple[int, int, int]
    alpha: int


# Для восьми планет использованы элементы и вековые скорости NASA/JPL.
# Порядок полей: a, da, e, de, i, di, L, dL, ϖ, dϖ, Ω, dΩ.
PLANET_ELEMENTS = {
    "Меркурий": OrbitalElements(
        0.38709927, 0.00000037, 0.20563593, 0.00001906,
        7.00497902, -0.00594749, 252.25032350, 149472.67411175,
        77.45779628, 0.16047689, 48.33076593, -0.12534081,
    ),
    "Венера": OrbitalElements(
        0.72333566, 0.00000390, 0.00677672, -0.00004107,
        3.39467605, -0.00078890, 181.97909950, 58517.81538729,
        131.60246718, 0.00268329, 76.67984255, -0.27769418,
    ),
    "Земля": OrbitalElements(
        1.00000261, 0.00000562, 0.01671123, -0.00004392,
        -0.00001531, -0.01294668, 100.46457166, 35999.37244981,
        102.93768193, 0.32327364, 0.0, 0.0,
    ),
    "Марс": OrbitalElements(
        1.52371034, 0.00001847, 0.09339410, 0.00007882,
        1.84969142, -0.00813131, -4.55343205, 19140.30268499,
        -23.94362959, 0.44441088, 49.55953891, -0.29257343,
    ),
    "Юпитер": OrbitalElements(
        5.20288700, -0.00011607, 0.04838624, -0.00013253,
        1.30439695, -0.00183714, 34.39644051, 3034.74612775,
        14.72847983, 0.21252668, 100.47390909, 0.20469106,
    ),
    "Сатурн": OrbitalElements(
        9.53667594, -0.00125060, 0.05386179, -0.00050991,
        2.48599187, 0.00193609, 49.95424423, 1222.49362201,
        92.59887831, -0.41897216, 113.66242448, -0.28867794,
    ),
    "Уран": OrbitalElements(
        19.18916464, -0.00196176, 0.04725744, -0.00004397,
        0.77263783, -0.00242939, 313.23810451, 428.48202785,
        170.95427630, 0.40805281, 74.01692503, 0.04240589,
    ),
    "Нептун": OrbitalElements(
        30.06992276, 0.00026291, 0.00859048, 0.00005105,
        1.77004347, 0.00035372, -55.12002969, 218.45945325,
        44.96476227, -0.32241464, 131.78422574, -0.00508664,
    ),
    # Средние элементы Плутона NASA/NSSDC на эпоху J2000.
    # Период Плутона принят равным 248 годам.
    "Плутон": OrbitalElements(
        39.48168677, 0.0, 0.24880766, 0.0,
        17.14175, 0.0, 238.92881, 0.0,
        224.06676, 0.0, 110.30347, 0.0,
        mean_motion=360.0 / (248.0 * 365.256),
    ),
}


class SolarSystem:
    """Хранит небесные тела и рассчитывает их положение на дату симуляции."""

    def __init__(self, seed: int = 21) -> None:
        """Создать небесные тела и начать симуляцию с текущей локальной даты."""
        self.simulation_date = datetime.now().astimezone()
        self.planets = [
            Planet(
                "Меркурий", 92, 5, 0.0, (177, 169, 158),
                PLANET_ELEMENTS["Меркурий"], 235,
            ),
            Planet(
                "Венера", 139, 8, 0.0, (239, 190, 116),
                PLANET_ELEMENTS["Венера"], 245,
            ),
            Planet(
                "Земля", 198, 9, 0.0, (89, 160, 255), PLANET_ELEMENTS["Земля"], 255,
                [Moon(18, 1.25, 3, 1.1, (205, 214, 230), 235)],
            ),
            Planet(
                "Марс", 253, 7, 0.0, (238, 105, 83), PLANET_ELEMENTS["Марс"], 245,
                [
                    Moon(13, 1.6, 2, 0.3, (186, 177, 170), 210),
                    Moon(21, -1.0, 2, 0.8, (163, 157, 153), 190),
                ],
            ),
            Planet(
                "Юпитер", 348, 20, 0.0, (218, 171, 126), PLANET_ELEMENTS["Юпитер"], 250,
                [
                    Moon(30, 0.95, 4, 0.5, (223, 218, 205), 230),
                    Moon(40, -0.72, 3, 3.2, (194, 207, 220), 210),
                ],
            ),
            Planet(
                "Сатурн", 452, 16, 0.0, (226, 205, 150), PLANET_ELEMENTS["Сатурн"], 245,
                [Moon(27, 0.8, 4, 2.1, (224, 218, 195), 225)],
            ),
            Planet(
                "Уран", 500, 12, 0.0, (126, 213, 220),
                PLANET_ELEMENTS["Уран"], 240,
            ),
            Planet(
                "Нептун", 545, 12, 0.0, (83, 119, 255),
                PLANET_ELEMENTS["Нептун"], 245,
            ),
            Planet(
                "Плутон", OUTERMOST_ORBIT_RADIUS, 5, 0.0,
                (191, 158, 139), PLANET_ELEMENTS["Плутон"], 225,
            ),
        ]
        self.asteroid_inner_radius = 286
        self.asteroid_outer_radius = 316
        generator = random.Random(seed)
        self.asteroids = [
            Asteroid(
                generator.uniform(
                    self.asteroid_inner_radius, self.asteroid_outer_radius
                ),
                generator.uniform(0.0, math.tau),
                generator.uniform(0.16, 0.24),
                generator.choice((1, 1, 1, 2)),
                generator.choice(
                    ((161, 151, 139), (190, 174, 148), (128, 139, 150))
                ),
                generator.randint(95, 185),
            )
            for _ in range(560)
        ]
        self.elapsed_time = 0.0
        self._update_planet_angles()

    @property
    def current_date_text(self) -> str:
        """Вернуть дату симуляции в формате ДД.ММ.ГГГГ."""
        return self.simulation_date.strftime("%d.%m.%Y")

    def update(self, delta_time: float, speed_multiplier: float = 1.0) -> None:
        """Продвинуть дату симуляции и пересчитать положения тел."""
        simulated_days = delta_time * speed_multiplier * SIMULATION_DAYS_PER_SECOND
        self.simulation_date += timedelta(days=simulated_days)
        self.elapsed_time += delta_time
        self._update_planet_angles()

        for planet in self.planets:
            for moon in planet.moons:
                moon.angle = (
                    moon.angle + moon.angular_speed * delta_time * speed_multiplier
                ) % math.tau
        for asteroid in self.asteroids:
            asteroid.angle = (
                asteroid.angle + asteroid.angular_speed * delta_time * speed_multiplier
            ) % math.tau

    def change_date(self, *, days: int = 0, months: int = 0, years: int = 0) -> None:
        """Изменить дату симуляции и пересчитать положения планет."""
        year = self.simulation_date.year + years
        month_index = self.simulation_date.month - 1 + months
        year += month_index // 12
        month = month_index % 12 + 1
        day = min(self.simulation_date.day, calendar.monthrange(year, month)[1])
        self.simulation_date = self.simulation_date.replace(
            year=year, month=month, day=day
        ) + timedelta(days=days)
        self._update_planet_angles()

    def _update_planet_angles(self) -> None:
        """Вычислить гелиоцентрическое направление каждой планеты на текущую дату."""
        julian_date = self._julian_date(self.simulation_date)
        for planet in self.planets:
            x, y = self._heliocentric_position(planet.elements, julian_date)
            planet.angle = math.atan2(y, x) % math.tau

    @staticmethod
    def _julian_date(date: datetime) -> float:
        """Преобразовать дату с часовым поясом в юлианскую дату UTC."""
        utc_date = date.astimezone(timezone.utc)
        j2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
        return J2000_JULIAN_DATE + (utc_date - j2000).total_seconds() / 86400.0

    @staticmethod
    def _heliocentric_position(
        elements: OrbitalElements, julian_date: float
    ) -> tuple[float, float]:
        """Рассчитать проекцию положения тела на плоскость эклиптики."""
        centuries = (julian_date - J2000_JULIAN_DATE) / 36525.0
        days_from_epoch = julian_date - elements.epoch_julian_date
        semi_major_axis = (
            elements.semi_major_axis
            + elements.semi_major_axis_rate * centuries
        )
        eccentricity = elements.eccentricity + elements.eccentricity_rate * centuries
        inclination = elements.inclination + elements.inclination_rate * centuries
        perihelion = (
            elements.longitude_perihelion
            + elements.longitude_perihelion_rate * centuries
        )
        ascending_node = (
            elements.ascending_node + elements.ascending_node_rate * centuries
        )
        mean_longitude = (
            elements.mean_longitude + elements.mean_longitude_rate * centuries
        )
        if elements.mean_motion is not None:
            mean_longitude += elements.mean_motion * days_from_epoch

        mean_anomaly = math.radians((mean_longitude - perihelion) % 360.0)
        eccentric_anomaly = mean_anomaly
        for _ in range(12):
            correction = (
                eccentric_anomaly
                - eccentricity * math.sin(eccentric_anomaly)
                - mean_anomaly
            ) / (1.0 - eccentricity * math.cos(eccentric_anomaly))
            eccentric_anomaly -= correction
            if abs(correction) < 1e-12:
                break

        # Вычислить координаты в плоскости орбиты, затем повернуть их к эклиптике J2000.
        x_orbit = semi_major_axis * (math.cos(eccentric_anomaly) - eccentricity)
        y_orbit = (
            semi_major_axis
            * math.sqrt(1.0 - eccentricity**2)
            * math.sin(eccentric_anomaly)
        )
        argument_perihelion = math.radians(perihelion - ascending_node)
        node = math.radians(ascending_node)
        tilt = math.radians(inclination)
        cos_argument = math.cos(argument_perihelion)
        sin_argument = math.sin(argument_perihelion)
        cos_node = math.cos(node)
        sin_node = math.sin(node)
        cos_tilt = math.cos(tilt)

        x = (
            (cos_argument * cos_node - sin_argument * sin_node * cos_tilt) * x_orbit
            + (-sin_argument * cos_node - cos_argument * sin_node * cos_tilt) * y_orbit
        )
        y = (
            (cos_argument * sin_node + sin_argument * cos_node * cos_tilt) * x_orbit
            + (-sin_argument * sin_node + cos_argument * cos_node * cos_tilt) * y_orbit
        )
        return x, y

    def planet_position(
        self, planet: Planet, center: tuple[float, float]
    ) -> tuple[float, float]:
        """Вернуть экранную позицию планеты по рассчитанному углу и масштабу орбиты."""
        return (
            center[0] + math.cos(planet.angle) * planet.orbit_radius,
            center[1] + math.sin(planet.angle) * planet.orbit_radius,
        )

    def moon_position(
        self, planet_position: tuple[float, float], moon: Moon
    ) -> tuple[float, float]:
        """Вернуть положение спутника относительно его планеты."""
        return (
            planet_position[0] + math.cos(moon.angle) * moon.orbit_radius,
            planet_position[1] + math.sin(moon.angle) * moon.orbit_radius,
        )
