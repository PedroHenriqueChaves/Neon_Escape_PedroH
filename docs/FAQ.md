# Perguntas Frequentes (FAQ) — Neon Escape 2.0

### Preciso baixar imagens ou músicas separadamente?
Não. Todos os gráficos são renderizados por primitivas do Pygame e todos os 17 efeitos sonoros são sintetizados em tempo real via código (`audio.py`).

### Qual versão do Python devo usar?
Python **3.11** ou **3.12** com `pygame==2.6.1`.

### Onde ficam salvos meus recordes e configurações?
No arquivo local `data/save_data.json`, criado automaticamente ao salvar configurações ou finalizar uma partida. Ele está listado no `.gitignore` para não sujar o repositório.

### Como rodar os testes sem abrir a janela do jogo?
Defina `SDL_VIDEODRIVER=dummy` e `SDL_AUDIODRIVER=dummy` e execute `python -m unittest discover -s tests -v`.

### O jogo funciona sem placa de áudio?
Sim. O `AudioManager` detecta falhas de inicialização do `pygame.mixer` e desativa o áudio silenciosamente sem interromper o jogo.

### As capturas de tela e o GIF do README são reais?
Sim. Todas as 16 imagens em `docs/assets/screenshots/` e o GIF em `docs/assets/gifs/gameplay_demo.gif` foram gerados diretamente pelo motor gráfico do **Neon Escape 2.0** via `scripts/capture_media.py`.
