"""Collectible items with distinct silhouettes, glow, and bobbing animation."""

from __future__ import annotations

import math
import random
import pygame

from settings import ARENA_RECT, CYAN, GREEN, VIOLET, WHITE, YELLOW


COLLECTIBLE_META = {
    "energy": {"color": GREEN, "label": "ENERGIA"},
    "bonus": {"color": YELLOW, "label": "BONUS"},
    "shield": {"color": CYAN, "label": "ESCUDO"},
    "overcharge": {"color": VIOLET, "label": "SOBRECARGA"},
}


class Collectible:
    """Spawnable energy, bonus, shield, or overcharge core."""

    def __init__(self, kind: str | None = None, pos: tuple[float, float] | None = None):
        if kind is None:
            roll = random.random()
            if roll < 0.48:
                self.kind = "energy"
            elif roll < 0.78:
                self.kind = "bonus"
            elif roll < 0.90:
                self.kind = "shield"
            else:
                self.kind = "overcharge"
        else:
            self.kind = kind

        if pos is None:
            x = random.randint(ARENA_RECT.left + 44, ARENA_RECT.right - 44)
            y = random.randint(ARENA_RECT.top + 44, ARENA_RECT.bottom - 44)
        else:
            x, y = int(pos[0]), int(pos[1])

        self.rect = pygame.Rect(x - 13, y - 13, 26, 26)
        self.timer = random.random() * 4.0
        self.color = COLLECTIBLE_META[self.kind]["color"]

    def relocate(self) -> None:
        x = random.randint(ARENA_RECT.left + 44, ARENA_RECT.right - 44)
        y = random.randint(ARENA_RECT.top + 44, ARENA_RECT.bottom - 44)
        self.rect.center = (x, y)

    def update(self, dt: float) -> None:
        self.timer += dt

    def draw(self, surface: pygame.Surface, glow: bool = True) -> None:
        bob = int(3.5 * math.sin(self.timer * 5.0))
        cx, cy = self.rect.centerx, self.rect.centery + bob
        pulse = 1.0 + 0.12 * math.sin(self.timer * 6.5)

        if glow:
            halo_r = int(20 * pulse)
            halo = pygame.Surface((halo_r * 2 + 2, halo_r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*self.color, 52), (halo_r + 1, halo_r + 1), halo_r)
            surface.blit(halo, (cx - halo_r - 1, cy - halo_r - 1))

        if self.kind == "energy":
            pygame.draw.circle(surface, self.color, (cx, cy), int(11 * pulse), 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)
        elif self.kind == "bonus":
            r = int(12 * pulse)
            pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
            pygame.draw.polygon(surface, self.color, pts)
            pygame.draw.polygon(surface, WHITE, pts, 2)
        elif self.kind == "shield":
            r = int(12 * pulse)
            pygame.draw.circle(surface, self.color, (cx, cy), r, 2)
            hex_pts = [
                (cx + math.cos(i * math.tau / 6 - math.pi / 2) * (r - 4),
                 cy + math.sin(i * math.tau / 6 - math.pi / 2) * (r - 4))
                for i in range(6)
            ]
            pygame.draw.polygon(surface, WHITE, hex_pts, 2)
        else:
            r = int(12 * pulse)
            angle = self.timer * 3.0
            pts = [
                (cx + math.cos(angle + i * math.tau / 3) * r,
                 cy + math.sin(angle + i * math.tau / 3) * r)
                for i in range(3)
            ]
            pygame.draw.polygon(surface, self.color, pts)
            pygame.draw.circle(surface, WHITE, (cx, cy), 3)
