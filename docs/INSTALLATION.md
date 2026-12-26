# Guia de Instalação e Execução — Neon Escape 2.0

## 1. Requisitos

- **Python:** 3.11 ou 3.12 (testado em Python 3.12.10).
- **Pygame:** `2.6.1` (definido em `requirements.txt`).
- **Sistema Operacional:** Windows, Linux ou macOS.

## 2. Instalação com Ambiente Virtual (Recomendado)

### Windows (PowerShell)

```powershell
git clone https://github.com/PedroHenriqueChaves/Neon_Escape_PedroH.git
cd Neon_Escape_PedroH
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

### Linux / macOS

```bash
git clone https://github.com/PedroHenriqueChaves/Neon_Escape_PedroH.git
cd Neon_Escape_PedroH
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

## 3. Atalho Rápido no Windows

O repositório inclui `EXECUTAR_JOGO.bat`, que cria `.venv`, instala o `requirements.txt` e inicia `main.py`.

## 4. Executar Testes Headless

```bash
python -m compileall -q main.py settings.py game.py player.py enemy.py collectible.py particles.py ui.py storage.py audio.py achievements.py tests
python -m unittest discover -s tests -v
```

No Windows PowerShell, defina variáveis de ambiente para modo sem janela se necessário:

```powershell
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
python -m unittest discover -s tests -v
```

## 5. Solução de Problemas

- **`ModuleNotFoundError: No module named 'pygame'`:** confirme que está executando com o mesmo Python onde instalou `requirements.txt` (ex.: `.\.venv\Scripts\python.exe main.py`).
- **Sem áudio / erro no mixer:** o `AudioManager` captura `pygame.error` e continua rodando silenciosamente.
- **Resetar configurações/recordes:** abra `CONFIGURAÇÕES` no menu e selecione `Resetar Recordes` duas vezes, ou apague `data/save_data.json`.
