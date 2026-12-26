"""Centralized configuration and visual constants for Neon Escape 2.0."""

import pygame

# Window & loop
WIDTH = 1000
HEIGHT = 650
FPS = 60
TITLE = "NEON ESCAPE 2.0 — Fuga da Cidade"
MAX_DT = 0.05

# Layout regions
HUD_HEIGHT = 86
ARENA_MARGIN = 26
ARENA_RECT = pygame.Rect(
    ARENA_MARGIN,
    HUD_HEIGHT + 8,
    WIDTH - ARENA_MARGIN * 2,
    HEIGHT - HUD_HEIGHT - ARENA_MARGIN - 8,
)

# Color palette (balanced cyberpunk neon with strong foreground/background contrast)
BG = (7, 10, 24)
BG_DEEP = (4, 6, 16)
GRID = (19, 36, 68)
GRID_BRIGHT = (32, 68, 118)
CYAN = (40, 238, 255)
CYAN_DIM = (22, 118, 148)
MAGENTA = (255, 58, 178)
YELLOW = (255, 218, 72)
ORANGE = (255, 138, 56)
GREEN = (68, 255, 152)
RED = (255, 68, 92)
VIOLET = (178, 98, 255)
WHITE = (238, 246, 255)
GRAY = (145, 162, 190)
GRAY_DARK = (76, 90, 118)
DARK = (12, 18, 38)
DARK_PANEL = (10, 16, 34)
DARK_HIGHLIGHT = (24, 38, 72)

# Player physics & abilities (all speeds in pixels/second for true dt scaling)
PLAYER_SIZE = 34
PLAYER_SPEED = 310.0
PLAYER_DASH_SPEED = 860.0
PLAYER_DASH_DURATION = 0.17
PLAYER_DASH_COOLDOWN = 1.35
PLAYER_DASH_COST = 12
PLAYER_EMP_COOLDOWN = 7.0
PLAYER_EMP_COST = 28
PLAYER_EMP_RADIUS = 195
PLAYER_MAX_LIVES = 3
PLAYER_MAX_ENERGY = 100
PLAYER_INVULNERABLE_TIME = 1.4
PLAYER_HIT_ENERGY_LOSS = 24
PLAYER_SHIELD_DURATION = 12.0

# Gameplay progression
INITIAL_ENEMIES = 3
MAX_ENEMIES = 13
MAX_LEVEL = 8
LEVEL_INTERVAL = 15.0
GOAL_SCORE = 1500
ROUND_TIME = 75.0
COMBO_WINDOW = 4.2
MAX_COMBO = 5
BOSS_SPAWN_TIME = 32.0
BOSS_HP_BASE = 5
BOSS_SCORE_REWARD = 500
SAFE_SPAWN_DISTANCE = 155

# Collectibles
ENERGY_VALUE = 24
ENERGY_SCORE = 100
BONUS_SCORE = 250
SHIELD_SCORE = 120
OVERCHARGE_ENERGY = 12
OVERCHARGE_SCORE = 180
MAX_COLLECTIBLES = 7

# Quality presets (particle limits & glow rendering)
QUALITY_PRESETS = {
    "low": {
        "label": "BAIXA",
        "max_particles": 85,
        "glow": False,
        "stars": 28,
        "buildings": 10,
    },
    "medium": {
        "label": "MEDIA",
        "max_particles": 180,
        "glow": True,
        "stars": 52,
        "buildings": 14,
    },
    "high": {
        "label": "ALTA",
        "max_particles": 320,
        "glow": True,
        "stars": 84,
        "buildings": 16,
    },
}

DEFAULT_SETTINGS = {
    "volume": 0.6,
    "muted": False,
    "quality": "high",
    "reduce_flash": False,
    "reduce_shake": False,
}

# Storage
SAVE_DIR = "data"
SAVE_FILE = "data/save_data.json"
