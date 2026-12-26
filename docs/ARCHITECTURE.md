# Arquitetura do Sistema — Neon Escape 2.0

Este documento descreve a arquitetura real do **Neon Escape 2.0**, seus módulos, classes, fluxo de execução, máquina de estados, colisões e persistência.

---

## 1. Visão Geral da Arquitetura

A aplicação segue uma arquitetura modular em camadas leves, com separação clara entre:
- **Entrada e loop:** `main.py`
- **Configuração central:** `settings.py`
- **Orquestração e estado:** `game.py`
- **Domínio / Entidades:** `player.py`, `enemy.py`, `collectible.py`
- **Efeitos e apresentação:** `particles.py`, `ui.py`, `audio.py`
- **Infraestrutura e regras meta:** `storage.py`, `achievements.py`

### Diagrama 1 — Arquitetura Geral

```mermaid
flowchart TB
    subgraph Core["Núcleo de Execução"]
        Main["main.py<br/>Loop 60 FPS + clamp(dt)"]
        Settings["settings.py<br/>Constantes & Presets"]
        Game["game.py<br/>State Machine & Coordinator"]
    end

    subgraph Entities["Entidades de Gameplay"]
        Player["player.py<br/>Player"]
        Enemy["enemy.py<br/>Enemy, BossEnemy, EnemyProjectile"]
        Collectible["collectible.py<br/>Collectible"]
    end

    subgraph Presentation["Apresentação & Feedback"]
        UI["ui.py<br/>UI (9 telas + HUD + Toast)"]
        Particles["particles.py<br/>ParticleSystem"]
        Audio["audio.py<br/>AudioManager (PCM)"]
    end

    subgraph Persistence["Meta & Persistência"]
        Storage["storage.py<br/>SaveManager (JSON)"]
        Achievements["achievements.py<br/>ACHIEVEMENTS & evaluate"]
    end

    Main --> Game
    Settings -.-> Core
    Settings -.-> Entities
    Settings -.-> Presentation
    Game --> Entities
    Game --> Presentation
    Game --> Persistence
    Achievements --> Storage
```

---

## 2. Responsabilidades dos Módulos

| Módulo | Classe(s) Principal(is) | Responsabilidade |
| --- | --- | --- |
| `main.py` | `main()` | Inicializa Pygame, janela 1000×650, `Clock`, limita `dt <= 0.05s` e encerra via `should_quit`. |
| `settings.py` | — | Centraliza dimensões, paleta neon, constantes de física em `px/s`, presets de qualidade e caminhos. |
| `game.py` | `Game` | Coordena os 9 estados, spawning justo, colisões, progressão, chefe, screen shake e flashes. |
| `player.py` | `Player` | Movimento normalizado com `dt`, Dash, Pulso EMP, Escudo, invulnerabilidade, rastro e renderização rotacionada. |
| `enemy.py` | `Enemy`, `BossEnemy`, `EnemyProjectile` | 4 comportamentos de drones (`chaser`, `orbiter`, `dasher`, `interceptor`) + chefe periódico e projéteis radiais. |
| `collectible.py` | `Collectible` | Gerencia os 4 tipos de núcleos (`energy`, `bonus`, `shield`, `overcharge`), flutuação e glow. |
| `particles.py` | `Particle`, `ShockwaveRing`, `FloatingText`, `ParticleSystem` | Pool limitado de partículas com arrasto exponencial dependente de `dt`, ondas expansivas e textos flutuantes. |
| `ui.py` | `UI` | Renderiza Menu, Instruções, Configurações, Conquistas, Estatísticas, HUD, Pausa, Vitória, Game Over e toasts. |
| `audio.py` | `AudioManager` | Sintetiza 17 efeitos sonoros em PCM 16-bit mono via stdlib (`array`, `math`) sem arquivos externos. |
| `storage.py` | `SaveManager` | Leitura/escrita atômica em `data/save_data.json` com validação de tipos e fallback em caso de corrupção. |
| `achievements.py` | `Achievement`, `evaluate_achievements()` | Catálogo declarativo de 10 conquistas e avaliação automática ao fim da partida. |

---

## 3. Ciclo Principal de Execução

### Diagrama 2 — Fluxo do Loop Principal

```mermaid
sequenceDiagram
    participant OS as Sistema / Pygame
    participant M as main.py
    participant G as Game
    participant E as Entidades & Partículas
    participant UI as UI / Tela

    loop Enquanto running == True
        M->>OS: dt = min(0.05, clock.tick(60) / 1000)
        OS-->>M: eventos (QUIT, KEYDOWN)
        M->>G: handle_event(event)
        alt game.should_quit == True
            M->>OS: pygame.quit()
        else Continua
            M->>G: update(dt)
            G->>E: atualizar player, enemies, boss, projectiles, collectibles, particles
            G->>G: checar colisões, spawn, progressão e condições de fim
            M->>G: draw(screen)
            G->>UI: desenhar cenário 3 camadas + entidades + HUD/overlay + toast
            M->>OS: pygame.display.flip()
        end
    end
```

---

## 4. Máquina de Estados

### Diagrama 3 — Diagrama de Estados (`Game.state`)

