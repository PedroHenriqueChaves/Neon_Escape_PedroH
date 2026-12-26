"""Achievement catalog and unlock evaluation for Neon Escape 2.0."""

from __future__ import annotations

from dataclasses import dataclass
from settings import CYAN, GREEN, MAGENTA, ORANGE, VIOLET, YELLOW


@dataclass(frozen=True)
class Achievement:
    id: str
    title: str
    description: str
    color: tuple[int, int, int]


ACHIEVEMENTS: tuple[Achievement, ...] = (
    Achievement("first_flight", "Primeira Fuga", "Complete uma partida", CYAN),
    Achievement("score_500", "Cacador de Nucleos", "Alcance 500 pontos em uma partida", GREEN),
    Achievement("score_1500", "Mestre Neon", "Alcance 1500 pontos em uma partida", YELLOW),
    Achievement("combo_x4", "Fluxo Perfeito", "Atinja combo x4 ou superior", ORANGE),
    Achievement("dash_master", "Velocidade da Luz", "Use o Dash 10 vezes no total", CYAN),
    Achievement("emp_blast", "Pulso Tecnologico", "Neutralize 5 drones com EMP no total", VIOLET),
    Achievement("boss_slayer", "Cacador de Chefes", "Derrote o Drone Colosso", MAGENTA),
    Achievement("survivor", "Sobrevivente", "Venca uma partida sobrevivendo ao tempo", GREEN),
    Achievement("untouchable", "Intocavel", "Venca sem perder nenhuma vida", YELLOW),
    Achievement("veteran", "Veterano da Cidade", "Dispute 5 partidas no total", ORANGE),
)

ACHIEVEMENT_MAP = {a.id: a for a in ACHIEVEMENTS}


def evaluate_achievements(save_manager, context: dict) -> list[Achievement]:
    """Evaluate unlock rules against current match context and cumulative stats.

    Returns newly unlocked Achievement instances.
    """
    stats = save_manager.stats
    checks = {
        "first_flight": stats["total_games"] >= 1 or context.get("run_finished", False),
        "score_500": context.get("score", 0) >= 500,
        "score_1500": context.get("score", 0) >= 1500,
        "combo_x4": context.get("max_combo", 1) >= 4,
        "dash_master": stats["total_dash_uses"] + context.get("dash_uses", 0) >= 10,
        "emp_blast": stats["total_enemies_neutralized"] + context.get("enemies_neutralized", 0) >= 5,
        "boss_slayer": context.get("bosses_defeated", 0) >= 1 or stats["total_bosses_defeated"] >= 1,
        "survivor": context.get("won", False) and context.get("reason") == "TEMPO",
        "untouchable": context.get("won", False) and context.get("lives_lost", 0) == 0,
        "veteran": stats["total_games"] >= 5,
    }

    unlocked: list[Achievement] = []
    for achievement in ACHIEVEMENTS:
        if checks.get(achievement.id, False) and save_manager.unlock_achievement(achievement.id):
            unlocked.append(achievement)
    return unlocked
