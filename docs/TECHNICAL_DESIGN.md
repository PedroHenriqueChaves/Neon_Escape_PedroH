# Design Técnico — Neon Escape 2.0

## 1. Por que Python e Pygame?

- **Python** oferece legibilidade, prototipagem rápida, tipagem gradual (`from __future__ import annotations`) e uma biblioteca padrão robusta (`json`, `os`, `math`, `array`, `unittest`).
- **Pygame 2.6.1** expõe controle direto sobre o loop principal, eventos, `Surface`, `Rect`, `Vector2`, `mixer` e renderização 2D por primitivas, ideal para projetos de Computação Gráfica e arquitetura arcade sem overhead de motores pesados.

## 2. Decisões Arquiteturais

### 2.1 Zero Assets Externos
Tanto os gráficos quanto os **17 efeitos sonoros** são gerados proceduralmente em código:
- Gráficos: primitivas geométricas com camadas, glow `SRCALPHA`, partículas e trilhas.
- Áudio (`audio.py`): ondas senoidais, triangulares, serra, quadradas e acordes sintetizados em PCM 16-bit mono via `array` + `math`.
- Benefício: repositório leve, zero problemas de licenciamento de terceiros e execução imediata após `pip install pygame`.

### 2.2 Delta Time Real (`px/s`) e Clamp
Na v1.0, jogador e inimigos se moviam em pixels fixos por frame (`self.rect.x += round(velocity.x)`). Na v2.0:
- Todas as velocidades foram convertidas para **pixels/segundo** (`PLAYER_SPEED = 310.0`, `PLAYER_DASH_SPEED = 860.0`).
- `main.py` aplica `dt = min(MAX_DT, clock.tick(FPS) / 1000.0)` com `MAX_DT = 0.05s`, evitando saltos físicos se a janela travar ou for arrastada.
- O arrasto de partículas usa `math.exp(-self.drag * dt)` para ser matematicamente consistente em qualquer framerate.

### 2.3 Encerramento Limpo
Na v1.0, pressionar `ESC` no menu chamava `pygame.quit(); raise SystemExit` dentro de `game.handle_event()`. Na v2.0, `Game` sinaliza `self.should_quit = True` e deixa `main.py` encerrar o loop de forma previsível — facilitando testes automatizados.

### 2.4 Colisões e Spawn Justo
- **Empurrão (`knockback`) em vez de teleporte:** na v1.0, sofrer dano teleportava o jogador para o centro da tela, onde ele podia cair imediatamente em outro inimigo. Na v2.0, o inimigo é repelido e atordoado brevemente enquanto o jogador ganha `1.4s` de invulnerabilidade.
- **Zona segura de spawn (`SAFE_SPAWN_DISTANCE = 155 px`):** novos drones nunca nascem colados no jogador.

### 2.5 Persistência Atômica e Resiliente (`storage.py`)
- Salva em `data/save_data.json.tmp` e troca via `os.replace()` para evitar corrupção por queda abrupta.
- Se o arquivo JSON estiver corrompido ou com chaves ausentes, faz fallback seguro para `default_save_data()`.

### 2.6 Acessibilidade e Qualidade Gráfica
- Opções em tempo real para **reduzir flashes**, **reduzir tremor de tela**, **mudo**, **volume** e preset de qualidade (`low`, `medium`, `high`).

## 3. Problemas da v1.0 Resolvidos na v2.0

| Problema identificado na auditoria v1.0 | Solução aplicada na v2.0 |
| --- | --- |
| Movimento dependente de FPS (`px/frame`) | Física escalada por `dt` em `px/s` + clamp `MAX_DT = 0.05s`. |
| `__import__("math").sin(...)` dentro de `draw()` | Import estático `import math` no topo dos módulos. |
| `raise SystemExit` dentro de `Game.handle_event()` | Flag `self.should_quit = True` tratada em `main.py`. |
| Teleporte central após dano | `knockback()` no inimigo + invulnerabilidade temporária. |
| Pool de partículas ilimitado | Limite configurável por qualidade (`85` / `180` / `320`). |
| Sem áudio, persistência ou conquistas | Adicionados `audio.py`, `storage.py` e `achievements.py`. |
| Apenas 1 tipo de inimigo | 4 arquétipos de drones + chefe periódico `Drone Colosso`. |
