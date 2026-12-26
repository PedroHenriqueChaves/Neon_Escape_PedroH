# Evolução do projeto — Neon Escape

## Objetivo do registro

Este documento registra os marcos reais de desenvolvimento do **Neon Escape**, da concepção original até a evolução **Neon Escape 2.0**.

> **Nota de transparência:** não foram inventadas datas ou capturas históricas de versões anteriores que não estavam preservadas no repositório. As capturas em `docs/assets/screenshots/` representam fielmente a versão **2.0** em execução.

## Marco 1 — Concepção (v1.0)

- Gênero: arcade/sobrevivência 2D.
- Tema: fuga em cidade futurista com estética neon.
- Objetivo inicial: atingir 1.000 pontos ou sobreviver por 60 segundos.
- Mecânica principal: movimentação, coleta de energia/bônus e evasão de drones.
- Referências técnicas: documentação oficial do Pygame e repositórios de estudo listados em `CREDITOS.md`.

## Marco 2 — Protótipo jogável (v1.0)

- Movimento do jogador (WASD/setas).
- Loop principal em Pygame.
- Primeiras colisões com `pygame.Rect` e `colliderect()`.
- Primeiros inimigos perseguidores e coletáveis (`energy` e `bonus`).

## Marco 3 — Versão intermediária (v1.0)

- 6 estados: menu, instruções, jogo, pausa, vitória e Game Over.
- HUD com pontos, vidas, fase, tempo e energia.
- Progressão de dificuldade por tempo.
- Partículas e paralaxe simples.

## Marco 4 — Neon Escape 2.0 (Evolução Técnica e Portfólio)

- **Gameplay:** Dash com invulnerabilidade breve, Pulso EMP, Escudo temporário, 4 coletáveis, 4 arquétipos de inimigos, chefe periódico (`Drone Colosso`), sistema de combo (`x1`–`x5`) e spawn seguro.
- **Engenharia:** física totalmente escalada por `delta time` em `px/s` com clamp (`MAX_DT = 0.05s`), encerramento limpo (`should_quit`), pool limitado de partículas e remoção de imports inline em `draw()`.
- **Novos módulos:** `audio.py` (17 efeitos sonoros procedurais PCM), `storage.py` (persistência JSON atômica com fallback), `achievements.py` (10 conquistas com notificações *toast*).
- **Interface:** 9 telas completas (incluindo Configurações/Acessibilidade, Conquistas e Estatísticas).
- **Qualidade e CI:** suíte `tests/test_neon_escape.py` (10 testes headless passando em 0.903s) e workflow GitHub Actions em Python 3.11 e 3.12.
- **Documentação:** novo `README.md` como landing page, 16 screenshots reais, GIF real de gameplay (`docs/assets/gifs/gameplay_demo.gif`), 7 diagramas Mermaid e pasta `docs/` completa.

## Autoria

**Pedro Henrique Chaves Queiroga Santos** — concepção, programação, testes, documentação e apresentação.
