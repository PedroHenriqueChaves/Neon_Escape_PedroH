"""Enemy archetypes, boss encounter, and enemy projectiles."""

from __future__ import annotations

import math
import random
import pygame

from settings import (
    ARENA_RECT,
    BOSS_HP_BASE,
    MAGENTA,
    ORANGE,
    RED,
    SAFE_SPAWN_DISTANCE,
    VIOLET,
    WHITE,
    YELLOW,
)


def _pick_spawn_pos(avoid_pos: tuple[float, float] | None = None) -> tuple[float, float]:
    for _ in range(18):
        side = random.choice(("top", "bottom", "left", "right"))
        if side == "top":
            x = random.uniform(ARENA_RECT.left + 26, ARENA_RECT.right - 26)
            y = ARENA_RECT.top + 22
        elif side == "bottom":
            x = random.uniform(ARENA_RECT.left + 26, ARENA_RECT.right - 26)
            y = ARENA_RECT.bottom - 22
        elif side == "left":
            x = ARENA_RECT.left + 22
            y = random.uniform(ARENA_RECT.top + 26, ARENA_RECT.bottom - 26)
        else:
            x = ARENA_RECT.right - 22
            y = random.uniform(ARENA_RECT.top + 26, ARENA_RECT.bottom - 26)
        if avoid_pos is None:
            return (x, y)
        if pygame.Vector2(x - avoid_pos[0], y - avoid_pos[1]).length() >= SAFE_SPAWN_DISTANCE:
            return (x, y)
    return (ARENA_RECT.left + 30, ARENA_RECT.top + 30)


