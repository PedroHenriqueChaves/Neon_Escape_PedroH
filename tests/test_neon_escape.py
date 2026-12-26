"""Automated headless test suite for Neon Escape 2.0."""

from __future__ import annotations

import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from achievements import ACHIEVEMENTS, evaluate_achievements
from collectible import Collectible
from enemy import BossEnemy, Enemy, choose_enemy_kind
from game import Game
from particles import ParticleSystem
from player import Player
from settings import (
    ARENA_RECT,
    BOSS_SCORE_REWARD,
    GOAL_SCORE,
    HEIGHT,
    PLAYER_DASH_COST,
    PLAYER_EMP_COST,
    PLAYER_MAX_ENERGY,
    PLAYER_MAX_LIVES,
    ROUND_TIME,
    WIDTH,
)
from storage import SaveManager


class TestNeonEscape(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.surface = pygame.Surface((WIDTH, HEIGHT))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def _make_game(self) -> tuple[Game, tempfile.TemporaryDirectory]:
        tmp = tempfile.TemporaryDirectory()
        save_path = os.path.join(tmp.name, "save_data.json")
        game = Game(save_path=save_path, enable_audio=False)
        return game, tmp

    def test_initial_state_and_menu_navigation(self) -> None:
        game, tmp = self._make_game()
        try:
            self.assertEqual(game.state, Game.MENU)
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
            self.assertEqual(game.menu_index, 1)
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
            self.assertEqual(game.state, Game.INSTRUCTIONS)
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
            self.assertEqual(game.state, Game.MENU)
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
            self.assertTrue(game.should_quit)
        finally:
            tmp.cleanup()

    def test_player_bounds_dash_emp_and_shield(self) -> None:
        player = Player()
        player.pos = pygame.Vector2(0, 0)
        keys = pygame.key.get_pressed()
        player.update(keys, 0.016)
        self.assertGreaterEqual(player.rect.left, ARENA_RECT.left)
        self.assertGreaterEqual(player.rect.top, ARENA_RECT.top)

        # Dash consumes energy and sets cooldown
        initial_energy = player.energy
        self.assertTrue(player.try_dash(pygame.Vector2(1, 0)))
        self.assertAlmostEqual(player.energy, initial_energy - PLAYER_DASH_COST)
        self.assertFalse(player.try_dash())

        # EMP consumes energy and sets cooldown
        energy_before_emp = player.energy
        self.assertTrue(player.try_emp())
        self.assertAlmostEqual(player.energy, energy_before_emp - PLAYER_EMP_COST)
        self.assertFalse(player.try_emp())

        # Shield blocks next hit without losing life
        player.invulnerable = 0.0
        player.activate_shield(10.0)
        lives_before = player.lives
        self.assertEqual(player.hit(), "blocked")
        self.assertEqual(player.lives, lives_before)
        self.assertEqual(player.shield_timer, 0.0)

        # Damage reduces life and energy after invulnerability ends
        player.invulnerable = 0.0
        self.assertEqual(player.hit(), "damaged")
        self.assertEqual(player.lives, lives_before - 1)
        self.assertEqual(player.hit(), "ignored")

    def test_collectibles_and_combo_scaling(self) -> None:
        game, tmp = self._make_game()
        try:
            game.start()
            game.player.energy = 50.0
            energy_item = Collectible(kind="energy", pos=game.player.rect.center)
            game.collectibles = [energy_item]
            game.update(0.016)
            self.assertGreater(game.player.energy, 50.0)
            self.assertGreater(game.player.score, 0)
            self.assertEqual(game.combo, 2)

            shield_item = Collectible(kind="shield", pos=game.player.rect.center)
            game.collectibles = [shield_item]
            game.update(0.016)
            self.assertGreater(game.player.shield_timer, 0.0)

            overcharge = Collectible(kind="overcharge", pos=game.player.rect.center)
            game.player.dash_cooldown = 1.0
            game.player.emp_cooldown = 5.0
            game.collectibles = [overcharge]
            game.update(0.016)
            self.assertEqual(game.player.dash_cooldown, 0.0)
            self.assertEqual(game.player.emp_cooldown, 0.0)
        finally:
            tmp.cleanup()

    def test_emp_neutralizes_nearby_enemy(self) -> None:
        game, tmp = self._make_game()
        try:
            game.start()
            enemy = Enemy(difficulty=1, kind="chaser")
            enemy.pos = pygame.Vector2(game.player.pos.x + 40, game.player.pos.y)
            enemy.rect.center = (int(enemy.pos.x), int(enemy.pos.y))
            game.enemies = [enemy]
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
            self.assertEqual(len(game.enemies), 0)
            self.assertEqual(game.run_enemies_neutralized, 1)
            self.assertEqual(game.run_emp_uses, 1)
        finally:
            tmp.cleanup()

    def test_boss_spawn_and_defeat_reward(self) -> None:
        game, tmp = self._make_game()
        try:
            game.start()
            game.boss = BossEnemy(difficulty=3)
            score_before = game.player.score
            defeated = game.boss.take_damage(game.boss.max_hp)
            self.assertTrue(defeated)
            game._handle_boss_defeated()
            self.assertIsNone(game.boss)
            self.assertEqual(game.run_bosses_defeated, 1)
            self.assertEqual(game.player.score, score_before + BOSS_SCORE_REWARD)
        finally:
            tmp.cleanup()

    def test_victory_and_game_over_states(self) -> None:
        game, tmp = self._make_game()
        try:
            # Victory by score
            game.start()
            game.player.score = GOAL_SCORE
            game.update(0.016)
            self.assertEqual(game.state, Game.VICTORY)
            self.assertEqual(game.run_reason, "PONTOS")

            # Victory by time
            game.start()
            game.elapsed = ROUND_TIME
            game.update(0.016)
            self.assertEqual(game.state, Game.VICTORY)
            self.assertEqual(game.run_reason, "TEMPO")

            # Game Over by lives
            game.start()
            game.player.lives = 0
            game.update(0.016)
            self.assertEqual(game.state, Game.GAME_OVER)
            self.assertEqual(game.run_reason, "VIDAS")

            # Restart cleanly from Game Over
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
            self.assertEqual(game.state, Game.PLAYING)
            self.assertEqual(game.player.lives, PLAYER_MAX_LIVES)
            self.assertEqual(game.player.energy, PLAYER_MAX_ENERGY)
        finally:
            tmp.cleanup()

    def test_pause_and_settings_persistence(self) -> None:
        game, tmp = self._make_game()
        try:
            game.start()
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
            self.assertEqual(game.state, Game.PAUSED)
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
            self.assertEqual(game.state, Game.SETTINGS)
            # Change quality setting
            game.settings_index = 2
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
            reloaded = SaveManager(filepath=game.save_manager.filepath)
            self.assertEqual(reloaded.settings["quality"], "medium")
            # Back to paused then playing
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
            self.assertEqual(game.state, Game.PAUSED)
            game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
            self.assertEqual(game.state, Game.PLAYING)
        finally:
            tmp.cleanup()

    def test_corrupted_save_falls_back_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "broken.json")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("{not valid json")
            mgr = SaveManager(filepath=path)
            self.assertEqual(mgr.records["high_score"], 0)
            self.assertEqual(mgr.settings["quality"], "high")

    def test_achievements_and_enemy_archetypes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mgr = SaveManager(filepath=os.path.join(tmp, "save.json"))
            unlocked = evaluate_achievements(
                mgr,
                {
                    "won": True,
                    "reason": "TEMPO",
                    "score": 1600,
                    "max_combo": 4,
                    "dash_uses": 10,
                    "enemies_neutralized": 6,
                    "bosses_defeated": 1,
                    "lives_lost": 0,
                    "run_finished": True,
                },
            )
            ids = {a.id for a in unlocked}
            self.assertIn("first_flight", ids)
            self.assertIn("score_1500", ids)
            self.assertIn("boss_slayer", ids)
            self.assertIn("untouchable", ids)
            self.assertEqual(len(ACHIEVEMENTS), 10)

            self.assertEqual(choose_enemy_kind(1), "chaser")
            self.assertIn(choose_enemy_kind(5), ("chaser", "orbiter", "dasher", "interceptor"))

    def test_all_screens_render_without_error(self) -> None:
        game, tmp = self._make_game()
        try:
            for state in (
                Game.MENU,
                Game.INSTRUCTIONS,
                Game.SETTINGS,
                Game.ACHIEVEMENTS,
                Game.STATS,
            ):
                game.state = state
                game.draw(self.surface)

            game.start()
            game.boss = BossEnemy(difficulty=3)
            game.particles.burst((500, 320), (40, 238, 255), amount=30)
            game.particles.ring((500, 320), (178, 98, 255), max_radius=120)
            game.particles.float_text((500, 300), "+250", (255, 218, 72))
            for state in (Game.PLAYING, Game.PAUSED, Game.GAME_OVER, Game.VICTORY):
                game.state = state
                game.draw(self.surface)

            # Bounded particle pool check
            ps = ParticleSystem(max_particles=40, glow=True)
            ps.burst((100, 100), (255, 0, 0), amount=100)
            self.assertLessEqual(len(ps.particles), 40)
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
