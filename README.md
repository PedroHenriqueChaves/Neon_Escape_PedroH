<div align="center">

# NEON ESCAPE 2.0

### Arcade de Sobrevivência 2D em Python & Pygame

**Colete núcleos, domine Dash e Pulso EMP, sobreviva a drones com IA distinta e enfrente o Drone Colosso em uma cidade futurista.**

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6.1-00CC66?style=for-the-badge&logo=python&logoColor=white)](https://www.pygame.org/docs/)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/Testes-10%2F10%20Passando-success?style=for-the-badge)](docs/TESTING.md)
[![Architecture](https://img.shields.io/badge/Arquitetura-Modular%20OOP-FF3AB2?style=for-the-badge)](docs/ARCHITECTURE.md)

<br />

<img src="docs/assets/gifs/gameplay_demo.gif" alt="Demonstração real de gameplay do Neon Escape 2.0" width="760" />

<br />

[Documentação](docs/README.md) · [Arquitetura](docs/ARCHITECTURE.md) · [Gameplay](docs/GAMEPLAY.md) · [Instalação](docs/INSTALLATION.md) · [Computação Gráfica](docs/GRAPHICS.md) · [Testes](docs/TESTING.md) · [Roadmap](docs/ROADMAP.md)

</div>

---

## 1. Apresentação do Projeto

**Neon Escape 2.0** é um jogo arcade de sobrevivência 2D desenvolvido em **Python** e **Pygame**, nascido como projeto acadêmico de **Computação Gráfica** e evoluído para demonstrar práticas de engenharia de software ponta a ponta: arquitetura modular orientada a objetos, física baseada em `delta time`, sintetização procedural de áudio, persistência resiliente em JSON, testes automatizados headless e integração contínua via GitHub Actions.

- **Objetivo do jogador:** atingir **1.500 pontos** ou sobreviver por **75 segundos** em uma arena neon progressiva, enfrentando 4 arquétipos de drones e o chefe periódico **Drone Colosso**.
- **Experiência desejada:** partidas curtas, intensas, com resposta imediata de controles, leitura visual clara em alto contraste e progressão recompensadora (combo, recordes, estatísticas e 10 conquistas).
- **Diferenciais técnicos:** zero dependências além de `pygame==2.6.1`, zero assets externos (gráficos e efeitos sonoros 100% gerados por código), pool limitado de partículas e modos de acessibilidade (redução de flashes e tremor de tela).

---

## 2. Demonstração Visual

Todas as imagens abaixo foram capturadas diretamente da execução do motor gráfico do **Neon Escape 2.0**.

| Menu Principal | Instruções |
| :---: | :---: |
| ![Menu Principal](docs/assets/screenshots/01_menu_principal.png) | ![Instruções](docs/assets/screenshots/02_instrucoes.png) |

| Gameplay Geral | Jogador em Movimento (Dash & Rastro) |
| :---: | :---: |
| ![Gameplay Geral](docs/assets/screenshots/03_gameplay_geral.png) | ![Jogador em Movimento](docs/assets/screenshots/04_jogador_movimento.png) |

| Inimigos em Perseguição | Coleta de Energia |
| :---: | :---: |
| ![Inimigos em Perseguição](docs/assets/screenshots/05_inimigos_perseguicao.png) | ![Coleta de Energia](docs/assets/screenshots/06_coleta_energia.png) |

| Sistema de Pontuação & Combo | HUD Completo & Escudo |
| :---: | :---: |
| ![Sistema de Pontuação](docs/assets/screenshots/07_sistema_pontuacao.png) | ![HUD Completo](docs/assets/screenshots/08_hud_completo.png) |

| Habilidades Especiais (Pulso EMP) | Batalha contra o Drone Colosso |
| :---: | :---: |
| ![Habilidades Especiais](docs/assets/screenshots/09_habilidades_especiais.png) | ![Batalha contra Chefe](docs/assets/screenshots/10_batalha_chefe.png) |

| Tela de Pausa | Configurações & Acessibilidade |
| :---: | :---: |
| ![Pausa](docs/assets/screenshots/11_pausa.png) | ![Configurações](docs/assets/screenshots/12_configuracoes.png) |

| Conquistas (10) | Estatísticas & Histórico |
| :---: | :---: |
| ![Conquistas](docs/assets/screenshots/13_conquistas.png) | ![Estatísticas](docs/assets/screenshots/16_estatisticas.png) |

| Vitória | Game Over |
| :---: | :---: |
| ![Vitória](docs/assets/screenshots/15_vitoria.png) | ![Game Over](docs/assets/screenshots/14_game_over.png) |

---

## 3. Funcionalidades Implementadas

### Gameplay
- Movimentação em 8 direções com normalização vetorial e rotação suave da nave.
- **Dash (`ESPAÇO` / `SHIFT`)** com invulnerabilidade breve, custo de energia, rastro neon e cooldown.
- **Pulso EMP (`E` / `Q`)** com onda de choque circular que neutraliza drones próximos, limpa projéteis e causa dano ao chefe.
- **Escudo temporário** capaz de absorver um impacto completo com knockback.
- **4 tipos de coletáveis:** Energia (verde), Bônus (amarelo), Escudo (ciano) e Sobrecarga (violeta).
- **4 arquétipos de inimigos:** Perseguidor (`chaser`), Sentinela Orbital (`orbiter`), Investidor com telegraph (`dasher`) e Interceptador preditivo (`interceptor`).
- **Chefe periódico (`Drone Colosso`)** com barra de vida própria, rajadas radiais de projéteis e recompensa de `+500 pts`.
- **Progressão de dificuldade** em até 8 fases (a cada 15 segundos), com spawn seguro afastado do jogador.
- **Sistema de combo multiplicador** (`x1` até `x5`) com janela de decaimento visual no HUD.

### Interface & Experiência
- **9 estados completos:** Menu Principal, Instruções, Configurações, Conquistas, Estatísticas, Jogando, Pausado, Game Over e Vitória.
- Notificações não bloqueantes (*toasts*) ao desbloquear conquistas.
- **Acessibilidade:** redução de flashes e redução de tremor de tela.
- **Qualidade gráfica configurável:** `BAIXA`, `MÉDIA` e `ALTA` (controla limite de partículas, glow, estrelas e prédios).

### Engenharia & Sistemas
- **Áudio procedural (`audio.py`):** 17 efeitos sonoros sintetizados em memória via `array` + `math` + `pygame.mixer.Sound`, com fallback silencioso para ambientes sem áudio.
- **Persistência resiliente (`storage.py`):** salvamento atômico em `data/save_data.json` com recuperação automática caso o arquivo esteja corrompido.
- **Conquistas (`achievements.py`):** 10 conquistas avaliadas por regras declarativas.
- **CI automatizado (`.github/workflows/ci.yml`):** verificação de sintaxe e testes headless em Python 3.11 e 3.12.

---

## 4. Tecnologias Utilizadas

| Tecnologia | Papel no Projeto | Por que foi escolhida |
| --- | --- | --- |
| **Python 3.11 / 3.12** | Linguagem principal | Sintaxe clara, excelente suporte a OOP e tipagem gradual (`from __future__ import annotations`). |
| **Pygame 2.6.1** | Motor 2D, eventos e áudio | Controle direto do loop de jogo, primitivas vetoriais, `pygame.Rect`, `Vector2` e `mixer`. |
| **stdlib (`json`, `os`, `math`, `array`, `unittest`)** | Persistência, áudio procedural e testes | Zero dependências extras, portabilidade imediata e instalação simples. |
| **GitHub Actions** | Integração Contínua (CI) | Valida sintaxe e execução dos testes headless a cada push e pull request. |
| **Mermaid** | Diagramas técnicos | Documentação versionável diretamente no GitHub sem imagens estáticas obsoletas. |

---

## 5. Arquitetura

O projeto adota uma separação clara de responsabilidades entre loop principal, orquestrador de estados, entidades, efeitos, áudio, persistência e interface:

```mermaid
flowchart TD
    Main["main.py<br/>(Loop Principal + Clamp de dt)"] --> Game["game.py<br/>(Máquina de Estados & Simulação)"]
    Game --> Player["player.py<br/>(Nave, Dash, EMP, Escudo)"]
    Game --> Enemy["enemy.py<br/>(4 Arquétipos + Drone Colosso)"]
    Game --> Collectible["collectible.py<br/>(4 Núcleos Coletáveis)"]
    Game --> Particles["particles.py<br/>(Partículas, Ondas, Textos)"]
    Game --> UI["ui.py<br/>(9 Telas, HUD, Toasts)"]
    Game --> Audio["audio.py<br/>(Síntese PCM Procedural)"]
    Game --> Storage["storage.py<br/>(Persistência JSON Atômica)"]
    Game --> Achievements["achievements.py<br/>(10 Conquistas)"]
    Settings["settings.py<br/>(Constantes Centralizadas)"] -.-> Main
    Settings -.-> Game
    Settings -.-> Player
    Settings -.-> Enemy
    Settings -.-> UI
```

Veja os **7 diagramas técnicos completos** em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 6. Instalação e Execução

### Pré-requisitos
- Python 3.11 ou 3.12
- `pip`

### Passo a passo (Windows PowerShell)

```powershell
git clone https://github.com/PedroHenriqueChaves/Neon_Escape_PedroH.git
cd Neon_Escape_PedroH
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

### Linux / macOS

```bash
git clone https://github.com/PedroHenriqueChaves/Neon_Escape_PedroH.git
cd Neon_Escape_PedroH
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Para detalhes e solução de problemas, consulte [docs/INSTALLATION.md](docs/INSTALLATION.md).

---

## 7. Controles

| Tecla | Contexto | Ação |
| --- | --- | --- |
| `WASD` / `Setas` | Jogando | Movimentar a nave |
| `ESPAÇO` / `SHIFT` | Jogando | Executar **Dash** (12 energia, cooldown 1.35s) |
| `E` / `Q` | Jogando | Disparar **Pulso EMP** (28 energia, cooldown 7.0s) |
| `ESC` | Jogando | Pausar partida |
| `ESC` / `R` / `S` / `M` | Pausado | Continuar / Reiniciar / Configurações / Menu |
| `Setas` / `ENTER` | Menu / Config. | Navegar e confirmar opções |
| `I` / `A` / `E` | Menu | Abrir Instruções / Conquistas / Estatísticas |
| `ENTER` / `ESC` | Vitória / Game Over | Jogar novamente / Voltar ao menu |

---

## 8. Computação Gráfica

O visual neon do jogo é renderizado integralmente por código usando:
1. **Primitivas geométricas 2D:** círculos, retângulos arredondados, linhas, polígonos rotacionados.
2. **Transformações trigonométricas:** rotação da nave pelo vetor direção e pulso de escala senoidal.
3. **Composição em 3 planos com paralaxe:** campo estelar, horizonte de prédios e grade em movimento.
4. **Iluminação glow aditiva simulada:** superfícies `SRCALPHA` ao redor de jogador, drones, coletáveis e chefe (desativáveis em qualidade `BAIXA`).
5. **Sistema de partículas com arrasto exponencial:** decaimento independente de FPS via `math.exp(-drag * dt)`, ondas de choque e textos flutuantes.

Detalhes técnicos em [docs/GRAPHICS.md](docs/GRAPHICS.md).

---

## 9. Testes e Qualidade

O repositório possui uma suíte automatizada com **10 testes unitários e de integração headless** em [tests/test_neon_escape.py](tests/test_neon_escape.py):

```bash
python -m compileall -q main.py settings.py game.py player.py enemy.py collectible.py particles.py ui.py storage.py audio.py achievements.py tests
python -m unittest discover -s tests -v
```

**Resultado da última execução local (Python 3.12.10, Pygame 2.6.1):** `Ran 10 tests in 0.903s — OK`.

Veja a estratégia completa e o checklist manual em [docs/TESTING.md](docs/TESTING.md) e [TESTES.md](TESTES.md).

---

## 10. Estrutura do Projeto

```text
Neon_Escape_PedroH/
├── .github/workflows/ci.yml      # Pipeline de CI (compileall + unittest)
├── docs/
│   ├── README.md                 # Índice da documentação
│   ├── ARCHITECTURE.md           # Arquitetura e 7 diagramas Mermaid
│   ├── GAMEPLAY.md               # Regras, inimigos, habilidades e conquistas
│   ├── INSTALLATION.md           # Guia detalhado de instalação
│   ├── TECHNICAL_DESIGN.md       # Decisões técnicas e problemas resolvidos
│   ├── GRAPHICS.md               # Técnicas de Computação Gráfica
│   ├── TESTING.md                # Estratégia e resultados de testes
│   ├── PERFORMANCE.md            # Delta time, pools e otimizações
│   ├── CHANGELOG.md              # Histórico de mudanças (v1.0 -> v2.0)
│   ├── CONTRIBUTING.md           # Guia de contribuição
│   ├── ROADMAP.md                # Implementado, em andamento e planejado
│   ├── FAQ.md                    # Perguntas frequentes
│   └── assets/
│       ├── screenshots/          # 16 capturas reais do jogo
│       └── gifs/gameplay_demo.gif
├── scripts/
│   └── capture_media.py          # Script reprodutível de captura de mídia
├── tests/
│   └── test_neon_escape.py       # Suíte automatizada headless
├── main.py                       # Loop principal e inicialização
├── settings.py                   # Constantes centralizadas
├── game.py                       # Controlador e máquina de estados
├── player.py                     # Jogador, Dash, EMP e Escudo
├── enemy.py                      # Arquétipos de drones + Drone Colosso
├── collectible.py                # 4 tipos de núcleos coletáveis
├── particles.py                  # Partículas, ondas de choque e textos
├── ui.py                         # 9 telas, HUD e notificações toast
├── storage.py                    # Persistência JSON atômica
├── audio.py                      # Sintetizador PCM procedural
├── achievements.py               # Catálogo e avaliador de conquistas
├── requirements.txt              # Dependências (pygame==2.6.1)
├── EVOLUCAO.md                   # Marcos de evolução do projeto
├── TESTES.md                     # Plano de testes funcionais
├── CREDITOS.md                   # Autoria, referências e uso de IA
└── APRESENTACAO.md               # Roteiro de apresentação
```

---

## 11. Roadmap

- **Implementado (v2.0):** Dash, Pulso EMP, Escudo, 4 arquétipos de inimigos, Drone Colosso, 4 coletáveis, combos, 9 telas de UI, áudio procedural, persistência JSON, 10 conquistas, acessibilidade, qualidade gráfica configurável, testes headless e CI.
- **Em planejamento:** suporte a controle/gamepad, modo infinito pós-vitória, trilha sonora procedural em camadas e ranking local com apelidos.

Acompanhe todos os detalhes em [docs/ROADMAP.md](docs/ROADMAP.md).

---

## 12. Créditos e Declaração de IA

Consulte [CREDITOS.md](CREDITOS.md) para a lista completa de referências técnicas estudadas e a declaração transparente de uso de ferramentas de IA como apoio ao desenvolvimento, revisão e documentação.

---

## 13. Desenvolvedor

**Pedro Henrique Chaves Queiroga Santos**

Projeto desenvolvido para demonstrar competências em **Python**, **Pygame**, **Programação Orientada a Objetos**, **Arquitetura Modular**, **Computação Gráfica 2D**, **Desenvolvimento de Jogos**, **Testes Automatizados** e **Git / GitHub**.

- GitHub: [github.com/PedroHenriqueChaves](https://github.com/PedroHenriqueChaves)
- Repositório: [Neon_Escape_PedroH](https://github.com/PedroHenriqueChaves/Neon_Escape_PedroH)
