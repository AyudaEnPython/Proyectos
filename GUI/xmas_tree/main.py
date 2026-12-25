"""AyudaEnPython: https://www.facebook.com/groups/ayudapython."""

import math
import random
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from turtle import Screen, Turtle, TurtleScreen, done
from typing import Self

type Points = tuple[float, float]
type Function = Callable[[Turtle], None]
WIDTH: int = 600
HEIGHT: int = 400
LAYERS: list[tuple[int, int]] = [(size, 210 - size) for size in range(60, 151, 30)]


def _light_coords(rng: random.Random, min_dist: float = 17) -> list[Points]:
    coords: list[Points] = []

    def add(x: float, y: float) -> None:
        if all(math.dist((x, y), prev) >= min_dist for prev in coords):
            coords.append((x, y))

    for size, top in LAYERS:
        rows = max(3, round(size / 25))
        step_y = size * 0.76 / rows
        for row in range(rows):
            base_y = top - size * 0.16 - (row + 0.5) * step_y
            y = base_y + rng.uniform(-step_y * 0.25, step_y * 0.25)
            half_w = (top - y) * 0.92
            cols = max(2, round(2 * half_w / 24))
            step_x = 2 * half_w / cols
            for col in range(cols):
                x = (
                    -half_w
                    + (col + 0.5) * step_x
                    + rng.uniform(-step_x * 0.32, step_x * 0.32)
                )
                add(x, y)
        for x in (-size * 0.88, size * 0.88):
            add(x, top - size * 0.92)
    return coords


@dataclass
class Flake:
    x: float
    y: float
    speed: float
    drift: float
    size: int

    @classmethod
    def random(cls, rng: random.Random) -> Self:
        return cls(
            rng.uniform(-WIDTH / 2, WIDTH / 2),
            rng.uniform(-HEIGHT / 2, HEIGHT / 2),
            rng.uniform(1, 4),
            rng.uniform(-0.8, 0.8),
            rng.randint(2, 5),
        )

    def move(self, rng: random.Random) -> None:
        self.x = (self.x + self.drift + WIDTH / 2) % WIDTH - WIDTH / 2
        self.y -= self.speed
        if self.y < -HEIGHT / 2:
            self.x = rng.uniform(-WIDTH / 2, WIDTH / 2)
            self.y = HEIGHT / 2 + rng.uniform(0, 50)


class Animation(ABC):
    def __init__(self, screen: TurtleScreen, t: Turtle, interval: int) -> None:
        self.screen, self.t, self.interval = screen, t, interval
        self._running = False
        self._timer_id: str | None = None
        t.hideturtle()
        t.penup()
        t.speed(0)

    @abstractmethod
    def _step(self) -> None: ...

    def _tick(self) -> None:
        if not self._running:
            return
        self._timer_id = None
        self.t.clear()
        self._step()
        self.screen.update()
        if self._running:
            self._timer_id = self.screen.ontimer(self._tick, self.interval)

    def start(self) -> None:
        if not self._running:
            self._running = True
            self._tick()

    def stop(self) -> None:
        self._running = False
        if self._timer_id is not None:
            self.screen.getcanvas().after_cancel(self._timer_id)
            self._timer_id = None


class Snowfall(Animation):
    def __init__(
        self,
        screen: TurtleScreen,
        t: Turtle,
        interval: int = 30,
        count: int = 110,
        rng: random.Random | None = None,
    ) -> None:
        super().__init__(screen, t, interval)
        self.rng = rng or random.Random()
        self.flakes = [Flake.random(self.rng) for _ in range(count)]

    def _step(self) -> None:
        for flake in self.flakes:
            flake.move(self.rng)
            self.t.goto(flake.x, flake.y)
            self.t.dot(flake.size, "white")


class Lights(Animation):
    def __init__(
        self,
        screen: TurtleScreen,
        t: Turtle,
        interval: int = 350,
        size: int = 7,
        colors: tuple[str, ...] = ("#ff4d4d", "#ffd24d", "#66d9ff", "#ff85e4"),
        off_color: str = "#2d5a27",
        rng: random.Random | None = None,
    ) -> None:
        super().__init__(screen, t, interval)
        self.size, self.colors, self.off_color = size, colors, off_color
        self.phase, self.rng = 0, rng or random.Random()
        self.coords = _light_coords(self.rng)

    def _step(self) -> None:
        for i, (x, y) in enumerate(self.coords):
            color = (
                self.colors[i % len(self.colors)]
                if (i + self.phase) % 2 == 0
                else self.off_color
            )
            self.t.goto(x, y)
            self.t.dot(self.size, color)
        self.phase += 1


def _draw(t: Turtle, x: float, y: float, color: str, fn: Function) -> None:
    t.penup()
    t.goto(x, y)
    t.pendown()
    t.color(color)
    t.begin_fill()
    fn(t)
    t.end_fill()
    t.hideturtle()


def _rect(t: Turtle, w: float, h: float) -> None:
    for side in (w, h) * 2:
        t.forward(side)
        t.right(90)


def _triangle(t: Turtle, size: float, top: float) -> None:
    for point in ((0, top), (size, top - size), (-size, top - size), (0, top)):
        t.goto(point)


def _star(
    t: Turtle, center: Points = (0, 165), radius: Points = (24, 10), points: int = 5
) -> None:
    (cx, cy), (outer, inner), verts = center, radius, []
    for i in range(points * 2):
        angle = math.radians(90 + i * 180 / points)
        r = outer if i % 2 == 0 else inner
        verts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    t.penup()
    t.goto(verts[0])
    t.pendown()
    for v in verts[1:] + verts[:1]:
        t.goto(v)


def trunk(t: Turtle, color: str = "chocolate") -> None:
    w, h = WIDTH / 15, HEIGHT / 8
    _draw(t, -w / 2, -90, color, lambda t: _rect(t, w, h))


def snow(t: Turtle, color: str = "white") -> None:
    _draw(t, -WIDTH / 2, -140, color, lambda t: _rect(t, WIDTH, WIDTH / 10))


def tree(t: Turtle, color: str = "forest green") -> None:
    for size, top in LAYERS:
        _draw(t, 0, top, color, lambda t, s=size, y=top: _triangle(t, s, y))


def star(t: Turtle, y: float = 170, color: str = "yellow") -> None:
    _draw(t, 0, y, color, _star)


def setup_screen(title: str = "Merry Christmas!", bg: str = "sky blue") -> TurtleScreen:
    s = Screen()
    s.setup(WIDTH, HEIGHT)
    s.screensize(WIDTH, HEIGHT)
    c = s.getcanvas()
    c.hscroll.grid_remove()  # pyright: ignore
    c.vscroll.grid_remove()  # pyright: ignore
    s.bgcolor(bg)
    s.tracer(0)
    s.title(title)
    return s


def main() -> None:
    s = setup_screen()
    l, e, u, g, i, m = [Turtle() for _ in range(6)]
    trunk(l)
    snow(e)
    tree(u)
    star(g)
    Lights(s, i).start()
    Snowfall(s, m).start()
    done()


if __name__ == "__main__":
    main()
