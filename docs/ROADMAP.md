# Roadmap — Neon Escape

## Implementado (v2.0)
- [x] Arquitetura modular em 11 módulos Python coesos.
- [x] Física e animações escaladas por `delta time` com clamp.
- [x] Dash, Pulso EMP e Escudo temporário.
- [x] 4 arquétipos de inimigos + Chefe periódico (`Drone Colosso`).
- [x] 4 tipos de coletáveis (`energy`, `bonus`, `shield`, `overcharge`).
- [x] Sistema de combo (`x1`–`x5`) e progressão em 8 fases.
- [x] 9 telas completas de interface + notificações *toast*.
- [x] Áudio procedural (17 SFX sintetizados em código).
- [x] Persistência JSON atômica + 10 conquistas + histórico de partidas.
- [x] Opções de acessibilidade e qualidade gráfica configurável.
- [x] Suíte de testes automatizados headless + GitHub Actions CI.
- [x] Documentação técnica com 16 capturas reais, GIF e 7 diagramas Mermaid.

## Planejado (Próximas Versões)
- [ ] Modo infinito pós-vitória com dificuldade escalonada sem teto.
- [ ] Suporte opcional a controle/gamepad via `pygame.joystick`.
- [ ] Trilha sonora synthwave procedural em camadas reagindo ao nível e ao chefe.
- [ ] Cache pré-renderizado de sprites de glow para maior desempenho em hardware modesto.
- [ ] Exportação opcional de estatísticas em CSV/JSON.
