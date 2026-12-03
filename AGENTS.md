# AGENTS.md — Neon Escape

## Contexto
Jogo 2D em Python/Pygame. Preserve arquitetura, loop principal, controles, assets e compatibilidade declarados em requirements.txt.

## Gameplay e arquitetura
- Leia main.py, game.py, settings.py e os módulos envolvidos antes de alterar o loop.
- Preserve a separação entre player, enemy, collectible, particles e UI.
- Não introduza bloqueios, sleeps ou I/O síncrono no game loop.
- Use delta time para movimento e animações dependentes de tempo; mantenha colisões e limites de tela previsíveis.
- Centralize constantes em settings.py quando isso seguir o padrão existente.
- Evite dependências novas sem justificativa e não inclua assets de terceiros sem licença/créditos.

## Design e experiência
- Mantenha identidade visual consistente com o tema neon do jogo, sem excesso de brilho que prejudique leitura.
- Priorize contraste entre jogador, inimigos, coletáveis, obstáculos e cenário.
- Feedback visual e sonoro deve comunicar colisões, dano, coleta, vitória e derrota.
- HUD deve permanecer legível em diferentes resoluções e não encobrir gameplay.
- Respeite reduzir efeitos/partículas quando isso for necessário para desempenho.
- Animações devem ser suaves, determinísticas quando testadas e não bloquear input.

## Testes e validação
- Execute verificações sintáticas e os testes disponíveis; valide manualmente o jogo após mudanças no loop, colisão ou input.
- Teste limites de tela, colisões, reinício, pausa, estados de vitória/derrota e coleta.
- Não alegue screenshots, testes ou execução que não foram realizados.
- Evite alterações não relacionadas em PDFs, apresentações e documentação da entrega.