class Enemy:
    """Base neon drone supporting distinct AI archetypes."""

    def __init__(
        self,
        difficulty: int = 1,
        kind: str = "chaser",
        avoid_pos: tuple[float, float] | None = None,
    ):
        self.kind = kind
        x, y = _pick_spawn_pos(avoid_pos)
        self.pos = pygame.Vector2(x, y)
        self.anim = random.random() * 4.0
        self.phase = random.random() * math.tau
        self.stun_timer = 0.0

        # Telegraph / dasher state
        self.dash_state = "stalk"
        self.state_timer = random.uniform(1.6, 2.8)
        self.dash_dir = pygame.Vector2(1, 0)

        if kind == "dasher":
            self.size = 28
            self.base_speed = 92.0 + difficulty * 10.0
            self.color = ORANGE
            self.accent = YELLOW
        elif kind == "orbiter":
            self.size = 26
            self.base_speed = 112.0 + difficulty * 9.0
            self.color = VIOLET
            self.accent = MAGENTA
            self.orbit_dir = random.choice((-1, 1))
        elif kind == "interceptor":
            self.size = 24
            self.base_speed = 132.0 + difficulty * 11.0
            self.color = MAGENTA
            self.accent = WHITE
        else:
            self.kind = "chaser"
            self.size = 30
            self.base_speed = 104.0 + difficulty * 12.0 + random.uniform(0.0, 26.0)
            self.color = RED
            self.accent = MAGENTA

        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.velocity = pygame.Vector2(0, 0)

    def knockback(self, origin: tuple[float, float], force: float = 280.0, stun: float = 0.55) -> None:
        away = self.pos - pygame.Vector2(origin)
        if away.length_squared() == 0:
            away = pygame.Vector2(1, 0)
        self.velocity = away.normalize() * force
        self.stun_timer = max(self.stun_timer, stun)

    def update(self, target, dt: float) -> None:
        self.anim += dt
        to_player = pygame.Vector2(target.pos) - self.pos
        dist = to_player.length()
        direction = to_player.normalize() if dist > 1e-4 else pygame.Vector2(1, 0)

        if self.stun_timer > 0.0:
            self.stun_timer = max(0.0, self.stun_timer - dt)
            self.velocity *= math.exp(-4.8 * dt)
            self.pos += self.velocity * dt
        elif self.kind == "dasher":
            self.state_timer -= dt
            if self.dash_state == "stalk":
                self.velocity = direction * self.base_speed * 0.78
                if self.state_timer <= 0.0 and dist < 390:
                    self.dash_state = "charge"
                    self.state_timer = 0.52
                    self.dash_dir = direction
            elif self.dash_state == "charge":
                self.velocity = pygame.Vector2(0, 0)
                if self.state_timer <= 0.0:
                    self.dash_state = "dash"
                    self.state_timer = 0.38
            else:
                self.velocity = self.dash_dir * (self.base_speed * 3.15)
                if self.state_timer <= 0.0:
                    self.dash_state = "stalk"
                    self.state_timer = random.uniform(1.8, 2.9)
            self.pos += self.velocity * dt
        elif self.kind == "orbiter":
            tangent = pygame.Vector2(-direction.y * self.orbit_dir, direction.x * self.orbit_dir)
            radial_weight = 0.65 if dist > 185 else (-0.45 if dist < 115 else 0.12)
            combined = direction * radial_weight + tangent * 0.92
            if combined.length_squared() > 0:
                combined = combined.normalize()
            self.velocity = combined * self.base_speed
            self.pos += self.velocity * dt
        elif self.kind == "interceptor":
            # Leads slightly ahead of player's facing direction
            lead_pos = pygame.Vector2(target.pos) + target.facing * 68.0
            lead_vec = lead_pos - self.pos
            lead_dir = lead_vec.normalize() if lead_vec.length_squared() > 1e-4 else direction
            self.velocity = lead_dir * self.base_speed
            self.pos += self.velocity * dt
        else:
            wave = pygame.Vector2(
                math.cos(self.anim * 3.1 + self.phase),
                math.sin(self.anim * 3.1 + self.phase),
            ) * 28.0
            self.velocity = direction * self.base_speed + wave
            self.pos += self.velocity * dt

        half = self.size / 2
        self.pos.x = max(ARENA_RECT.left + half, min(ARENA_RECT.right - half, self.pos.x))
        self.pos.y = max(ARENA_RECT.top + half, min(ARENA_RECT.bottom - half, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface: pygame.Surface, glow: bool = True) -> None:
        cx, cy = self.rect.center
        half = self.size // 2

        if glow:
            halo_r = half + 9
            halo = pygame.Surface((halo_r * 2 + 2, halo_r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*self.color, 44), (halo_r + 1, halo_r + 1), halo_r)
            surface.blit(halo, (cx - halo_r - 1, cy - halo_r - 1))

        if self.kind == "dasher":
            # Telegraph ring while charging
            if self.dash_state == "charge":
                pulse = int(half + 10 + 5 * math.sin(self.anim * 28))
                pygame.draw.circle(surface, YELLOW, (cx, cy), pulse, 2)
            angle = math.atan2(self.dash_dir.y, self.dash_dir.x) if self.dash_state != "stalk" else self.anim * 2.5
            pts = [
                (cx + math.cos(angle + i * math.tau / 3) * (half + 3),
                 cy + math.sin(angle + i * math.tau / 3) * (half + 3))
                for i in range(3)
            ]
            pygame.draw.polygon(surface, self.color, pts)
            pygame.draw.polygon(surface, self.accent, pts, 2)
        elif self.kind == "orbiter":
            pygame.draw.circle(surface, self.accent, (cx, cy), half + 5, 1)
            pts = [
                (cx, cy - half),
                (cx + half, cy),
                (cx, cy + half),
                (cx - half, cy),
            ]
            pygame.draw.polygon(surface, self.color, pts)
            pygame.draw.polygon(surface, WHITE, pts, 2)
        elif self.kind == "interceptor":
            hex_pts = [
                (cx + math.cos(self.anim * 3 + i * math.tau / 6) * (half + 1),
                 cy + math.sin(self.anim * 3 + i * math.tau / 6) * (half + 1))
                for i in range(6)
            ]
            pygame.draw.polygon(surface, self.color, hex_pts)
            pygame.draw.polygon(surface, self.accent, hex_pts, 2)
        else:
            pygame.draw.circle(surface, self.accent, (cx, cy), half + 4, 2)
            pygame.draw.rect(surface, self.color, self.rect, border_radius=7)
            pygame.draw.line(surface, (255, 196, 220), (self.rect.left + 7, self.rect.top + 7),
                             (self.rect.right - 7, self.rect.bottom - 7), 2)
            pygame.draw.line(surface, (255, 196, 220), (self.rect.right - 7, self.rect.top + 7),
                             (self.rect.left + 7, self.rect.bottom - 7), 2)

        if self.stun_timer > 0.0:
            pygame.draw.circle(surface, WHITE, (cx, cy), half + 8, 1)


def choose_enemy_kind(level: int) -> str:
    """Weighted enemy selection scaled by current stage level."""
    if level <= 1:
        return "chaser"
    if level == 2:
        return random.choice(("chaser", "chaser", "orbiter"))
    if level == 3:
        return random.choice(("chaser", "orbiter", "dasher"))
    return random.choice(("chaser", "orbiter", "dasher", "interceptor"))


class EnemyProjectile:
    """Neon energy bolt fired by the boss drone."""

    def __init__(self, pos: tuple[float, float], velocity: pygame.Vector2, color: tuple[int, int, int] = MAGENTA):
        self.pos = pygame.Vector2(pos)
        self.velocity = velocity
        self.color = color
        self.radius = 6
        self.rect = pygame.Rect(int(pos[0]) - 6, int(pos[1]) - 6, 12, 12)
        self.alive = True

    def update(self, dt: float) -> None:
        self.pos += self.velocity * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if not ARENA_RECT.inflate(20, 20).collidepoint(self.pos.x, self.pos.y):
            self.alive = False

    def draw(self, surface: pygame.Surface, glow: bool = True) -> None:
        cx, cy = self.rect.center
        if glow:
            pygame.draw.circle(surface, (self.color[0] // 2, self.color[1] // 2, self.color[2] // 2), (cx, cy), 10)
        pygame.draw.circle(surface, self.color, (cx, cy), self.radius)
        pygame.draw.circle(surface, WHITE, (cx, cy), 3)


class BossEnemy:
    """Periodic Colosso boss with radial bursts and telegraphed charges."""

    def __init__(self, difficulty: int = 3):
        self.size = 66
        self.pos = pygame.Vector2(ARENA_RECT.centerx, ARENA_RECT.top + 72)
        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.max_hp = BOSS_HP_BASE + max(0, (difficulty - 3) // 2)
        self.hp = self.max_hp
        self.anim = 0.0
        self.fire_timer = 1.9
        self.hit_flash = 0.0
        self.speed = 92.0 + difficulty * 6.0
        self.alive = True

    def take_damage(self, amount: int = 1) -> bool:
        """Apply damage and return True if the boss is defeated."""
        self.hp = max(0, self.hp - amount)
        self.hit_flash = 0.22
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def update(self, target, dt: float) -> list[EnemyProjectile]:
        self.anim += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        spawned: list[EnemyProjectile] = []

        # Strafe horizontally in upper-mid arena while drifting softly toward player X
        target_x = max(ARENA_RECT.left + 80, min(ARENA_RECT.right - 80, target.pos.x + math.sin(self.anim * 1.4) * 140))
        target_y = ARENA_RECT.top + 88 + math.sin(self.anim * 1.1) * 44
        desired = pygame.Vector2(target_x, target_y) - self.pos
        if desired.length_squared() > 1:
            step = desired.normalize() * min(desired.length(), self.speed * dt)
            self.pos += step
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        self.fire_timer -= dt
        if self.fire_timer <= 0.0:
            self.fire_timer = 2.35
            count = 8
            offset = self.anim * 0.9
            for i in range(count):
                angle = offset + i * math.tau / count
                vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * 185.0
                spawned.append(EnemyProjectile((self.pos.x, self.pos.y), vel, MAGENTA))

        return spawned

    def draw(self, surface: pygame.Surface, glow: bool = True) -> None:
        cx, cy = self.rect.center
        half = self.size // 2
        core_color = WHITE if self.hit_flash > 0.0 else MAGENTA

        if glow:
            halo_r = half + 20
            halo = pygame.Surface((halo_r * 2, halo_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(halo, (255, 58, 178, 56), (halo_r, halo_r), halo_r)
            surface.blit(halo, (cx - halo_r, cy - halo_r))

        outer_pts = [
            (cx + math.cos(self.anim * 1.4 + i * math.tau / 8) * (half + 6),
             cy + math.sin(self.anim * 1.4 + i * math.tau / 8) * (half + 6))
            for i in range(8)
        ]
        pygame.draw.polygon(surface, (48, 12, 54), outer_pts)
        pygame.draw.polygon(surface, core_color, outer_pts, 3)

        inner_pts = [
            (cx + math.cos(-self.anim * 2.2 + i * math.tau / 4) * (half * 0.56),
             cy + math.sin(-self.anim * 2.2 + i * math.tau / 4) * (half * 0.56))
            for i in range(4)
        ]
        pygame.draw.polygon(surface, RED, inner_pts)
        pygame.draw.polygon(surface, YELLOW, inner_pts, 2)
        pygame.draw.circle(surface, WHITE, (cx, cy), 8)
