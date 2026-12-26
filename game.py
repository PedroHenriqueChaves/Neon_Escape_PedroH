"""Main Game controller coordinating states, entities, physics, VFX, audio, and persistence."""

from __future__ import annotations

import math
import random
import pygame

from achievements import evaluate_achievements
from audio import AudioManager
from collectible import Collectible
from enemy import BossEnemy, Enemy, EnemyProjectile, choose_enemy_kind
from particles import ParticleSystem
from player import Player
from settings import (
    ARENA_RECT,
    BG,
    BG_DEEP,
    BONUS_SCORE,
    BOSS_SCORE_REWARD,
    BOSS_SPAWN_TIME,
    COMBO_WINDOW,
    CYAN,
    ENERGY_SCORE,
    ENERGY_VALUE,
    GOAL_SCORE,
    GREEN,
    GRID,
    GRID_BRIGHT,
    HEIGHT,
    HUD_HEIGHT,
    INITIAL_ENEMIES,
    LEVEL_INTERVAL,
    MAGENTA,
    MAX_COLLECTIBLES,
    MAX_COMBO,
    MAX_ENEMIES,
    MAX_LEVEL,
    OVERCHARGE_ENERGY,
    OVERCHARGE_SCORE,
    PLAYER_EMP_RADIUS,
    QUALITY_PRESETS,
    RED,
    ROUND_TIME,
    SHIELD_SCORE,
    VIOLET,
    WHITE,
    WIDTH,
    YELLOW,
)
from storage import SaveManager
from ui import UI


