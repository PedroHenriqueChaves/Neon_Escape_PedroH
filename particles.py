"""Particle, shockwave ring, trail, and floating text visual effects."""

from __future__ import annotations

import math
import random
import pygame


class Particle:
    def __init__(
        self,
        pos: tuple[float, float],
        color: tuple[int, int, int],
        speed_range: tuple[float, float] = (55.0, 190.0),
        life_range: tuple[float, float] = (0.28, 0.72),
        size_range: tuple[float, float] = (2.0, 5.2),
        drag: float = 3.2,
    ):
        self.pos = pygame.Vector2(pos)
        angle = random.random() * math.tau
        speed = random.uniform(*speed_range)
        self.velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        self.life = random.uniform(*life_range)
        self.max_life = self.life
        self.size = random.uniform(*size_range)
        self.drag = drag
        self.color = color

    def update(self, dt: float) -> None:
        self.pos += self.velocity * dt
        damping = math.exp(-self.drag * dt)
        self.velocity *= damping
        self.life -= dt

    def draw(self, surface: pygame.Surface, glow: bool = True) -> None:
        if self.life <= 0:
            return
        ratio = self.life / self.max_life
        radius = max(1, int(self.size * ratio))
        cx, cy = int(self.pos.x), int(self.pos.y)
        if glow and radius >= 2:
            glow_color = (self.color[0] // 3, self.color[1] // 3, self.color[2] // 3)
            pygame.draw.circle(surface, glow_color, (cx, cy), radius + 3)
        pygame.draw.circle(surface, self.color, (cx, cy), radius)


class ShockwaveRing:
    def __init__(
        self,
        pos: tuple[float, float],
        color: tuple[int, int, int],
        max_radius: float = 120.0,
        duration: float = 0.42,
        width: int = 3,
    ):
        self.pos = (int(pos[0]), int(pos[1]))
        self.color = color
        self.max_radius = max_radius
        self.duration = duration
        self.elapsed = 0.0
        self.width = width

    @property
    def alive(self) -> bool:
        return self.elapsed < self.duration

    def update(self, dt: float) -> None:
        self.elapsed += dt

    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        progress = self.elapsed / self.duration
        eased = 1.0 - (1.0 - progress) ** 3
        radius = max(2, int(self.max_radius * eased))
        alpha_width = max(1, int(self.width * (1.0 - progress)))
        fade = max(0.0, 1.0 - progress)
        col = (
            int(self.color[0] * fade),
            int(self.color[1] * fade),
            int(self.color[2] * fade),
        )
        pygame.draw.circle(surface, col, self.pos, radius, alpha_width)


class FloatingText:
    def __init__(
        self,
        pos: tuple[float, float],
        text: str,
        color: tuple[int, int, int],
        duration: float = 0.85,
        vy: float = -48.0,
    ):
        self.pos = pygame.Vector2(pos)
        self.text = text
        self.color = color
        self.duration = duration
        self.elapsed = 0.0
        self.vy = vy

    @property
    def alive(self) -> bool:
        return self.elapsed < self.duration

    def update(self, dt: float) -> None:
        self.elapsed += dt
        self.pos.y += self.vy * dt
        self.vy *= math.exp(-1.5 * dt)

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        if not self.alive:
            return
        alpha = max(0, min(255, int(255 * (1.0 - self.elapsed / self.duration) ** 0.7)))
        img = font.render(self.text, True, self.color)
        img.set_alpha(alpha)
        rect = img.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        surface.blit(img, rect)


class ParticleSystem:
    """Manages bounded pools of particles, shockwaves, and floating texts."""

    def __init__(self, max_particles: int = 320, glow: bool = True):
        self.max_particles = max_particles
        self.glow = glow
        self.particles: list[Particle] = []
        self.rings: list[ShockwaveRing] = []
        self.texts: list[FloatingText] = []
        self._font: pygame.font.Font | None = None

    def configure(self, max_particles: int, glow: bool) -> None:
        self.max_particles = max(20, max_particles)
        self.glow = glow
        if len(self.particles) > self.max_particles:
            self.particles = self.particles[-self.max_particles :]

    def clear(self) -> None:
        self.particles.clear()
        self.rings.clear()
        self.texts.clear()

    def burst(
        self,
        pos: tuple[float, float],
        color: tuple[int, int, int],
        amount: int = 16,
        speed_range: tuple[float, float] = (55.0, 200.0),
    ) -> None:
        for _ in range(amount):
            self.particles.append(Particle(pos, color, speed_range=speed_range))
        if len(self.particles) > self.max_particles:
            self.particles = self.particles[-self.max_particles :]

    def ring(
        self,
        pos: tuple[float, float],
        color: tuple[int, int, int],
        max_radius: float = 110.0,
        duration: float = 0.42,
        width: int = 4,
    ) -> None:
        self.rings.append(ShockwaveRing(pos, color, max_radius, duration, width))
        if len(self.rings) > 18:
            self.rings = self.rings[-18:]

    def float_text(
        self,
        pos: tuple[float, float],
        text: str,
        color: tuple[int, int, int],
        duration: float = 0.85,
    ) -> None:
        self.texts.append(FloatingText(pos, text, color, duration=duration))
        if len(self.texts) > 24:
            self.texts = self.texts[-24:]

    def update(self, dt: float) -> None:
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

        for r in self.rings:
            r.update(dt)
        self.rings = [r for r in self.rings if r.alive]

        for t in self.texts:
            t.update(dt)
        self.texts = [t for t in self.texts if t.alive]

    def draw(self, surface: pygame.Surface) -> None:
        if self._font is None:
            self._font = pygame.font.Font(None, 24)
        for r in self.rings:
            r.draw(surface)
        for p in self.particles:
            p.draw(surface, glow=self.glow)
        for t in self.texts:
            t.draw(surface, self._font)
