# Plano e Registro de Testes — Neon Escape 2.0

Este documento combina os testes funcionais da entrega com os resultados reais da suíte automatizada executada em **Python 3.12.10 + Pygame 2.6.1** (modo headless).

## Testes Automatizados Executados

Comando:
```bash
python -m unittest discover -s tests -v
```
Resultado: **`Ran 10 tests in 0.903s — OK`**

| ID | Caso de Teste | Resultado |
| --- | --- | :---: |
| A01 | `test_initial_state_and_menu_navigation` | OK |
| A02 | `test_player_bounds_dash_emp_and_shield` | OK |
| A03 | `test_collectibles_and_combo_scaling` | OK |
| A04 | `test_emp_neutralizes_nearby_enemy` | OK |
| A05 | `test_boss_spawn_and_defeat_reward` | OK |
| A06 | `test_victory_and_game_over_states` | OK |
| A07 | `test_pause_and_settings_persistence` | OK |
| A08 | `test_corrupted_save_falls_back_safely` | OK |
| A09 | `test_achievements_and_enemy_archetypes` | OK |
| A10 | `test_all_screens_render_without_error` | OK |

## Testes Funcionais (Checklist Manual Interativo)

| ID | Teste | Resultado esperado | Status |
| --- | --- | --- | --- |
| T01 | Abrir `main.py` | Janela 1000×650 inicia sem erro | Validado via headless; confirmar janela local |
| T02 | ENTER no menu | Inicia uma partida | OK (A01/A06) |
| T03 | I no menu | Abre instruções | OK (A01) |
| T04 | WASD/setas | Jogador se movimenta | OK (A02) |
| T05 | Limite da tela | Jogador permanece dentro de `ARENA_RECT` | OK (A02) |
| T06 | Coletar núcleo verde | +energia e +pontos escalados por combo | OK (A03) |
| T07 | Coletar núcleo bônus/escudo/sobrecarga | Aplica efeito e incrementa combo | OK (A03) |
| T08 | Dash (`ESPAÇO`/`SHIFT`) e EMP (`E`/`Q`) | Consome energia, ativa cooldown e efeitos | OK (A02/A04) |
| T09 | Colidir com drone | Bloqueia com escudo ou desconta vida/energia com invulnerabilidade | OK (A02) |
| T10 | Drone Colosso (Chefe) | Recebe dano, é derrotado e concede +500 pts | OK (A05) |
| T11 | Vitória (1500 pts ou 75s) | Abre tela de Vitória e persiste recorde | OK (A06) |
| T12 | Game Over (vidas/energia zeradas) | Abre tela de Game Over e permite reinício | OK (A06) |
| T13 | Pausa e Configurações | Pausa, altera qualidade/acessibilidade e salva JSON | OK (A07) |
| T14 | Conquistas e Estatísticas | Renderizam e salvam progresso sem erro | OK (A09/A10) |
| T15 | Áudio procedural interativo | Conferir timbre e volume em hardware real | Pendente de validação manual |

Para detalhes completos da estratégia de testes, veja [docs/TESTING.md](docs/TESTING.md).