class Game:
    """State machine and simulation coordinator for Neon Escape 2.0."""

    MENU = "menu"
    INSTRUCTIONS = "instructions"
    SETTINGS = "settings"
    ACHIEVEMENTS = "achievements"
    STATS = "stats"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    VICTORY = "victory"

    MENU_ITEMS = [
        ("INICIAR PARTIDA", "ENTER"),
        ("INSTRUCOES", "I"),
        ("CONFIGURACOES", "S"),
        ("CONQUISTAS", "A"),
        ("ESTATISTICAS", "E"),
        ("SAIR", "ESC"),
    ]

    def __init__(self, save_path: str | None = None, enable_audio: bool = True):
        self.save_manager = SaveManager(filepath=save_path) if save_path else SaveManager()
        s = self.save_manager.settings

        self.audio = AudioManager(volume=s["volume"], muted=s["muted"]) if enable_audio else AudioManager(0.0, True)
        self.ui = UI()
        self.player = Player()

        preset = QUALITY_PRESETS[s["quality"]]
        self.particles = ParticleSystem(max_particles=preset["max_particles"], glow=preset["glow"])

        self.state = self.MENU
        self.previous_state = self.MENU
        self.should_quit = False

        # Menu / Settings cursor
        self.menu_index = 0
        self.settings_index = 0
        self.reset_confirm = False

        # Simulation state
        self.enemies: list[Enemy] = []
        self.projectiles: list[EnemyProjectile] = []
        self.collectibles: list[Collectible] = []
        self.boss: BossEnemy | None = None
        self.boss_spawned = False

        self.level = 1
        self.elapsed = 0.0
        self.bg_time = 0.0
        self.spawn_timer = 0.0
        self.collect_timer = 0.0

        self.combo = 1
        self.max_combo = 1
        self.combo_timer = 0.0

        # Match telemetry
        self.run_collectibles = 0
        self.run_dash_uses = 0
        self.run_emp_uses = 0
        self.run_enemies_neutralized = 0
        self.run_bosses_defeated = 0
        self.run_reason = ""
        self.run_is_new_record = False
        self.run_unlocked: list = []

        # Screen juice & transitions
        self.shake_timer = 0.0
        self.shake_magnitude = 0.0
        self.flash_color: tuple[int, int, int] = RED
        self.flash_alpha = 0.0
        self.toasts: list[dict] = []

        # Pre-generated starfield for deterministic parallax layer
        rng = random.Random(42)
        self.stars = [
            (rng.uniform(0, WIDTH), rng.uniform(HUD_HEIGHT, HEIGHT), rng.uniform(14, 46), rng.choice((1, 1, 2)))
            for _ in range(84)
        ]

    @property
    def quality_preset(self) -> dict:
        return QUALITY_PRESETS[self.save_manager.settings["quality"]]

    def apply_settings(self) -> None:
        s = self.save_manager.settings
        preset = self.quality_preset
        self.particles.configure(preset["max_particles"], preset["glow"])
        self.audio.set_volume(s["volume"])
        self.audio.set_muted(s["muted"])
        self.save_manager.save()

    def start(self) -> None:
        self.player.reset()
        self.particles.clear()
        self.level = 1
        self.elapsed = 0.0
        self.spawn_timer = 0.0
        self.collect_timer = 0.0
        self.combo = 1
        self.max_combo = 1
        self.combo_timer = 0.0

        self.run_collectibles = 0
        self.run_dash_uses = 0
        self.run_emp_uses = 0
        self.run_enemies_neutralized = 0
        self.run_bosses_defeated = 0
        self.run_reason = ""
        self.run_is_new_record = False
        self.run_unlocked = []

        self.boss = None
        self.boss_spawned = False
        self.projectiles.clear()
        self.enemies = [
            Enemy(difficulty=1, kind="chaser", avoid_pos=self.player.pos)
            for _ in range(INITIAL_ENEMIES)
        ]
        self.collectibles = [
            Collectible(kind="energy"),
            Collectible(kind="energy"),
            Collectible(kind="bonus"),
            Collectible(kind="shield"),
        ]

        self.shake_timer = 0.0
        self.flash_alpha = 0.0
        self.state = self.PLAYING
        self.audio.play("ui_confirm")

    def _trigger_shake(self, magnitude: float = 6.0, duration: float = 0.18) -> None:
        if self.save_manager.settings.get("reduce_shake", False):
            return
        self.shake_magnitude = max(self.shake_magnitude, magnitude)
        self.shake_timer = max(self.shake_timer, duration)

    def _trigger_flash(self, color: tuple[int, int, int], alpha: float = 95.0) -> None:
        if self.save_manager.settings.get("reduce_flash", False):
            return
        self.flash_color = color
        self.flash_alpha = max(self.flash_alpha, alpha)

    def _queue_toasts(self, achievements: list) -> None:
        for ach in achievements:
            self.toasts.append({
                "title": ach.title,
                "subtitle": ach.description,
                "color": ach.color,
                "timer": 0.0,
                "duration": 3.4,
            })
            self.audio.play("achievement")

    def _activate_emp(self) -> None:
        if not self.player.try_emp():
            return
        self.run_emp_uses += 1
        self.audio.play("emp")
        self._trigger_shake(8.0, 0.24)
        self._trigger_flash(VIOLET, 65.0)
        self.particles.ring(self.player.pos, VIOLET, max_radius=PLAYER_EMP_RADIUS, duration=0.45, width=5)
        self.particles.burst(self.player.pos, VIOLET, amount=24, speed_range=(90, 290))
        self.particles.float_text((self.player.pos.x, self.player.pos.y - 26), "PULSO EMP!", VIOLET)

        surviving: list[Enemy] = []
        for enemy in self.enemies:
            dist = enemy.pos.distance_to(self.player.pos)
            if dist <= PLAYER_EMP_RADIUS:
                self.run_enemies_neutralized += 1
                self.player.score += 60 * self.combo
                self.particles.burst(enemy.pos, enemy.color, amount=14)
                self.particles.float_text(enemy.pos, f"+{60 * self.combo}", YELLOW)
            else:
                if dist <= PLAYER_EMP_RADIUS * 1.45:
                    enemy.knockback(self.player.pos, force=260.0, stun=0.8)
                surviving.append(enemy)
        self.enemies = surviving

        # EMP also clears nearby projectiles and damages the boss
        self.projectiles = [
            p for p in self.projectiles if p.pos.distance_to(self.player.pos) > PLAYER_EMP_RADIUS
        ]
        if self.boss is not None and self.boss.alive:
            if self.boss.pos.distance_to(self.player.pos) <= PLAYER_EMP_RADIUS + 42:
                defeated = self.boss.take_damage(1)
                self.particles.burst(self.boss.pos, YELLOW, amount=20)
                if defeated:
                    self._handle_boss_defeated()
                else:
                    self.audio.play("boss_hit")

    def _handle_boss_defeated(self) -> None:
        if self.boss is None:
            return
        bpos = (self.boss.pos.x, self.boss.pos.y)
        self.boss.alive = False
        self.boss = None
        self.projectiles.clear()
        self.run_bosses_defeated += 1
        self.player.score += BOSS_SCORE_REWARD
        self.player.energy = min(self.player.max_energy, self.player.energy + 35)
        self.particles.ring(bpos, YELLOW, max_radius=170, duration=0.65, width=6)
        self.particles.burst(bpos, MAGENTA, amount=42, speed_range=(90, 320))
        self.particles.float_text(bpos, f"CHEFE +{BOSS_SCORE_REWARD}!", YELLOW, duration=1.4)
        self._trigger_shake(11.0, 0.35)
        self._trigger_flash(YELLOW, 85.0)
        self.audio.play("boss_defeat")

        # Reward extra shield core
        self.collectibles.append(Collectible(kind="shield", pos=bpos))

    def _finish_run(self, won: bool, reason: str) -> None:
        self.run_reason = reason
        self.state = self.VICTORY if won else self.GAME_OVER
        self.audio.play("victory" if won else "game_over")

        ctx = {
            "won": won,
            "reason": reason,
            "score": self.player.score,
            "max_combo": self.max_combo,
            "dash_uses": self.run_dash_uses,
            "enemies_neutralized": self.run_enemies_neutralized,
            "bosses_defeated": self.run_bosses_defeated,
            "lives_lost": self.player.lives_lost,
            "run_finished": True,
        }
        self.run_is_new_record = self.save_manager.record_run(
            won=won,
            score=self.player.score,
            elapsed=self.elapsed,
            level=self.level,
            max_combo=self.max_combo,
            collectibles=self.run_collectibles,
            dash_uses=self.run_dash_uses,
            emp_uses=self.run_emp_uses,
            enemies_neutralized=self.run_enemies_neutralized,
            bosses_defeated=self.run_bosses_defeated,
            reason=reason,
        )
        unlocked = evaluate_achievements(self.save_manager, ctx)
        if unlocked:
            self.save_manager.save()
            self.run_unlocked = unlocked
            self._queue_toasts(unlocked)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        key = event.key

        if self.state == self.MENU:
            if key in (pygame.K_UP, pygame.K_w):
                self.menu_index = (self.menu_index - 1) % len(self.MENU_ITEMS)
                self.audio.play("ui_move")
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_index = (self.menu_index + 1) % len(self.MENU_ITEMS)
                self.audio.play("ui_move")
            elif key == pygame.K_RETURN:
                self._activate_menu_item(self.menu_index)
            elif key == pygame.K_i:
                self.state = self.INSTRUCTIONS
                self.audio.play("ui_confirm")
            elif key == pygame.K_a:
                self.state = self.ACHIEVEMENTS
                self.audio.play("ui_confirm")
            elif key == pygame.K_e:
                self.state = self.STATS
                self.audio.play("ui_confirm")
            elif key == pygame.K_ESCAPE:
                self.should_quit = True

        elif self.state == self.INSTRUCTIONS:
            if key == pygame.K_ESCAPE:
                self.state = self.MENU
                self.audio.play("ui_move")
            elif key == pygame.K_RETURN:
                self.start()

        elif self.state == self.ACHIEVEMENTS:
            if key == pygame.K_ESCAPE:
                self.state = self.MENU
                self.audio.play("ui_move")

        elif self.state == self.STATS:
            if key == pygame.K_ESCAPE:
                self.state = self.MENU
                self.audio.play("ui_move")

        elif self.state == self.SETTINGS:
            self._handle_settings_key(key)

        elif self.state == self.PLAYING:
            if key == pygame.K_ESCAPE:
                self.state = self.PAUSED
                self.audio.play("ui_move")
            elif key in (pygame.K_SPACE, pygame.K_LSHIFT, pygame.K_RSHIFT):
                keys = pygame.key.get_pressed()
                move_dir = self.player.get_input_direction(keys)
                if self.player.try_dash(move_dir):
                    self.run_dash_uses += 1
                    self.audio.play("dash")
                    self.particles.burst(self.player.pos, CYAN, amount=12, speed_range=(60, 170))
                    self.particles.ring(self.player.pos, CYAN, max_radius=46, duration=0.22, width=2)
            elif key in (pygame.K_e, pygame.K_q):
                self._activate_emp()

        elif self.state == self.PAUSED:
            if key == pygame.K_ESCAPE:
                self.state = self.PLAYING
                self.audio.play("ui_move")
            elif key == pygame.K_r:
                self.start()
            elif key == pygame.K_s:
                self.previous_state = self.PAUSED
                self.settings_index = 0
                self.reset_confirm = False
                self.state = self.SETTINGS
                self.audio.play("ui_move")
            elif key == pygame.K_m:
                self.state = self.MENU
                self.audio.play("ui_move")

        elif self.state in (self.GAME_OVER, self.VICTORY):
            if key == pygame.K_RETURN:
                self.start()
            elif key == pygame.K_ESCAPE:
                self.state = self.MENU
                self.audio.play("ui_move")

    def _activate_menu_item(self, index: int) -> None:
        if index == 0:
            self.start()
        elif index == 1:
            self.state = self.INSTRUCTIONS
            self.audio.play("ui_confirm")
        elif index == 2:
            self.previous_state = self.MENU
            self.settings_index = 0
            self.reset_confirm = False
            self.state = self.SETTINGS
            self.audio.play("ui_confirm")
        elif index == 3:
            self.state = self.ACHIEVEMENTS
            self.audio.play("ui_confirm")
        elif index == 4:
            self.state = self.STATS
            self.audio.play("ui_confirm")
        elif index == 5:
            self.should_quit = True

    def _handle_settings_key(self, key: int) -> None:
        s = self.save_manager.settings
        if key == pygame.K_ESCAPE:
            self.reset_confirm = False
            self.state = self.previous_state
            self.audio.play("ui_move")
            return
        if key in (pygame.K_UP, pygame.K_w):
            self.settings_index = (self.settings_index - 1) % 6
            self.reset_confirm = False
            self.audio.play("ui_move")
            return
        if key in (pygame.K_DOWN, pygame.K_s):
            self.settings_index = (self.settings_index + 1) % 6
            self.reset_confirm = False
            self.audio.play("ui_move")
            return

        if self.settings_index == 0 and key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
            delta = 0.1 if key in (pygame.K_RIGHT, pygame.K_d) else -0.1
            s["volume"] = round(max(0.0, min(1.0, s["volume"] + delta)), 1)
            self.apply_settings()
            self.audio.play("ui_move")
        elif self.settings_index == 1 and key in (pygame.K_RETURN, pygame.K_LEFT, pygame.K_RIGHT):
            s["muted"] = not s["muted"]
            self.apply_settings()
            self.audio.play("ui_confirm")
        elif self.settings_index == 2 and key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_a, pygame.K_d):
            order = ["low", "medium", "high"]
            idx = order.index(s["quality"])
            step = -1 if key in (pygame.K_LEFT, pygame.K_a) else 1
            s["quality"] = order[(idx + step) % len(order)]
            self.apply_settings()
            self.audio.play("ui_move")
        elif self.settings_index == 3 and key in (pygame.K_RETURN, pygame.K_LEFT, pygame.K_RIGHT):
            s["reduce_flash"] = not s["reduce_flash"]
            self.apply_settings()
            self.audio.play("ui_confirm")
        elif self.settings_index == 4 and key in (pygame.K_RETURN, pygame.K_LEFT, pygame.K_RIGHT):
            s["reduce_shake"] = not s["reduce_shake"]
            self.apply_settings()
            self.audio.play("ui_confirm")
        elif self.settings_index == 5 and key == pygame.K_RETURN:
            if not self.reset_confirm:
                self.reset_confirm = True
                self.audio.play("ui_move")
            else:
                self.save_manager.reset_progress()
                self.reset_confirm = False
                self.audio.play("ui_confirm")

    def update(self, dt: float) -> None:
        self.bg_time += dt

        # Update toasts across all states
        for toast in self.toasts:
            toast["timer"] += dt
        self.toasts = [t for t in self.toasts if t["timer"] < t["duration"]]

        if self.flash_alpha > 0.0:
            self.flash_alpha = max(0.0, self.flash_alpha - 240.0 * dt)
        if self.shake_timer > 0.0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
            if self.shake_timer <= 0.0:
                self.shake_magnitude = 0.0

        if self.state != self.PLAYING:
            return

        self.elapsed += dt
        if self.combo_timer > 0.0:
            self.combo_timer = max(0.0, self.combo_timer - dt)
            if self.combo_timer <= 0.0:
                self.combo = 1

        keys = pygame.key.get_pressed()
        self.player.update(keys, dt)

        # Stage progression
        new_level = min(MAX_LEVEL, 1 + int(self.elapsed // LEVEL_INTERVAL))
        if new_level != self.level:
            self.level = new_level
            self.particles.ring(self.player.pos, YELLOW, max_radius=130, duration=0.45, width=4)
            self.particles.burst(self.player.pos, YELLOW, amount=24)
            self.particles.float_text((self.player.pos.x, self.player.pos.y - 30), f"FASE {self.level}!", YELLOW, 1.1)
            self._trigger_flash(YELLOW, 40.0)
            self.audio.play("level_up")

        # Boss encounter spawn
        if not self.boss_spawned and self.elapsed >= BOSS_SPAWN_TIME:
            self.boss_spawned = True
            self.boss = BossEnemy(difficulty=max(3, self.level))
            self.particles.ring(self.boss.pos, MAGENTA, max_radius=160, duration=0.55, width=5)
            self.particles.float_text((WIDTH // 2, ARENA_RECT.top + 52), "ALERTA: DRONE COLOSSO!", MAGENTA, 1.6)
            self.audio.play("boss_warning")

        # Update enemies & check player collisions
        for enemy in self.enemies:
            enemy.update(self.player, dt)
            if enemy.rect.colliderect(self.player.rect):
                outcome = self.player.hit()
                if outcome == "blocked":
                    enemy.knockback(self.player.pos, force=320.0, stun=0.7)
                    self.particles.ring(self.player.pos, CYAN, max_radius=62, duration=0.28, width=3)
                    self.particles.float_text(self.player.pos, "BLOQUEADO!", CYAN)
                    self._trigger_shake(4.0, 0.14)
                    self.audio.play("shield_block")
                elif outcome == "damaged":
                    enemy.knockback(self.player.pos, force=340.0, stun=0.8)
                    self.combo = 1
                    self.combo_timer = 0.0
                    self.particles.burst(self.player.pos, MAGENTA, amount=22)
                    self.particles.ring(self.player.pos, RED, max_radius=75, duration=0.32, width=4)
                    self._trigger_shake(9.0, 0.28)
                    self._trigger_flash(RED, 110.0)
                    self.audio.play("hit")

        # Update boss & projectiles
        if self.boss is not None and self.boss.alive:
            new_projectiles = self.boss.update(self.player, dt)
            self.projectiles.extend(new_projectiles)
            if self.boss.rect.colliderect(self.player.rect):
                outcome = self.player.hit()
                if outcome == "blocked":
                    defeated = self.boss.take_damage(1)
                    self.particles.ring(self.player.pos, CYAN, max_radius=72, duration=0.3, width=4)
                    self.audio.play("shield_block")
                    if defeated:
                        self._handle_boss_defeated()
                elif outcome == "damaged":
                    self.combo = 1
                    self.combo_timer = 0.0
                    self.particles.burst(self.player.pos, MAGENTA, amount=24)
                    self._trigger_shake(10.0, 0.30)
                    self._trigger_flash(RED, 120.0)
                    self.audio.play("hit")

        for proj in self.projectiles:
            proj.update(dt)
            if proj.alive and proj.rect.colliderect(self.player.rect):
                proj.alive = False
                outcome = self.player.hit()
                if outcome == "blocked":
                    self.particles.ring(self.player.pos, CYAN, max_radius=46, duration=0.22, width=2)
                    self.audio.play("shield_block")
                elif outcome == "damaged":
                    self.combo = 1
                    self.combo_timer = 0.0
                    self.particles.burst(proj.pos, MAGENTA, amount=14)
                    self._trigger_shake(7.0, 0.22)
                    self._trigger_flash(RED, 90.0)
                    self.audio.play("hit")
        self.projectiles = [p for p in self.projectiles if p.alive]

        # Collectibles
        for item in self.collectibles:
            item.update(dt)
            if item.rect.colliderect(self.player.rect):
                self._collect_item(item)

        # Spawning enemies fairly
        self.spawn_timer += dt
        spawn_interval = max(1.15, 4.1 - self.level * 0.34)
        enemy_cap = min(MAX_ENEMIES, 3 + self.level)
        if self.spawn_timer >= spawn_interval and len(self.enemies) < enemy_cap:
            self.spawn_timer = 0.0
            kind = choose_enemy_kind(self.level)
            self.enemies.append(Enemy(difficulty=self.level, kind=kind, avoid_pos=self.player.pos))

        # Replenish collectibles
        self.collect_timer += dt
        if self.collect_timer >= 6.5:
            self.collect_timer = 0.0
            if len(self.collectibles) < MAX_COLLECTIBLES:
                self.collectibles.append(Collectible())

        self.particles.update(dt)

        # Check end conditions
        if self.player.score >= GOAL_SCORE:
            self._finish_run(won=True, reason="PONTOS")
        elif self.elapsed >= ROUND_TIME:
            self._finish_run(won=True, reason="TEMPO")
        elif self.player.lives <= 0:
            self._finish_run(won=False, reason="VIDAS")
        elif self.player.energy <= 0.0:
            self._finish_run(won=False, reason="ENERGIA")

    def _collect_item(self, item: Collectible) -> None:
        self.run_collectibles += 1
        self.combo = min(MAX_COMBO, self.combo + 1)
        self.max_combo = max(self.max_combo, self.combo)
        self.combo_timer = COMBO_WINDOW

        pos = item.rect.center
        if item.kind == "energy":
            gained = ENERGY_SCORE * self.combo
            self.player.energy = min(self.player.max_energy, self.player.energy + ENERGY_VALUE)
            self.player.score += gained
            self.particles.burst(pos, GREEN, amount=14)
            self.particles.float_text(pos, f"+{gained}", GREEN)
            self.audio.play("collect_energy")
        elif item.kind == "bonus":
            gained = BONUS_SCORE * self.combo
            self.player.score += gained
            self.particles.burst(pos, YELLOW, amount=18)
            self.particles.ring(pos, YELLOW, max_radius=46, duration=0.28, width=2)
            self.particles.float_text(pos, f"+{gained}", YELLOW)
            self.audio.play("collect_bonus")
        elif item.kind == "shield":
            gained = SHIELD_SCORE * self.combo
            self.player.activate_shield()
            self.player.score += gained
            self.particles.burst(pos, CYAN, amount=18)
            self.particles.ring(pos, CYAN, max_radius=56, duration=0.32, width=3)
            self.particles.float_text(pos, "ESCUDO!", CYAN)
            self.audio.play("collect_shield")
        else:
            gained = OVERCHARGE_SCORE * self.combo
            self.player.recharge_cooldowns()
            self.player.energy = min(self.player.max_energy, self.player.energy + OVERCHARGE_ENERGY)
            self.player.score += gained
            self.particles.burst(pos, VIOLET, amount=20)
            self.particles.ring(pos, VIOLET, max_radius=62, duration=0.34, width=3)
            self.particles.float_text(pos, "SOBRECARGA!", VIOLET)
            self.audio.play("collect_overcharge")

        # Relocate with random chance to shift item kind
        roll = random.random()
        if roll < 0.46:
            next_kind = "energy"
        elif roll < 0.76:
            next_kind = "bonus"
        elif roll < 0.89:
            next_kind = "shield"
        else:
            next_kind = "overcharge"
        item.kind = next_kind
        item.color = Collectible(kind=next_kind).color
        item.relocate()

    def draw_background(self, surface: pygame.Surface) -> None:
        surface.fill(BG)
        preset = self.quality_preset
        t = self.bg_time if self.state != self.PLAYING else self.elapsed
        speed_factor = 1.0 + self.level * 0.25

        # Layer 1: parallax starfield / distant lights
        star_limit = preset["stars"]
        for sx, sy, spd, rad in self.stars[:star_limit]:
            x = int((sx - t * spd * 0.55) % WIDTH)
            col = (44, 78, 128) if rad == 1 else (70, 130, 178)
            pygame.draw.circle(surface, col, (x, int(sy)), rad)

        # Layer 2: distant skyline silhouette
        building_count = preset["buildings"]
        scroll_far = int(t * 14 * speed_factor) % 90
        for i in range(-1, building_count):
            bx = i * 90 - scroll_far
            bh = 95 + (abs(i * 37) % 95)
            pygame.draw.rect(surface, BG_DEEP, (bx, HUD_HEIGHT + 16, 72, bh))
            pygame.draw.rect(surface, (14, 24, 52), (bx, HUD_HEIGHT + 16, 72, bh), 1)
            for wy in range(HUD_HEIGHT + 30, HUD_HEIGHT + 16 + bh - 12, 20):
                if (i + wy) % 3 != 0:
                    pygame.draw.rect(surface, (20, 78, 108), (bx + 12, wy, 8, 5))
                    pygame.draw.rect(surface, (20, 78, 108), (bx + 32, wy, 8, 5))

        # Layer 3: neon grid floor with subtle pulse
        offset_x = int(t * (22 + self.level * 5)) % 56
        for x in range(ARENA_RECT.left - 56, ARENA_RECT.right + 56, 56):
            lx = x - offset_x
            if ARENA_RECT.left <= lx <= ARENA_RECT.right:
                pygame.draw.line(surface, GRID, (lx, ARENA_RECT.top), (lx, ARENA_RECT.bottom), 1)
        for y in range(ARENA_RECT.top, ARENA_RECT.bottom, 48):
            pygame.draw.line(surface, GRID, (ARENA_RECT.left, y), (ARENA_RECT.right, y), 1)

        # Arena neon border
        border_col = GRID_BRIGHT if self.state == self.MENU else (CYAN if self.boss is None else MAGENTA)
        pygame.draw.rect(surface, border_col, ARENA_RECT, 2, border_radius=6)

    def draw(self, surface: pygame.Surface) -> None:
        glow = self.quality_preset["glow"]
        canvas = pygame.Surface((WIDTH, HEIGHT)) if self.shake_timer > 0.0 else surface
        self.draw_background(canvas)

        if self.state == self.MENU:
            self.ui.menu(
                canvas,
                self.bg_time,
                self.menu_index,
                self.MENU_ITEMS,
                self.save_manager.records["high_score"],
                len(self.save_manager.achievements),
            )
        elif self.state == self.INSTRUCTIONS:
            self.ui.instructions(canvas)
        elif self.state == self.SETTINGS:
            self.ui.settings_screen(canvas, self.save_manager.settings, self.settings_index, self.reset_confirm)
        elif self.state == self.ACHIEVEMENTS:
            self.ui.achievements_screen(canvas, self.save_manager.achievements)
        elif self.state == self.STATS:
            self.ui.stats_screen(canvas, self.save_manager)
        else:
            for item in self.collectibles:
                item.draw(canvas, glow=glow)
            for proj in self.projectiles:
                proj.draw(canvas, glow=glow)
            for enemy in self.enemies:
                enemy.draw(canvas, glow=glow)
            if self.boss is not None and self.boss.alive:
                self.boss.draw(canvas, glow=glow)

            self.player.draw(canvas, glow=glow)
            self.particles.draw(canvas)

            self.ui.hud(
                canvas,
                self.player,
                self.level,
                ROUND_TIME - self.elapsed,
                self.combo,
                self.combo_timer,
                COMBO_WINDOW,
                boss=self.boss,
            )

            if self.state == self.PAUSED:
                self.ui.pause_overlay(canvas, self.player.score, self.level)
            elif self.state in (self.GAME_OVER, self.VICTORY):
                self.ui.end_screen(
                    canvas,
                    won=self.state == self.VICTORY,
                    reason=self.run_reason,
                    score=self.player.score,
                    high_score=self.save_manager.records["high_score"],
                    is_new_record=self.run_is_new_record,
                    elapsed=self.elapsed,
                    level=self.level,
                    max_combo=self.max_combo,
                    enemies_neutralized=self.run_enemies_neutralized,
                    bosses_defeated=self.run_bosses_defeated,
                    unlocked_now=self.run_unlocked,
                )

        # Screen flash overlay
        if self.flash_alpha > 1.0:
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash.fill((*self.flash_color, int(min(180, self.flash_alpha))))
            canvas.blit(flash, (0, 0))

        # Apply screen shake offset if active
        if canvas is not surface:
            ox = random.randint(-int(self.shake_magnitude), int(self.shake_magnitude))
            oy = random.randint(-int(self.shake_magnitude), int(self.shake_magnitude))
            surface.fill(BG_DEEP)
            surface.blit(canvas, (ox, oy))

        # Achievement toast notification
        if self.toasts:
            active = self.toasts[0]
            progress = active["timer"] / active["duration"]
            self.ui.toast(surface, active["title"], active["subtitle"], active["color"], progress)
