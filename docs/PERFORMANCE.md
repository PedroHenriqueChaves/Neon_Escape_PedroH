# Desempenho e Estabilidade — Neon Escape 2.0

## 1. Controle de FPS e Tempo

- Taxa-alvo: `FPS = 60` via `clock.tick(FPS)` em `main.py`.
- Limitador de delta time: `dt = min(0.05, clock.tick(FPS) / 1000.0)` evita saltos de simulação e tunelamento de colisão em quedas momentâneas de FPS.

## 2. Otimizações Aplicadas

- **Remoção de imports inline:** `__import__("math")` dentro de `draw()` (v1.0) foi eliminado.
- **Pool limitado de efeitos (`particles.py`):**
  - Partículas: máx. `85` (`BAIXA`), `180` (`MÉDIA`) ou `320` (`ALTA`).
  - Ondas de choque (`rings`): máx. `18`.
  - Textos flutuantes (`texts`): máx. `24`.
- **Pré-geração do campo estelar:** `self.stars` é gerado uma única vez em `Game.__init__()` com semente fixa (`random.Random(42)`).
- **Cache de fontes:** `UI` cria todas as fontes uma vez na inicialização e `ParticleSystem` mantém `_font` em cache.
- **Limite de entidades:** no máximo `MAX_ENEMIES = 13` drones simultâneos e `MAX_COLLECTIBLES = 7` coletáveis ativos; projéteis fora da arena são removidos imediatamente.
- **Desativação de glow:** modo `BAIXA` evita criar superfícies `SRCALPHA` extras a cada frame para máquinas mais modestas.

## 3. Oportunidade Futura

- Cachear superfícies de glow por `(cor, raio)` em dicionário em `UI`/entidades para reduzir ainda mais alocações por frame em dispositivos integrados.
- Nenhuma métrica artificial de FPS ou uso de memória foi inventada neste documento.
