# Changelog — Neon Escape

## [2.0.0] — Evolução Completa & Portfólio Profissional

### Adicionado
- **Habilidades:** Dash (`ESPAÇO`/`SHIFT`) com rastro e invulnerabilidade breve, Pulso EMP (`E`/`Q`) com onda de choque e Escudo temporário.
- **Inimigos:** 4 arquétipos (`chaser`, `orbiter`, `dasher` com telegraph, `interceptor`) e chefe periódico **Drone Colosso** com projéteis radiais.
- **Coletáveis:** novos núcleos de `shield` (Escudo) e `overcharge` (Sobrecarga de cooldowns).
- **Progressão e Meta:** combo multiplicador (`x1`–`x5`), 10 conquistas com notificações *toast*, histórico de partidas e recordes persistidos.
- **Novos módulos:** `storage.py` (JSON atômico), `audio.py` (17 SFX procedurais PCM), `achievements.py`.
- **Interface:** novas telas de Configurações (com acessibilidade e qualidade gráfica), Conquistas, Estatísticas e overlay de Pausa/Fim enriquecido.
- **Qualidade:** suíte `tests/test_neon_escape.py` (10 testes headless), workflow GitHub Actions `.github/workflows/ci.yml` e script `scripts/capture_media.py`.
- **Documentação:** README em formato landing page, 16 capturas reais, GIF real de gameplay, 7 diagramas Mermaid e pasta `docs/` completa.

### Corrigido / Melhorado
- Conversão completa da física para `delta time` em pixels/segundo com clamp `MAX_DT = 0.05s`.
- Remoção de `__import__("math")` inline nos métodos de renderização.
- Substituição de `raise SystemExit` dentro de `Game.handle_event()` por flag `should_quit`.
- Substituição de teleporte central após dano por `knockback` seguro e zona mínima de spawn.
- Adição de limite máximo ao pool de partículas, ondas de choque e textos flutuantes.

## [1.0.0] — Versão Base (Disciplina de Computação Gráfica)
- Loop principal em Python/Pygame, janela `1000x650`, 6 estados básicos (`MENU`, `INSTRUCTIONS`, `PLAYING`, `PAUSED`, `GAME_OVER`, `VICTORY`).
- Movimento WASD/setas, 1 tipo de drone perseguidor, 2 coletáveis (`energy` e `bonus`), partículas simples e HUD básico.
