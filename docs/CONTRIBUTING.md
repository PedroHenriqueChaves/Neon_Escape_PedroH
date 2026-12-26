# Guia de Contribuição — Neon Escape 2.0

## Como Contribuir

1. Faça um fork do repositório e crie uma branch descritiva:
   ```bash
   git checkout -b feat/nome-da-melhoria
   ```
2. Preserve a separação modular (`main.py`, `game.py`, `player.py`, `enemy.py`, `collectible.py`, `particles.py`, `ui.py`, `audio.py`, `storage.py`, `achievements.py`, `settings.py`).
3. Centralize novas constantes em `settings.py`.
4. Não introduza I/O síncrono, `sleep()` ou bloqueios dentro do game loop.
5. Utilize `delta time` (`dt`) em qualquer movimento ou animação temporal.
6. Adicione ou atualize testes em `tests/test_neon_escape.py`.

## Validação Antes do Pull Request

```bash
python -m compileall -q main.py settings.py game.py player.py enemy.py collectible.py particles.py ui.py storage.py audio.py achievements.py tests
python -m unittest discover -s tests -v
```

## Padrão de Commits

Prefira mensagens objetivas no padrão Conventional Commits:
- `feat: ...`
- `fix: ...`
- `docs: ...`
- `test: ...`
- `refactor: ...`
