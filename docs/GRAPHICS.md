# Computação Gráfica — Neon Escape 2.0

O **Neon Escape 2.0** aplica múltiplas técnicas de Computação Gráfica 2D usando exclusivamente primitivas e superfícies do Pygame.

## 1. Composição por Camadas

A cada frame, `Game.draw()` compõe a cena na seguinte ordem (do fundo para o topo):
1. **Fundo base (`BG`)** — azul-marinho profundo `(7, 10, 24)` para máximo contraste neon.
2. **Camada 1 — Campo estelar em paralaxe** — estrelas determinísticas (`random.Random(42)`) em velocidades variadas.
3. **Camada 2 — Horizonte urbano** — prédios estilizados com janelas acesas rolando mais devagar que a grade.
4. **Camada 3 — Grade neon da arena** — linhas verticais/horizontais em movimento e borda reativa (ciano no jogo normal, magenta durante o chefe).
5. **Coletáveis e projéteis** — com halos `SRCALPHA` opcionais.
6. **Inimigos e Drone Colosso** — silhuetas distintas por arquétipo + anéis de aviso (*telegraph*).
7. **Jogador e rastro** — polígono rotacionado na direção do movimento + aura + bolha de escudo.
8. **Sistema de partículas** — ondas de choque, partículas com fade/glow e textos flutuantes.
9. **HUD / Overlays** — barra superior limpa, painéis translúcidos e notificações *toast*.
10. **Pós-efeitos de tela** — flash colorido de dano/nível e deslocamento de *screen shake* (ambos desativáveis em acessibilidade).

## 2. Transformações Geométricas e Animação

- **Rotação vetorial da nave (`player.py`):** os vértices locais do polígono são rotacionados por `angle = math.atan2(self.facing.y, self.facing.x)` usando matriz 2D (`cos`/`sin`).
- **Escala senoidal:** `pulse = 1.0 + 0.08 * math.sin(self.anim_time * 7.5)` cria respiração visual viva no jogador e nos coletáveis.
- **Ondas de choque (`ShockwaveRing`):** easing cúbico `1 - (1 - progress)^3` para expansão rápida e desaceleração natural.
- **Arrasto exponencial (`Particle`):** `velocity *= math.exp(-drag * dt)`.

## 3. Silhuetas e Contraste

Para acessibilidade e leitura rápida mesmo no caos:
- **Jogador:** ciano (nave triangular apontada) — violeta durante Dash.
- **Energia:** verde (círculo) | **Bônus:** amarelo (losango) | **Escudo:** ciano (hexágono) | **Sobrecarga:** violeta (triângulo).
- **Perseguidor:** vermelho (quadrado com X) | **Sentinela:** violeta (losango) | **Investidor:** laranja (triângulo com anel de carga) | **Interceptador:** magenta (hexágono rotativo) | **Chefe:** octógono magenta/ouro giratório.

![Jogador em Movimento](assets/screenshots/04_jogador_movimento.png)

## 4. Qualidade Gráfica Configurável

| Preset | Limite de Partículas | Glow (`SRCALPHA`) | Estrelas | Prédios |
| --- | :---: | :---: | :---: | :---: |
| `BAIXA` | 85 | Desativado | 28 | 10 |
| `MEDIA` | 180 | Ativado | 52 | 14 |
| `ALTA` | 320 | Ativado | 84 | 16 |
