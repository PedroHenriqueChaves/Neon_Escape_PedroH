"""Captures real screenshots and gameplay GIF frames directly from the Neon Escape 2.0 engine."""

from __future__ import annotations

import math
import os
import random
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pygame

from collectible import Collectible
from enemy import BossEnemy, Enemy, EnemyProjectile
from game import Game
from settings import ARENA_RECT, CYAN, GREEN, HEIGHT, MAGENTA, ORANGE, VIOLET, WIDTH, YELLOW

SHOT_DIR = os.path.join(ROOT, "docs", "assets", "screenshots")
FRAME_DIR = os.path.join(ROOT, "docs", "assets", "gifs", "_frames")
os.makedirs(SHOT_DIR, exist_ok=True)
os.makedirs(FRAME_DIR, exist_ok=True)


def save_shot(surface: pygame.Surface, filename: str) -> None:
    path = os.path.join(SHOT_DIR, filename)
    pygame.image.save(surface, path)
    print(f"Saved {filename}")


def seed_realistic_history(game: Game) -> None:
    mgr = game.save_manager
    mgr.data["records"] = {
        "high_score": 1840,
        "best_time": 75.0,
        "best_combo": 5,
        "best_level": 6,
    }
    mgr.data["stats"] = {
        "total_games": 14,
        "total_wins": 8,
        "total_losses": 6,
        "total_score": 16420,
        "total_collectibles": 132,
        "total_dash_uses": 74,
        "total_emp_uses": 21,
        "total_enemies_neutralized": 48,
        "total_bosses_defeated": 4,
        "total_play_time": 786.4,
    }
    for ach_id in ("first_flight", "score_500", "score_1500", "combo_x4", "dash_master", "emp_blast", "boss_slayer", "veteran"):
        mgr.unlock_achievement(ach_id)
    mgr.data["recent_runs"] = [
        {"date": "26/12 13:20", "result": "VITORIA", "reason": "PONTOS", "score": 1840, "time": 62.4, "level": 5, "combo": 5},
        {"date": "26/12 12:58", "result": "VITORIA", "reason": "TEMPO", "score": 1420, "time": 75.0, "level": 6, "combo": 4},
        {"date": "26/12 12:41", "result": "DERROTA", "reason": "VIDAS", "score": 910, "time": 44.2, "level": 3, "combo": 3},
        {"date": "26/12 12:15", "result": "VITORIA", "reason": "PONTOS", "score": 1560, "time": 58.7, "level": 4, "combo": 4},
        {"date": "26/12 11:50", "result": "DERROTA", "reason": "ENERGIA", "score": 680, "time": 31.8, "level": 3, "combo": 2},
    ]


def place_enemy(kind: str, x: float, y: float, level: int = 3) -> Enemy:
    e = Enemy(difficulty=level, kind=kind)
    e.pos = pygame.Vector2(x, y)
    e.rect.center = (int(x), int(y))
    return e


