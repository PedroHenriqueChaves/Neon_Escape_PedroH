# Créditos, autoria, referências e IA

## Projeto

**Neon Escape 2.0 — Fuga da Cidade**  
Tecnologia: Python 3 + Pygame 2.6.1

## Autoria do projeto

**Pedro Henrique Chaves Queiroga Santos** — concepção, implementação, testes, documentação e apresentação.

## Código e recursos próprios

Todos os elementos gráficos são desenhados por código com primitivas geométricas do Pygame (`Surface`, `Rect`, `Vector2`, polígonos e círculos). Todos os **17 efeitos sonoros** (`audio.py`) são sintetizados proceduralmente em memória usando biblioteca padrão (`array`, `math`) e `pygame.mixer.Sound`. **Não foram incorporadas imagens, músicas ou efeitos sonoros de terceiros.**

## Referências técnicas estudadas

- Pygame Documentation — https://www.pygame.org/docs/
- Python Games — https://github.com/itspyguru/Python-Games
- Pygame Simple Examples — https://github.com/Leonardpepa/pygame-simple-examples
- Python Games Collection — https://github.com/veddegre/python-games-collection

As referências acima são fontes de estudo e não representam autoria do código final.

## Uso transparente de ferramentas de IA

- **Ferramentas utilizadas:** ChatGPT (OpenAI) na versão inicial v1.0 e assistente de código **Antigravity** na evolução para a versão 2.0.
- **Finalidade:** apoio à arquitetura modular, revisão e refatoração de código Python/Pygame, implementação de sistemas (áudio procedural, persistência, conquistas, testes headless e CI), geração de mídia real do motor e redação da documentação técnica.
- **Validação:** todo código foi verificado com `compileall`, testado com a suíte automatizada (`tests/test_neon_escape.py` — 10/10 testes aprovados) e conferido visualmente por capturas reais em `docs/assets/screenshots/`.

## Licenças

A documentação do Pygame e os repositórios de estudo devem ser tratados conforme suas respectivas licenças e termos.