```mermaid
stateDiagram-v2
    [*] --> MENU
    MENU --> PLAYING : ENTER em Iniciar
    MENU --> INSTRUCTIONS : I ou ENTER
    MENU --> SETTINGS : S ou ENTER
    MENU --> ACHIEVEMENTS : A ou ENTER
    MENU --> STATS : E ou ENTER
    MENU --> [*] : ESC

    INSTRUCTIONS --> MENU : ESC
    INSTRUCTIONS --> PLAYING : ENTER

    ACHIEVEMENTS --> MENU : ESC
    STATS --> MENU : ESC
    SETTINGS --> MENU : ESC (vindo do menu)
    SETTINGS --> PAUSED : ESC (vindo da pausa)

    PLAYING --> PAUSED : ESC
    PAUSED --> PLAYING : ESC
    PAUSED --> PLAYING : R (reiniciar)
    PAUSED --> SETTINGS : S
    PAUSED --> MENU : M

    PLAYING --> VICTORY : score >= 1500 ou elapsed >= 75s
    PLAYING --> GAME_OVER : lives <= 0 ou energy <= 0

    VICTORY --> PLAYING : ENTER
    VICTORY --> MENU : ESC
    GAME_OVER --> PLAYING : ENTER
    GAME_OVER --> MENU : ESC
```

---

## 5. Interação Entre Módulos

### Diagrama 4 — Interação em Tempo de Execução

```mermaid
flowchart LR
    Input["Teclado"] --> Game["Game.handle_event"]
    Game -->|Dash / EMP| Player["Player"]
    Game -->|Tocar SFX| Audio["AudioManager"]
    Game -->|Atualizar| Enemy["Enemy / BossEnemy"]
    Game -->|Coletar| Collectible["Collectible"]
    Game -->|Emitir VFX| Particles["ParticleSystem"]
    Game -->|Persistir| Storage["SaveManager"]
    Game -->|Avaliar| Achievements["achievements.py"]
    Achievements -->|Unlock| Storage
    Achievements -->|Toast| UI["UI"]
    Game -->|Renderizar| UI
```

---

## 6. Sistema de Entidades

### Diagrama 5 — Classes de Entidades e Serviços

```mermaid
classDiagram
    class Player {
        +Vector2 pos
        +Rect rect
        +Vector2 facing
        +int lives
        +float energy
        +int score
        +float dash_timer
        +float dash_cooldown
        +float emp_cooldown
        +float shield_timer
        +try_dash(move_dir) bool
        +try_emp() bool
        +hit() str
        +update(keys, dt)
        +draw(surface, glow)
    }

    class Enemy {
        +str kind
        +Vector2 pos
        +Rect rect
        +float base_speed
        +float stun_timer
        +knockback(origin, force, stun)
        +update(target, dt)
        +draw(surface, glow)
    }

    class BossEnemy {
        +int hp
        +int max_hp
        +float fire_timer
        +bool alive
        +take_damage(amount) bool
        +update(target, dt) list~EnemyProjectile~
        +draw(surface, glow)
    }

    class EnemyProjectile {
        +Vector2 pos
        +Vector2 velocity
        +bool alive
        +update(dt)
        +draw(surface, glow)
    }

    class Collectible {
        +str kind
        +Rect rect
        +float timer
        +relocate()
        +update(dt)
        +draw(surface, glow)
    }

    BossEnemy ..> EnemyProjectile : gera
```

---

## 7. Fluxo de Colisões

### Diagrama 6 — Detecção e Resposta de Colisões

```mermaid
flowchart TD
    Start["Frame Update (PLAYING)"] --> ECheck{"enemy.rect.colliderect(player.rect)?"}
    ECheck -->|Sim| Hit["outcome = player.hit()"]
    Hit -->|blocked| Block["Escudo absorve<br/>knockback + som shield_block"]
    Hit -->|damaged| Dmg["-1 vida, -24 energia<br/>reset combo, shake, flash, knockback"]
    Hit -->|ignored| Next1["Ignora (invulnerável)"]
    ECheck -->|Não| BCheck

    Block --> BCheck
    Dmg --> BCheck
    Next1 --> BCheck

    BCheck{"boss/projétil colide com player?"}
    BCheck -->|Sim| BHit["player.hit() (+1 dano no boss se escudo)"]
    BCheck -->|Não| CCheck
    BHit --> CCheck

    CCheck{"item.rect.colliderect(player.rect)?"}
    CCheck -->|Sim| Collect["combo = min(5, combo + 1)<br/>energy / bonus / shield / overcharge<br/>+ partículas + relocate()"]
    CCheck -->|Não| Done["Fim das colisões"]
    Collect --> Done
```

---

## 8. Progressão do Jogador

### Diagrama 7 — Progressão de Fase, Dificuldade e Recompensas

```mermaid
flowchart LR
    Start["Fase 1 (0s)<br/>3 Perseguidores"] --> L2["Fase 2 (15s)<br/>+ Sentinela Orbital"]
    L2 --> L3["Fase 3 (30s)<br/>+ Investidor (Dash)"]
    L3 --> Boss["32s: Drone Colosso!<br/>Rajadas radiais<br/>+500 pts ao derrotar"]
    Boss --> L4["Fase 4+ (45s–75s)<br/>+ Interceptador Preditivo<br/>Spawn mais rápido"]
    L4 --> End{"Condição de Fim"}
    End -->|score >= 1500 ou t >= 75s| Win["VITÓRIA + Recorde + Conquistas"]
    End -->|lives <= 0 ou energy <= 0| Lose["GAME OVER + Telemetria + Conquistas"]
```

---

## 9. Persistência Segura

O `SaveManager` (`storage.py`) armazena dados em `data/save_data.json`:
- **Escrita atômica:** grava em `save_data.json.tmp` e substitui via `os.replace()`.
- **Mesclagem profunda (`_deep_merge`):** novas chaves em versões futuras não quebram saves antigos.
- **Recuperação de erro:** JSON inválido ou ilegível retorna `default_save_data()` sem travar o jogo.
