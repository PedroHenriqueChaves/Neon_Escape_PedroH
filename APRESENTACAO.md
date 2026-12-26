# Apresentação — Neon Escape 2.0

Roteiro atualizado para apresentação técnica e demonstração de portfólio.

## Slide 1 — NEON ESCAPE 2.0
- Jogo 2D de arcade e sobrevivência em Python 3 + Pygame 2.6.1.
- Zero assets externos: gráficos e áudio 100% gerados por código.
- Evoluído de projeto acadêmico de Computação Gráfica para portfólio de engenharia de software.

## Slide 2 — Conceito e objetivo
- Cidade futurista com identidade visual neon de alto contraste.
- Vitória: atingir **1.500 pontos** OU sobreviver por **75 segundos**.
- Derrota: vidas ou energia em zero.

## Slide 3 — Gameplay e habilidades
- **Dash (`ESPAÇO`/`SHIFT`):** impulso com rastro e invulnerabilidade breve.
- **Pulso EMP (`E`/`Q`):** neutraliza drones próximos, limpa projéteis e fere o chefe.
- **Escudo temporário** e **Sobrecarga** (zera cooldowns).
- Sistema de combo multiplicador (`x1` a `x5`).

## Slide 4 — Inimigos e Chefe
- Perseguidor (`chaser`), Sentinela Orbital (`orbiter`), Investidor (`dasher` com telegraph) e Interceptador preditivo (`interceptor`).
- **Drone Colosso:** chefe periódico com barra de vida, disparos radiais e recompensa de `+500 pts`.

## Slide 5 — Arquitetura modular
- `main.py` — loop principal com clamp de `dt`.
- `game.py` — máquina de 9 estados e orquestração.
- `player.py`, `enemy.py`, `collectible.py` — entidades.
- `particles.py` — partículas, ondas de choque e textos flutuantes.
- `ui.py` — 9 telas completas, HUD e toasts.
- `audio.py` — síntese PCM procedural (17 SFX).
- `storage.py` — persistência JSON atômica.
- `achievements.py` — 10 conquistas.
- `settings.py` — constantes centralizadas.

## Slide 6 — Técnicas de Computação Gráfica
- Primitivas 2D e rotação vetorial da nave.
- Composição em 3 camadas com paralaxe (estrelas, prédios, grade).
- Glow `SRCALPHA` configurável (`BAIXA`/`MEDIA`/`ALTA`).
- Pool limitado de partículas com arrasto exponencial por `delta time`.
- Acessibilidade: redução de flashes e tremor de tela.

## Slide 7 — Qualidade, testes e CI
- Suíte headless `tests/test_neon_escape.py`: **10/10 testes aprovados em 0.903s**.
- Pipeline GitHub Actions (`.github/workflows/ci.yml`) em Python 3.11 e 3.12.
- 16 screenshots reais e GIF real de gameplay gerados por `scripts/capture_media.py`.

## Slide 8 — Documentação e Portfólio
- `README.md` como landing page profissional.
- Pasta `docs/` com 11 documentos técnicos e **7 diagramas Mermaid**.
- `EVOLUCAO.md`, `TESTES.md` e `CREDITOS.md` transparentes e alinhados ao código real.

## Slide 9 — Desenvolvedor
- **Pedro Henrique Chaves Queiroga Santos**
- GitHub: https://github.com/PedroHenriqueChaves
