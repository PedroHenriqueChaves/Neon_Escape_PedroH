"""Player entity with delta-time movement, Dash, EMP pulse, Shield, and trail VFX."""

from __future__ import annotations

import math
import pygame

from settings import (
    ARENA_RECT,
    CYAN,
    CYAN_DIM,
    GREEN,
    MAGENTA,
    PLAYER_DASH_COOLDOWN,
    PLAYER_DASH_COST,
    PLAYER_DASH_DURATION,
    PLAYER_DASH_SPEED,
    PLAYER_EMP_COOLDOWN,
    PLAYER_EMP_COST,
    PLAYER_HIT_ENERGY_LOSS,
    PLAYER_INVULNERABLE_TIME,
    PLAYER_MAX_ENERGY,
    PLAYER_MAX_LIVES,
    PLAYER_SHIELD_DURATION,
    PLAYER_SIZE,
    PLAYER_SPEED,
    VIOLET,
    WHITE,
)


class Player:
    """Controlled escape craft with directional rotation and tactical abilities."""

    def __init__(self):
        self.pos = pygame.Vector2(ARENA_RECT.centerx, ARENA_RECT.centery)
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.facing = pygame.Vector2(0, -1)
        self.speed = PLAYER_SPEED

        self.lives = PLAYER_MAX_LIVES
        self.max_lives = PLAYER_MAX_LIVES
        self.energy = float(PLAYER_MAX_ENERGY)
        self.max_energy = float(PLAYER_MAX_ENERGY)
        self.score = 0

        self.invulnerable = 0.0
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.dash_dir = pygame.Vector2(0, -1)
        self.emp_cooldown = 0.0
        self.shield_timer = 0.0

        self.anim_time = 0.0
        self.trail: list[tuple[tuple[float, float], float, tuple[int, int, int]]] = []
        self.trail_accum = 0.0
        self.lives_lost = 0

    def reset(self) -> None:
        self.pos = pygame.Vector2(ARENA_RECT.centerx, ARENA_RECT.centery)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.facing = pygame.Vector2(0, -1)
        self.lives = PLAYER_MAX_LIVES
        self.energy = float(PLAYER_MAX_ENERGY)
        self.score = 0
        self.invulnerable = 0.0
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.emp_cooldown = 0.0
        self.shield_timer = 0.0
        self.trail.clear()
        self.trail_accum = 0.0
        self.lives_lost = 0

    def can_dash(self) -> bool:
        return self.dash_cooldown <= 0.0 and self.dash_timer <= 0.0 and self.energy >= PLAYER_DASH_COST

    def try_dash(self, move_dir: pygame.Vector2 | None = None) -> bool:
        if not self.can_dash():
            return False
        direction = move_dir if move_dir and move_dir.length_squared() > 0 else self.facing
        if direction.length_squared() == 0:
            direction = pygame.Vector2(0, -1)
        self.dash_dir = direction.normalize()
        self.facing = self.dash_dir
        self.dash_timer = PLAYER_DASH_DURATION
        self.dash_cooldown = PLAYER_DASH_COOLDOWN
        self.energy = max(0.0, self.energy - PLAYER_DASH_COST)
        self.invulnerable = max(self.invulnerable, PLAYER_DASH_DURATION + 0.06)
        return True

    def can_emp(self) -> bool:
        return self.emp_cooldown <= 0.0 and self.energy >= PLAYER_EMP_COST

    def try_emp(self) -> bool:
        if not self.can_emp():
            return False
        self.emp_cooldown = PLAYER_EMP_COOLDOWN
        self.energy = max(0.0, self.energy - PLAYER_EMP_COST)
        return True

    def activate_shield(self, duration: float = PLAYER_SHIELD_DURATION) -> None:
        self.shield_timer = max(self.shield_timer, duration)

    def recharge_cooldowns(self) -> None:
        self.dash_cooldown = 0.0
        self.emp_cooldown = 0.0

    def get_input_direction(self, keys) -> pygame.Vector2:
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
        vec = pygame.Vector2(dx, dy)
        if vec.length_squared() > 0:
            vec = vec.normalize()
        return vec

    def update(self, keys, dt: float) -> None:
        self.anim_time += dt
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.dash_cooldown = max(0.0, self.dash_cooldown - dt)
        self.emp_cooldown = max(0.0, self.emp_cooldown - dt)
        self.shield_timer = max(0.0, self.shield_timer - dt)

        move_dir = self.get_input_direction(keys)
        if self.dash_timer > 0.0:
            self.dash_timer = max(0.0, self.dash_timer - dt)
            velocity = self.dash_dir * PLAYER_DASH_SPEED
        else:
            velocity = move_dir * self.speed
            if move_dir.length_squared() > 0:
                self.facing = self.facing.lerp(move_dir, min(1.0, dt * 14.0))
                if self.facing.length_squared() > 0:
                    self.facing = self.facing.normalize()

        self.pos += velocity * dt
        half = PLAYER_SIZE / 2
        self.pos.x = max(ARENA_RECT.left + half, min(ARENA_RECT.right - half, self.pos.x))
        self.pos.y = max(ARENA_RECT.top + half, min(ARENA_RECT.bottom - half, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        # Smooth trail points
        self.trail_accum += dt
        interval = 0.014 if self.dash_timer > 0 else 0.032
        if self.trail_accum >= interval and (velocity.length_squared() > 100 or self.dash_timer > 0):
            self.trail_accum = 0.0
            trail_color = VIOLET if self.dash_timer > 0 else CYAN_DIM
            self.trail.append(((self.pos.x, self.pos.y), 0.24 if self.dash_timer > 0 else 0.16, trail_color))
        self.trail = [(p, t - dt, c) for (p, t, c) in self.trail if t - dt > 0]

    def hit(self) -> str:
        """Apply incoming damage.

        Returns:
            "blocked" if shield absorbed the hit,
            "damaged" if life/energy were reduced,
            "ignored" if currently invulnerable.
        """
        if self.invulnerable > 0.0:
            return "ignored"
        if self.shield_timer > 0.0:
            self.shield_timer = 0.0
            self.invulnerable = 0.9
            return "blocked"
        self.lives = max(0, self.lives - 1)
        self.lives_lost += 1
        self.energy = max(0.0, self.energy - PLAYER_HIT_ENERGY_LOSS)
        self.invulnerable = PLAYER_INVULNERABLE_TIME
        return "damaged"

    def draw(self, surface: pygame.Surface, glow: bool = True) -> None:
        # Draw trail first
        for (tx, ty), life, color in self.trail:
            ratio = min(1.0, life / 0.24)
            rad = max(2, int(11 * ratio))
            col = (int(color[0] * ratio), int(color[1] * ratio), int(color[2] * ratio))
            pygame.draw.circle(surface, col, (int(tx), int(ty)), rad)

        # Blink during post-hit invulnerability (not during active dash)
        if self.invulnerable > 0.0 and self.dash_timer <= 0.0 and int(self.invulnerable * 14) % 2 == 0:
            return

        cx, cy = self.rect.center
        pulse = 1.0 + 0.08 * math.sin(self.anim_time * 7.5)
        size = 18.0 * pulse

        # Outer glow aura
        if glow:
            glow_r = int(size + 11)
            glow_surf = pygame.Surface((glow_r * 2 + 4, glow_r * 2 + 4), pygame.SRCALPHA)
            base = VIOLET if self.dash_timer > 0 else CYAN
            pygame.draw.circle(glow_surf, (*base, 48), (glow_r + 2, glow_r + 2), glow_r)
            surface.blit(glow_surf, (cx - glow_r - 2, cy - glow_r - 2))

        # Active shield bubble
        if self.shield_timer > 0.0:
            shield_pulse = 27 + int(2.5 * math.sin(self.anim_time * 9.0))
            shield_col = GREEN if self.shield_timer > 2.5 else MAGENTA
            pygame.draw.circle(surface, shield_col, (cx, cy), shield_pulse, 2)

        # Ship polygon rotated along facing vector
        angle = math.atan2(self.facing.y, self.facing.x)
        local_pts = [
            (size * 1.15, 0.0),
            (-size * 0.82, size * 0.78),
            (-size * 0.42, 0.0),
            (-size * 0.82, -size * 0.78),
        ]
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        pts = [
            (cx + px * cos_a - py * sin_a, cy + px * sin_a + py * cos_a)
            for px, py in local_pts
        ]

        hull_color = VIOLET if self.dash_timer > 0 else CYAN
        pygame.draw.circle(surface, hull_color, (cx, cy), int(size + 5), 2)
        pygame.draw.polygon(surface, hull_color, pts)
        pygame.draw.polygon(surface, WHITE, pts, 2)
        pygame.draw.circle(surface, WHITE, (cx, cy), 4)
