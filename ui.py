"""UI rendering module covering all screens, HUD, overlays, and toast alerts."""

from __future__ import annotations

import math
import pygame

from achievements import ACHIEVEMENTS
from settings import (
    ARENA_RECT,
    CYAN,
    CYAN_DIM,
    DARK,
    DARK_HIGHLIGHT,
    DARK_PANEL,
    GRAY,
    GRAY_DARK,
    GREEN,
    HEIGHT,
    HUD_HEIGHT,
    MAGENTA,
    ORANGE,
    PLAYER_DASH_COOLDOWN,
    PLAYER_EMP_COOLDOWN,
    QUALITY_PRESETS,
    RED,
    VIOLET,
    WHITE,
    WIDTH,
    YELLOW,
)


class UI:
    """Renders menu, instructions, HUD, settings, achievements, stats, and end screens."""

    def __init__(self):
        self.title_font = pygame.font.Font(None, 86)
        self.heading_font = pygame.font.Font(None, 54)
        self.sub_font = pygame.font.Font(None, 32)
        self.body_font = pygame.font.Font(None, 26)
        self.small_font = pygame.font.Font(None, 21)
        self.tiny_font = pygame.font.Font(None, 18)

    def text(
        self,
        surface: pygame.Surface,
        value: str,
        pos: tuple[int, int],
        font: pygame.font.Font | None = None,
        color: tuple[int, int, int] = WHITE,
        center: bool = False,
        right: bool = False,
    ) -> pygame.Rect:
        font = font or self.body_font
        img = font.render(str(value), True, color)
        rect = img.get_rect()
        if center:
            rect.center = pos
        elif right:
            rect.topright = pos
        else:
            rect.topleft = pos
        surface.blit(img, rect)
        return rect

    def panel(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        border: tuple[int, int, int] = CYAN,
        fill: tuple[int, int, int] = DARK_PANEL,
        alpha: int = 232,
        radius: int = 14,
        border_width: int = 2,
    ) -> None:
        overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (*fill, alpha), overlay.get_rect(), border_radius=radius)
        surface.blit(overlay, rect.topleft)
        pygame.draw.rect(surface, border, rect, border_width, border_radius=radius)

    def dim_backdrop(self, surface: pygame.Surface, alpha: int = 165) -> None:
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((4, 6, 16, alpha))
        surface.blit(veil, (0, 0))

    def menu(
        self,
        surface: pygame.Surface,
        pulse_time: float,
        selected_index: int,
        menu_items: list[tuple[str, str]],
        high_score: int,
        unlocked_count: int,
    ) -> None:
        glow_shift = int(2 * math.sin(pulse_time * 3.0))

        # Stylized hero logo
        self.text(surface, "NEON", (WIDTH // 2 + 3, 128 + glow_shift), self.title_font, (12, 80, 110), center=True)
        self.text(surface, "NEON", (WIDTH // 2, 125 + glow_shift), self.title_font, CYAN, center=True)
        self.text(surface, "ESCAPE", (WIDTH // 2 + 3, 198 + glow_shift), self.title_font, (110, 18, 70), center=True)
        self.text(surface, "ESCAPE", (WIDTH // 2, 195 + glow_shift), self.title_font, MAGENTA, center=True)

        badge_rect = pygame.Rect(WIDTH // 2 - 150, 240, 300, 30)
        self.panel(surface, badge_rect, border=CYAN_DIM, fill=DARK, alpha=210, radius=15, border_width=1)
        self.text(surface, "FUGA DA CIDADE  •  VERSAO 2.0", (WIDTH // 2, 255), self.small_font, WHITE, center=True)

        # Navigation panel
        panel_h = len(menu_items) * 44 + 34
        panel_rect = pygame.Rect(WIDTH // 2 - 220, 294, 440, panel_h)
        self.panel(surface, panel_rect, border=CYAN, fill=DARK_PANEL, alpha=240)

        y = panel_rect.top + 18
        for idx, (label, shortcut) in enumerate(menu_items):
            selected = idx == selected_index
            row_rect = pygame.Rect(panel_rect.left + 18, y, panel_rect.width - 36, 36)
            if selected:
                pygame.draw.rect(surface, DARK_HIGHLIGHT, row_rect, border_radius=8)
                pygame.draw.rect(surface, CYAN, row_rect, 2, border_radius=8)
            color = GREEN if selected else WHITE
            prefix = "> " if selected else "   "
            self.text(surface, f"{prefix}{label}", (row_rect.left + 12, row_rect.centery - 9), self.body_font, color)
            self.text(surface, shortcut, (row_rect.right - 14, row_rect.centery - 8), self.small_font, YELLOW if selected else GRAY, right=True)
            y += 44

        # Bottom summary strip
        summary = f"RECORDE: {high_score}   •   CONQUISTAS: {unlocked_count}/{len(ACHIEVEMENTS)}   •   SETAS/ENTER"
        self.text(surface, summary, (WIDTH // 2, HEIGHT - 34), self.small_font, GRAY, center=True)

    def instructions(self, surface: pygame.Surface) -> None:
        self.dim_backdrop(surface, 130)
        self.text(surface, "INSTRUCOES", (WIDTH // 2, 56), self.heading_font, CYAN, center=True)

        # Left panel: controls & abilities
        left = pygame.Rect(48, 102, 434, 466)
        self.panel(surface, left, border=CYAN)
        self.text(surface, "CONTROLES E HABILIDADES", (left.centerx, left.top + 28), self.sub_font, YELLOW, center=True)

        controls = [
            ("WASD / SETAS", "Movimentar a nave", WHITE),
            ("ESPACO / SHIFT", "Dash com invulnerabilidade breve", CYAN),
            ("E / Q", "Pulso EMP (atordoa/neutraliza)", VIOLET),
            ("ESC", "Pausar durante a partida", GRAY),
            ("R (pausa)", "Reiniciar partida rapidamente", GREEN),
            ("S (menu/pausa)", "Abrir configuracoes", ORANGE),
        ]
        y = left.top + 66
        for key, desc, col in controls:
            tag = pygame.Rect(left.left + 22, y, 146, 28)
            pygame.draw.rect(surface, DARK_HIGHLIGHT, tag, border_radius=6)
            pygame.draw.rect(surface, col, tag, 1, border_radius=6)
            self.text(surface, key, tag.center, self.tiny_font, col, center=True)
            self.text(surface, desc, (left.left + 182, y + 5), self.small_font, WHITE)
            y += 43

        pygame.draw.line(surface, GRID_COLOR := (35, 58, 95), (left.left + 22, y + 6), (left.right - 22, y + 6), 1)
        self.text(surface, "OBJETIVO", (left.centerx, y + 32), self.sub_font, GREEN, center=True)
        self.text(surface, "Alcance 1500 pontos OU sobreviva por 75s.", (left.centerx, y + 64), self.small_font, WHITE, center=True)
        self.text(surface, "Derrote o Drone Colosso para ganhar +500 pts.", (left.centerx, y + 90), self.small_font, MAGENTA, center=True)
        self.text(surface, "Se vidas ou energia zerarem: Game Over.", (left.centerx, y + 116), self.small_font, RED, center=True)

        # Right panel: collectibles & enemies
        right = pygame.Rect(518, 102, 434, 466)
        self.panel(surface, right, border=MAGENTA)
        self.text(surface, "COLETAVEIS", (right.centerx, right.top + 28), self.sub_font, GREEN, center=True)

        items = [
            (GREEN, "circle", "Nucleo de Energia: +24 energia, +100 pts"),
            (YELLOW, "diamond", "Nucleo Bonus: +250 pts (escala combo)"),
            (CYAN, "hex", "Escudo: absorve 1 impacto completo"),
            (VIOLET, "tri", "Sobrecarga: zera cooldowns + energia"),
        ]
        y = right.top + 68
        for col, shape, desc in items:
            ix, iy = right.left + 36, y + 11
            if shape == "circle":
                pygame.draw.circle(surface, col, (ix, iy), 9, 2)
                pygame.draw.circle(surface, WHITE, (ix, iy), 3)
            elif shape == "diamond":
                pygame.draw.polygon(surface, col, [(ix, iy - 9), (ix + 9, iy), (ix, iy + 9), (ix - 9, iy)])
            elif shape == "hex":
                pts = [(ix + math.cos(i * math.tau / 6) * 9, iy + math.sin(i * math.tau / 6) * 9) for i in range(6)]
                pygame.draw.polygon(surface, col, pts, 2)
            else:
                pts = [(ix, iy - 9), (ix + 9, iy + 7), (ix - 9, iy + 7)]
                pygame.draw.polygon(surface, col, pts)
            self.text(surface, desc, (right.left + 60, y + 3), self.small_font, WHITE)
            y += 38

        pygame.draw.line(surface, GRID_COLOR, (right.left + 22, y + 10), (right.right - 22, y + 10), 1)
        self.text(surface, "AMEACAS", (right.centerx, y + 36), self.sub_font, RED, center=True)

        enemies = [
            (RED, "Perseguidor: segue o jogador com oscilacao"),
            (VIOLET, "Sentinela: orbita em volta da sua posicao"),
            (ORANGE, "Investidor: carrega e avanca em alta velocidade"),
            (MAGENTA, "Interceptador: antecipa sua trajetoria"),
            (YELLOW, "Drone Colosso (Chefe): disparos radiais"),
        ]
        ey = y + 68
        for col, desc in enemies:
            pygame.draw.circle(surface, col, (right.left + 36, ey + 9), 7)
            self.text(surface, desc, (right.left + 60, ey + 1), self.small_font, WHITE)
            ey += 36

        self.text(surface, "ENTER — iniciar partida    •    ESC — voltar ao menu", (WIDTH // 2, 606), self.small_font, GRAY, center=True)

    def settings_screen(
        self,
        surface: pygame.Surface,
        settings: dict,
        selected_index: int,
        reset_confirm: bool = False,
    ) -> None:
        self.dim_backdrop(surface, 145)
        self.text(surface, "CONFIGURACOES", (WIDTH // 2, 74), self.heading_font, CYAN, center=True)

        panel_rect = pygame.Rect(170, 126, 660, 420)
        self.panel(surface, panel_rect, border=CYAN)

        vol_pct = int(round(settings["volume"] * 100))
        q_label = QUALITY_PRESETS[settings["quality"]]["label"]
        rows = [
            ("Volume de Audio", f"{vol_pct}%", "<- / ->"),
            ("Audio Mudo", "ATIVADO" if settings["muted"] else "DESATIVADO", "ENTER"),
            ("Qualidade Grafica", q_label, "<- / ->"),
            ("Reduzir Flashes", "ATIVADO" if settings["reduce_flash"] else "DESATIVADO", "ENTER"),
            ("Reduzir Tremor", "ATIVADO" if settings["reduce_shake"] else "DESATIVADO", "ENTER"),
            (
                "Resetar Recordes",
                "CONFIRMAR?" if reset_confirm else "LIMPAR PROGRESSO",
                "ENTER",
            ),
        ]

        y = panel_rect.top + 30
        for idx, (label, value, hint) in enumerate(rows):
            selected = idx == selected_index
            row_rect = pygame.Rect(panel_rect.left + 26, y, panel_rect.width - 52, 48)
            if selected:
                pygame.draw.rect(surface, DARK_HIGHLIGHT, row_rect, border_radius=9)
                pygame.draw.rect(surface, CYAN if idx < 5 else RED, row_rect, 2, border_radius=9)
            self.text(surface, label, (row_rect.left + 16, row_rect.centery - 9), self.body_font, WHITE if selected else GRAY)
            val_color = RED if (idx == 5 and reset_confirm) else (GREEN if value in ("ATIVADO", "ALTA") else YELLOW)
            self.text(surface, value, (row_rect.right - 108, row_rect.centery - 9), self.body_font, val_color, right=True)
            self.text(surface, hint, (row_rect.right - 14, row_rect.centery - 7), self.tiny_font, GRAY_DARK, right=True)
            y += 60

        self.text(surface, "SETAS: navegar/ajustar   •   ENTER: alternar   •   ESC: voltar", (WIDTH // 2, 588), self.small_font, GRAY, center=True)

    def achievements_screen(self, surface: pygame.Surface, unlocked: dict[str, str]) -> None:
        self.dim_backdrop(surface, 145)
        self.text(surface, "CONQUISTAS", (WIDTH // 2, 58), self.heading_font, YELLOW, center=True)
        self.text(surface, f"{len(unlocked)} de {len(ACHIEVEMENTS)} desbloqueadas", (WIDTH // 2, 96), self.body_font, WHITE, center=True)

        card_w, card_h = 430, 80
        gap_x, gap_y = 26, 16
        start_x = (WIDTH - (card_w * 2 + gap_x)) // 2
        start_y = 126

        for idx, ach in enumerate(ACHIEVEMENTS):
            col = idx % 2
            row = idx // 2
            rect = pygame.Rect(start_x + col * (card_w + gap_x), start_y + row * (card_h + gap_y), card_w, card_h)
            is_done = ach.id in unlocked
            border = ach.color if is_done else GRAY_DARK
            fill = DARK_HIGHLIGHT if is_done else DARK_PANEL
            self.panel(surface, rect, border=border, fill=fill, alpha=230, radius=10, border_width=2 if is_done else 1)

            icon_center = (rect.left + 38, rect.centery)
            pygame.draw.circle(surface, ach.color if is_done else GRAY_DARK, icon_center, 18, 2)
            if is_done:
                pygame.draw.circle(surface, ach.color, icon_center, 9)
                pygame.draw.circle(surface, WHITE, icon_center, 4)

            self.text(surface, ach.title, (rect.left + 72, rect.top + 16), self.body_font, WHITE if is_done else GRAY)
            self.text(surface, ach.description, (rect.left + 72, rect.top + 44), self.small_font, GRAY if is_done else GRAY_DARK)
            status_text = "OK" if is_done else "--"
            self.text(surface, status_text, (rect.right - 16, rect.top + 16), self.small_font, GREEN if is_done else GRAY_DARK, right=True)

        self.text(surface, "ESC — voltar ao menu", (WIDTH // 2, 616), self.small_font, GRAY, center=True)

    def stats_screen(self, surface: pygame.Surface, save_manager) -> None:
        self.dim_backdrop(surface, 145)
        self.text(surface, "ESTATISTICAS", (WIDTH // 2, 58), self.heading_font, CYAN, center=True)

        records = save_manager.records
        stats = save_manager.stats
        games = stats["total_games"]
        win_rate = f"{(stats['total_wins'] / games * 100):.0f}%" if games > 0 else "0%"

        left = pygame.Rect(48, 102, 434, 466)
        self.panel(surface, left, border=CYAN)
        self.text(surface, "DESEMPENHO ACUMULADO", (left.centerx, left.top + 28), self.sub_font, YELLOW, center=True)

        metrics = [
            ("Recorde", str(records["high_score"]), YELLOW),
            ("Melhor Combo", f"x{records['best_combo']}", ORANGE),
            ("Maior Fase", str(records["best_level"]), CYAN),
            ("Melhor Tempo", f"{records['best_time']:.1f}s", GREEN),
            ("Partidas Jogadas", str(games), WHITE),
            ("Vitorias / Derrotas", f"{stats['total_wins']} / {stats['total_losses']} ({win_rate})", GREEN),
            ("Drones Neutralizados", str(stats["total_enemies_neutralized"]), VIOLET),
            ("Chefes Derrotados", str(stats["total_bosses_defeated"]), MAGENTA),
            ("Usos de Dash / EMP", f"{stats['total_dash_uses']} / {stats['total_emp_uses']}", CYAN),
        ]
        y = left.top + 68
        for label, value, col in metrics:
            self.text(surface, label, (left.left + 26, y), self.small_font, GRAY)
            self.text(surface, value, (left.right - 26, y - 2), self.body_font, col, right=True)
            y += 42

        right = pygame.Rect(518, 102, 434, 466)
        self.panel(surface, right, border=MAGENTA)
        self.text(surface, "ULTIMAS PARTIDAS", (right.centerx, right.top + 28), self.sub_font, MAGENTA, center=True)

        runs = save_manager.recent_runs
        if not runs:
            self.text(surface, "Nenhuma partida registrada ainda.", (right.centerx, right.centery - 12), self.body_font, GRAY, center=True)
            self.text(surface, "Pressione ENTER no menu para jogar!", (right.centerx, right.centery + 20), self.small_font, GRAY_DARK, center=True)
        else:
            y = right.top + 70
            for run in runs[:7]:
                r_col = GREEN if run.get("result") == "VITORIA" else RED
                box = pygame.Rect(right.left + 20, y, right.width - 40, 46)
                pygame.draw.rect(surface, DARK_HIGHLIGHT, box, border_radius=8)
                pygame.draw.rect(surface, r_col, box, 1, border_radius=8)
                self.text(surface, f"{run.get('result')}  •  {run.get('score')} pts", (box.left + 14, box.top + 6), self.small_font, r_col)
                detail = f"Fase {run.get('level')}  •  {run.get('time')}s  •  x{run.get('combo')}"
                self.text(surface, detail, (box.left + 14, box.top + 25), self.tiny_font, GRAY)
                self.text(surface, run.get("date", ""), (box.right - 12, box.top + 14), self.tiny_font, GRAY_DARK, right=True)
                y += 54

        self.text(surface, "ESC — voltar ao menu", (WIDTH // 2, 606), self.small_font, GRAY, center=True)

    def hud(
        self,
        surface: pygame.Surface,
        player,
        level: int,
        remaining: float,
        combo: int,
        combo_timer: float,
        combo_window: float,
        boss=None,
    ) -> None:
        pygame.draw.rect(surface, (8, 12, 30), (0, 0, WIDTH, HUD_HEIGHT))
        pygame.draw.line(surface, CYAN, (0, HUD_HEIGHT - 1), (WIDTH, HUD_HEIGHT - 1), 2)

        # Score & Combo
        self.text(surface, "PONTOS", (22, 12), self.tiny_font, GRAY)
        self.text(surface, f"{player.score}", (22, 28), self.sub_font, WHITE)
        if combo > 1:
            self.text(surface, f"x{combo}", (126, 30), self.body_font, YELLOW)
            ratio = max(0.0, min(1.0, combo_timer / max(0.1, combo_window)))
            pygame.draw.rect(surface, (36, 44, 70), (22, 62, 120, 6), border_radius=3)
            pygame.draw.rect(surface, YELLOW, (22, 62, int(120 * ratio), 6), border_radius=3)
        else:
            self.text(surface, "COMBO x1", (22, 60), self.tiny_font, GRAY_DARK)

        # Lives icons
        self.text(surface, "VIDAS", (185, 12), self.tiny_font, GRAY)
        for i in range(player.max_lives):
            lx = 196 + i * 28
            ly = 42
            active = i < player.lives
            col = MAGENTA if active else GRAY_DARK
            pts = [(lx, ly - 10), (lx + 9, ly), (lx, ly + 10), (lx - 9, ly)]
            if active:
                pygame.draw.polygon(surface, col, pts)
                pygame.draw.polygon(surface, WHITE, pts, 1)
            else:
                pygame.draw.polygon(surface, col, pts, 2)

        if player.shield_timer > 0.0:
            self.text(surface, f"ESCUDO {player.shield_timer:.1f}s", (185, 60), self.tiny_font, CYAN)

        # Stage & timer
        self.text(surface, "FASE", (310, 12), self.tiny_font, GRAY)
        self.text(surface, f"{level}", (310, 28), self.sub_font, CYAN)

        self.text(surface, "TEMPO", (392, 12), self.tiny_font, GRAY)
        rem_int = max(0, int(math.ceil(remaining)))
        t_col = RED if rem_int <= 10 else YELLOW
        self.text(surface, f"{rem_int:02d}s", (392, 28), self.sub_font, t_col)

        # Energy bar
        self.text(surface, "ENERGIA", (494, 12), self.tiny_font, GRAY)
        energy_rect = pygame.Rect(494, 34, 210, 20)
        pygame.draw.rect(surface, (28, 36, 58), energy_rect, border_radius=8)
        fill_w = int(energy_rect.width * max(0.0, min(1.0, player.energy / player.max_energy)))
        e_color = GREEN if player.energy > 45 else (YELLOW if player.energy > 22 else RED)
        if fill_w > 0:
            pygame.draw.rect(surface, e_color, (energy_rect.left, energy_rect.top, fill_w, energy_rect.height), border_radius=8)
        pygame.draw.rect(surface, GRAY_DARK, energy_rect, 1, border_radius=8)
        self.text(surface, f"{int(player.energy)}%", energy_rect.center, self.tiny_font, DARK if fill_w > 90 else WHITE, center=True)

        # Abilities cooldown pills
        self._ability_pill(
            surface,
            pygame.Rect(732, 18, 114, 52),
            "DASH",
            "ESPACO",
            player.dash_cooldown,
            PLAYER_DASH_COOLDOWN,
            CYAN,
        )
        self._ability_pill(
            surface,
            pygame.Rect(858, 18, 114, 52),
            "EMP",
            "TECLA E",
            player.emp_cooldown,
            PLAYER_EMP_COOLDOWN,
            VIOLET,
        )

        # Boss HP bar anchored cleanly at top of arena
        if boss is not None and boss.alive:
            bw = 420
            bx = (WIDTH - bw) // 2
            by = ARENA_RECT.top + 8
            pygame.draw.rect(surface, (28, 12, 34), (bx, by, bw, 16), border_radius=8)
            ratio = max(0.0, boss.hp / max(1, boss.max_hp))
            pygame.draw.rect(surface, MAGENTA, (bx, by, int(bw * ratio), 16), border_radius=8)
            pygame.draw.rect(surface, WHITE, (bx, by, bw, 16), 1, border_radius=8)
            self.text(surface, f"DRONE COLOSSO  {boss.hp}/{boss.max_hp}", (WIDTH // 2, by + 8), self.tiny_font, WHITE, center=True)

    def _ability_pill(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        label: str,
        key_hint: str,
        cooldown: float,
        max_cooldown: float,
        color: tuple[int, int, int],
    ) -> None:
        ready = cooldown <= 0.0
        border = color if ready else GRAY_DARK
        fill = DARK_HIGHLIGHT if ready else DARK
        pygame.draw.rect(surface, fill, rect, border_radius=10)
        pygame.draw.rect(surface, border, rect, 2 if ready else 1, border_radius=10)
        self.text(surface, label, (rect.centerx, rect.top + 14), self.small_font, color if ready else GRAY, center=True)
        if ready:
            self.text(surface, key_hint, (rect.centerx, rect.top + 36), self.tiny_font, GREEN, center=True)
        else:
            progress = max(0.0, min(1.0, 1.0 - cooldown / max_cooldown))
            bar = pygame.Rect(rect.left + 12, rect.bottom - 14, rect.width - 24, 6)
            pygame.draw.rect(surface, (36, 40, 62), bar, border_radius=3)
            pygame.draw.rect(surface, color, (bar.left, bar.top, int(bar.width * progress), bar.height), border_radius=3)
            self.text(surface, f"{cooldown:.1f}s", (rect.centerx, rect.top + 28), self.tiny_font, WHITE, center=True)

    def pause_overlay(self, surface: pygame.Surface, score: int, level: int) -> None:
        self.dim_backdrop(surface, 155)
        rect = pygame.Rect(WIDTH // 2 - 250, 165, 500, 310)
        self.panel(surface, rect, border=CYAN)
        self.text(surface, "PAUSADO", (WIDTH // 2, rect.top + 56), self.heading_font, CYAN, center=True)
        self.text(surface, f"Pontuacao atual: {score}   •   Fase {level}", (WIDTH // 2, rect.top + 104), self.body_font, WHITE, center=True)

        options = [
            ("ESC", "Continuar partida", GREEN),
            ("R", "Reiniciar partida", YELLOW),
            ("S", "Configuracoes", CYAN),
            ("M", "Voltar ao menu", GRAY),
        ]
        y = rect.top + 148
        for key, desc, col in options:
            self.text(surface, f"{key}  —  {desc}", (WIDTH // 2, y), self.body_font, col, center=True)
            y += 34

    def end_screen(
        self,
        surface: pygame.Surface,
        *,
        won: bool,
        reason: str,
        score: int,
        high_score: int,
        is_new_record: bool,
        elapsed: float,
        level: int,
        max_combo: int,
        enemies_neutralized: int,
        bosses_defeated: int,
        unlocked_now: list,
    ) -> None:
        self.dim_backdrop(surface, 165)
        accent = GREEN if won else RED
        rect = pygame.Rect(WIDTH // 2 - 300, 118, 600, 430)
        self.panel(surface, rect, border=accent)

        title = "VITORIA!" if won else "GAME OVER"
        self.text(surface, title, (WIDTH // 2, rect.top + 52), self.heading_font, accent, center=True)

        reason_map = {
            "PONTOS": "Meta de pontuacao atingida",
            "TEMPO": "Sobreviveu ate o final da fuga",
            "VIDAS": "Todas as vidas foram perdidas",
            "ENERGIA": "Energia da nave esgotada",
        }
        self.text(surface, reason_map.get(reason, ""), (WIDTH // 2, rect.top + 92), self.small_font, GRAY, center=True)

        if is_new_record:
            badge = pygame.Rect(WIDTH // 2 - 115, rect.top + 114, 230, 26)
            pygame.draw.rect(surface, DARK_HIGHLIGHT, badge, border_radius=13)
            pygame.draw.rect(surface, YELLOW, badge, 1, border_radius=13)
            self.text(surface, "NOVO RECORDE!", badge.center, self.tiny_font, YELLOW, center=True)

        # Stats grid
        stats_rows = [
            ("Pontuacao", f"{score}", YELLOW),
            ("Recorde", f"{high_score}", CYAN),
            ("Tempo", f"{elapsed:.1f}s", WHITE),
            ("Fase", f"{level}", CYAN),
            ("Combo Max", f"x{max_combo}", ORANGE),
            ("Drones Neutralizados", f"{enemies_neutralized}", VIOLET),
            ("Chefes Derrotados", f"{bosses_defeated}", MAGENTA),
        ]
        y = rect.top + 156
        for label, val, col in stats_rows:
            self.text(surface, label, (rect.left + 84, y), self.small_font, GRAY)
            self.text(surface, val, (rect.right - 84, y - 1), self.body_font, col, right=True)
            y += 28

        if unlocked_now:
            names = ", ".join(a.title for a in unlocked_now[:2])
            self.text(surface, f"Conquista desbloqueada: {names}", (WIDTH // 2, rect.bottom - 72), self.small_font, YELLOW, center=True)

        self.text(surface, "ENTER — jogar novamente   •   ESC — menu", (WIDTH // 2, rect.bottom - 36), self.small_font, GRAY, center=True)

    def toast(self, surface: pygame.Surface, title: str, subtitle: str, color: tuple[int, int, int], progress: float) -> None:
        """Render non-blocking achievement notification in bottom-right corner."""
        w, h = 290, 62
        slide = 0 if progress > 0.12 else int((1.0 - progress / 0.12) * 320)
        rect = pygame.Rect(WIDTH - w - 22 + slide, HEIGHT - h - 22, w, h)
        self.panel(surface, rect, border=color, fill=DARK_HIGHLIGHT, alpha=238, radius=10)
        self.text(surface, f"CONQUISTA: {title}", (rect.left + 16, rect.top + 14), self.small_font, color)
        self.text(surface, subtitle, (rect.left + 16, rect.top + 36), self.tiny_font, WHITE)
