# Guia de Gameplay — Neon Escape 2.0

## 1. Objetivo e Regras

Você pilota uma nave de fuga em uma arena neon. Seu objetivo é **atingir 1.500 pontos** ou **sobreviver por 75 segundos**. A derrota ocorre se suas **vidas** ou **energia** chegarem a zero.

![Gameplay Geral](assets/screenshots/03_gameplay_geral.png)

## 2. Controles

| Tecla | Ação | Detalhes |
| --- | --- | --- |
| `WASD` / `Setas` | Movimentação | 8 direções com vetor normalizado (`310 px/s`). |
| `ESPAÇO` / `SHIFT` | Dash | Impulso rápido (`860 px/s`), `0.17s` de duração, invulnerabilidade breve, custo `12` energia, cooldown `1.35s`. |
| `E` / `Q` | Pulso EMP | Onda circular (`195 px`), neutraliza drones próximos, limpa projéteis e causa `1` dano ao chefe. Custo `28` energia, cooldown `7.0s`. |
| `ESC` | Pausar / Voltar | Abre overlay de pausa ou retorna ao menu. |
| `R` (na pausa) | Reiniciar | Começa nova partida imediatamente. |

## 3. Habilidades Especiais em Ação

![Habilidades Especiais](assets/screenshots/09_habilidades_especiais.png)

## 4. Coletáveis

| Núcleo | Cor / Forma | Efeito |
| --- | --- | --- |
| **Energia** | Verde (círculo) | `+24` energia e `+100 × combo` pontos. |
| **Bônus** | Amarelo (losango) | `+250 × combo` pontos. |
| **Escudo** | Ciano (hexágono) | Absorve 1 impacto completo (`12s`) e `+120 × combo` pontos. |
| **Sobrecarga** | Violeta (triângulo) | Zera cooldowns de Dash e EMP, `+12` energia e `+180 × combo` pontos. |

![Coleta de Energia](assets/screenshots/06_coleta_energia.png)

## 5. Inimigos e Chefe

| Arquétipo | Cor / Forma | Comportamento |
| --- | --- | --- |
| **Perseguidor** (`chaser`) | Vermelho (quadrado + X) | Persegue o jogador com oscilação senoidal. |
| **Sentinela** (`orbiter`) | Violeta (losango) | Orbita tangencialmente cercando o jogador. |
| **Investidor** (`dasher`) | Laranja (triângulo) | Para, carrega com anel amarelo (*telegraph*) e avança em alta velocidade. |
| **Interceptador** (`interceptor`) | Magenta (hexágono) | Mira `68 px` à frente da direção da nave. |
| **Drone Colosso** (`BossEnemy`) | Magenta/Ouro (octógono) | Surge aos `32s`. Dispara rajadas radiais de 8 projéteis. Derrotá-lo rende `+500 pts`, `+35` energia e 1 núcleo de Escudo. |

![Batalha contra o Drone Colosso](assets/screenshots/10_batalha_chefe.png)

## 6. Combo, HUD e Progressão

- Cada coleta consecutiva dentro de `4.2s` aumenta o multiplicador de **`x1` até `x5`**.
- Sofrer dano reinicia o combo para `x1`.
- A fase sobe a cada `15s` (até Fase 8), liberando novos tipos de inimigos e reduzindo o intervalo de spawn.

![HUD Completo](assets/screenshots/08_hud_completo.png)

## 7. Conquistas (10)

| Conquista | Requisito |
| --- | --- |
| **Primeira Fuga** | Complete uma partida |
| **Caçador de Núcleos** | Alcance 500 pontos em uma partida |
| **Mestre Neon** | Alcance 1.500 pontos em uma partida |
| **Fluxo Perfeito** | Atinja combo x4 ou superior |
| **Velocidade da Luz** | Use o Dash 10 vezes no total |
| **Pulso Tecnológico** | Neutralize 5 drones com EMP no total |
| **Caçador de Chefes** | Derrote o Drone Colosso |
| **Sobrevivente** | Vença uma partida sobrevivendo ao tempo |
| **Intocável** | Vença sem perder nenhuma vida |
| **Veterano da Cidade** | Dispute 5 partidas no total |

![Tela de Conquistas](assets/screenshots/13_conquistas.png)
