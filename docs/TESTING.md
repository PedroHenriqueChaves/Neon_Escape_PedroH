# Estratégia e Resultados de Testes — Neon Escape 2.0

## 1. Estratégia

A verificação combina:
1. **Verificação sintática:** `python -m compileall -q` em todos os módulos Python.
2. **Suíte automatizada headless (`tests/test_neon_escape.py`):** executa regras, física, habilidades, colisões, chefe, persistência, conquistas e renderização de todas as 9 telas sem exigir janela física (`SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`).
3. **Inspeção visual real:** capturas de tela geradas diretamente pelo motor via `scripts/capture_media.py`.
4. **CI contínuo:** `.github/workflows/ci.yml` executa sintaxe + testes em Python 3.11 e 3.12 a cada push/PR.

## 2. Casos Automatizados Executados

| Teste | O que valida | Resultado |
| --- | --- | :---: |
| `test_initial_state_and_menu_navigation` | Menu inicial, navegação, instruções e flag `should_quit`. | PASS |
| `test_player_bounds_dash_emp_and_shield` | Limites da arena, custo/cooldown de Dash e EMP, bloqueio de escudo e invulnerabilidade. | PASS |
| `test_collectibles_and_combo_scaling` | Coleta de energia, escudo e sobrecarga + incremento de combo. | PASS |
| `test_emp_neutralizes_nearby_enemy` | EMP remove drones próximos e incrementa telemetria. | PASS |
| `test_boss_spawn_and_defeat_reward` | Dano, derrota do chefe e recompensa de `+500 pts`. | PASS |
| `test_victory_and_game_over_states` | Vitória por pontos/tempo, Game Over por vidas e reinício limpo. | PASS |
| `test_pause_and_settings_persistence` | Pausa, navegação para configurações e persistência em JSON. | PASS |
| `test_corrupted_save_falls_back_safely` | Fallback seguro diante de JSON corrompido. | PASS |
| `test_achievements_and_enemy_archetypes` | Desbloqueio de conquistas e seleção ponderada de inimigos. | PASS |
| `test_all_screens_render_without_error` | Renderização sem exceção das 9 telas + pool limitado de partículas. | PASS |

**Execução real (Python 3.12.10, Pygame 2.6.1):** `Ran 10 tests in 0.903s — OK`.

## 3. Como Reproduzir

```bash
python -m compileall -q main.py settings.py game.py player.py enemy.py collectible.py particles.py ui.py storage.py audio.py achievements.py tests
python -m unittest discover -s tests -v
```

## 4. Limitações Conhecidas

- Os testes automatizados usam driver de vídeo e áudio `dummy`; a sensação subjetiva de áudio (volume/timbre) e a resposta em monitores com taxas acima de 60 Hz devem ser validadas manualmente em execução interativa (`python main.py`).