def main() -> None:
    random.seed(2026)
    pygame.init()
    screen = pygame.Surface((WIDTH, HEIGHT))

    with tempfile.TemporaryDirectory() as tmp:
        save_path = os.path.join(tmp, "save_data.json")
        game = Game(save_path=save_path, enable_audio=False)
        seed_realistic_history(game)

        # 01 - Menu principal
        game.state = Game.MENU
        game.bg_time = 2.4
        game.menu_index = 0
        game.draw(screen)
        save_shot(screen, "01_menu_principal.png")

        # 02 - Instrucoes
        game.state = Game.INSTRUCTIONS
        game.draw(screen)
        save_shot(screen, "02_instrucoes.png")

        # 03 - Gameplay geral
        game.start()
        game.elapsed = 18.0
        game.level = 2
        game.player.score = 420
        game.player.energy = 86.0
        game.combo = 2
        game.combo_timer = 3.2
        game.player.pos = pygame.Vector2(470, 380)
        game.player.facing = pygame.Vector2(1, -0.35).normalize()
        game.player.rect.center = (470, 380)
        game.enemies = [
            place_enemy("chaser", 220, 220, 2),
            place_enemy("chaser", 760, 210, 2),
            place_enemy("orbiter", 740, 490, 2),
            place_enemy("dasher", 210, 500, 3),
        ]
        game.collectibles = [
            Collectible("energy", (590, 310)),
            Collectible("bonus", (340, 420)),
            Collectible("shield", (650, 470)),
            Collectible("overcharge", (410, 200)),
        ]
        game.draw(screen)
        save_shot(screen, "03_gameplay_geral.png")

        # 04 - Jogador em movimento (com rastro e dash)
        game.player.trail = [
            ((300, 400), 0.14, (22, 118, 148)),
            ((345, 384), 0.18, (22, 118, 148)),
            ((392, 368), 0.21, VIOLET),
            ((438, 352), 0.23, VIOLET),
        ]
        game.player.pos = pygame.Vector2(490, 336)
        game.player.rect.center = (490, 336)
        game.player.facing = pygame.Vector2(0.95, -0.31).normalize()
        game.player.dash_timer = 0.08
        game.player.dash_cooldown = 1.15
        game.particles.burst((420, 360), CYAN, 18)
        game.particles.ring((440, 352), CYAN, 58, 0.3, 3)
        game.draw(screen)
        save_shot(screen, "04_jogador_movimento.png")
        game.player.dash_timer = 0.0
        game.particles.clear()

        # 05 - Inimigos em perseguicao
        game.elapsed = 34.0
        game.level = 4
        game.player.score = 780
        game.player.pos = pygame.Vector2(500, 360)
        game.player.rect.center = (500, 360)
        d1 = place_enemy("dasher", 340, 280, 4)
        d1.dash_state = "charge"
        d1.dash_dir = pygame.Vector2(160, 80).normalize()
        game.enemies = [
            place_enemy("chaser", 390, 460, 4),
            place_enemy("orbiter", 645, 355, 4),
            place_enemy("interceptor", 620, 225, 4),
            d1,
            place_enemy("chaser", 250, 410, 4),
        ]
        game.draw(screen)
        save_shot(screen, "05_inimigos_perseguicao.png")

        # 06 - Coleta de energia
        game.particles.clear()
        game.particles.burst((545, 330), GREEN, 24)
        game.particles.ring((545, 330), GREEN, 64, 0.32, 3)
        game.particles.float_text((545, 302), "+300", GREEN)
        game.combo = 3
        game.combo_timer = 3.8
        game.player.score = 1080
        game.player.energy = 94.0
        game.draw(screen)
        save_shot(screen, "06_coleta_energia.png")

        # 07 - Sistema de pontuacao e combo alto
        game.particles.clear()
        game.combo = 5
        game.combo_timer = 4.0
        game.player.score = 1350
        game.particles.burst((460, 310), YELLOW, 26)
        game.particles.float_text((460, 280), "+1250 x5!", YELLOW)
        game.particles.float_text((550, 380), "FASE 5!", YELLOW)
        game.draw(screen)
        save_shot(screen, "07_sistema_pontuacao.png")

        # 08 - HUD completo (com escudo ativo e cooldowns)
        game.particles.clear()
        game.player.activate_shield(9.4)
        game.player.dash_cooldown = 0.65
        game.player.emp_cooldown = 3.2
        game.player.energy = 68.0
        game.player.lives = 2
        game.elapsed = 42.0
        game.level = 4
        game.draw(screen)
        save_shot(screen, "08_hud_completo.png")

        # 09 - Habilidades especiais (Pulso EMP)
        game.particles.clear()
        game.player.pos = pygame.Vector2(500, 360)
        game.player.rect.center = (500, 360)
        game.player.emp_cooldown = 6.6
        game.particles.ring((500, 360), VIOLET, 185, 0.45, 6)
        game.particles.particles.clear()
        game.particles.burst((500, 360), VIOLET, 38, (80, 260))
        game.particles.float_text((500, 320), "PULSO EMP!", VIOLET)
        game.particles.float_text((390, 290), "+180", YELLOW)
        game.particles.float_text((610, 410), "+180", YELLOW)
        game.particles.update(0.16)
        game.draw(screen)
        save_shot(screen, "09_habilidades_especiais.png")

        # 10 - Batalha contra chefe
        game.particles.clear()
        game.boss = BossEnemy(difficulty=4)
        game.boss.pos = pygame.Vector2(500, 200)
        game.boss.rect.center = (500, 200)
        game.boss.hp = 4
        game.boss.max_hp = 5
        game.projectiles = [
            EnemyProjectile((500 + math.cos(i * math.tau / 8) * 95, 200 + math.sin(i * math.tau / 8) * 95),
                            pygame.Vector2(math.cos(i * math.tau / 8) * 180, math.sin(i * math.tau / 8) * 180), MAGENTA)
            for i in range(8)
        ]
        game.player.pos = pygame.Vector2(500, 470)
        game.player.rect.center = (500, 470)
        game.draw(screen)
        save_shot(screen, "10_batalha_chefe.png")

        # 11 - Pausa
        game.state = Game.PAUSED
        game.draw(screen)
        save_shot(screen, "11_pausa.png")

        # 12 - Configuracoes
        game.state = Game.SETTINGS
        game.settings_index = 2
        game.draw(screen)
        save_shot(screen, "12_configuracoes.png")

        # 13 - Conquistas
        game.state = Game.ACHIEVEMENTS
        game.draw(screen)
        save_shot(screen, "13_conquistas.png")

        # 14 - Game Over
        game.state = Game.GAME_OVER
        game.run_reason = "VIDAS"
        game.run_is_new_record = False
        game.player.score = 910
        game.elapsed = 44.2
        game.level = 3
        game.max_combo = 3
        game.run_enemies_neutralized = 7
        game.run_bosses_defeated = 0
        game.run_unlocked = []
        game.draw(screen)
        save_shot(screen, "14_game_over.png")

        # 15 - Vitoria
        game.state = Game.VICTORY
        game.run_reason = "PONTOS"
        game.run_is_new_record = True
        game.player.score = 1920
        game.save_manager.records["high_score"] = 1920
        game.elapsed = 56.8
        game.level = 4
        game.max_combo = 5
        game.run_enemies_neutralized = 11
        game.run_bosses_defeated = 1
        from achievements import ACHIEVEMENT_MAP
        game.run_unlocked = [ACHIEVEMENT_MAP["boss_slayer"]]
        game.draw(screen)
        save_shot(screen, "15_vitoria.png")

        # 16 - Estatisticas
        game.state = Game.STATS
        game.draw(screen)
        save_shot(screen, "16_estatisticas.png")

        # Record real gameplay sequence frames for GIF (~4.2s at 15fps = 63 frames)
        gif_game = Game(save_path=os.path.join(tmp, "gif_save.json"), enable_audio=False)
        gif_game.start()
        gif_game.collectibles = [
            Collectible("energy", (620, 320)),
            Collectible("bonus", (660, 440)),
            Collectible("shield", (440, 460)),
            Collectible("overcharge", (350, 290)),
        ]
        gif_game.enemies = [
            place_enemy("chaser", 190, 200, 2),
            place_enemy("orbiter", 820, 230, 2),
            place_enemy("dasher", 780, 500, 3),
        ]

        dt = 1.0 / 30.0
        frame_idx = 0
        for step in range(126):
            # Scripted player steering inside the real simulation
            t = step * dt
            if step == 36:
                gif_game.player.try_dash(pygame.Vector2(1, -0.2))
                gif_game.particles.burst(gif_game.player.pos, CYAN, 16)
                gif_game.particles.ring(gif_game.player.pos, CYAN, 52, 0.28, 3)
            if step == 84:
                gif_game._activate_emp()

            # Gentle orbital steering to demonstrate movement, collection, dodge, dash, EMP
            target_x = 500 + math.sin(t * 1.45) * 210
            target_y = 370 + math.sin(t * 2.2) * 115
            move = pygame.Vector2(target_x, target_y) - gif_game.player.pos
            if move.length() > 8 and gif_game.player.dash_timer <= 0:
                move = move.normalize()
                gif_game.player.facing = gif_game.player.facing.lerp(move, 0.25).normalize()
                gif_game.player.pos += move * (gif_game.player.speed * dt)
                gif_game.player.rect.center = (round(gif_game.player.pos.x), round(gif_game.player.pos.y))
                gif_game.player.trail.append(((gif_game.player.pos.x, gif_game.player.pos.y), 0.18, (22, 118, 148)))

            gif_game.bg_time += dt
            gif_game.elapsed += dt
            gif_game.player.anim_time += dt
            gif_game.player.dash_timer = max(0.0, gif_game.player.dash_timer - dt)
            gif_game.player.dash_cooldown = max(0.0, gif_game.player.dash_cooldown - dt)
            gif_game.player.emp_cooldown = max(0.0, gif_game.player.emp_cooldown - dt)
            gif_game.player.shield_timer = max(0.0, gif_game.player.shield_timer - dt)
            gif_game.player.trail = [(p, l - dt, c) for (p, l, c) in gif_game.player.trail if l - dt > 0]
            if gif_game.combo_timer > 0:
                gif_game.combo_timer = max(0.0, gif_game.combo_timer - dt)

            for e in gif_game.enemies:
                e.update(gif_game.player, dt)
            for item in gif_game.collectibles:
                item.update(dt)
                if item.rect.colliderect(gif_game.player.rect):
                    gif_game._collect_item(item)
            gif_game.particles.update(dt)
            if gif_game.shake_timer > 0:
                gif_game.shake_timer = max(0.0, gif_game.shake_timer - dt)
            if gif_game.flash_alpha > 0:
                gif_game.flash_alpha = max(0.0, gif_game.flash_alpha - 240 * dt)

            if step % 2 == 0:
                gif_game.draw(screen)
                pygame.image.save(screen, os.path.join(FRAME_DIR, f"frame_{frame_idx:03d}.png"))
                frame_idx += 1

        print(f"Saved {frame_idx} GIF frames.")

    pygame.quit()


if __name__ == "__main__":
    main()
