# 🛠️ SETUP_SKILLS.md — Diagnóstico Automático & Instalação de Motores e Skills Complementares

Não configure no escuro: este repositório possui **diagnóstico automatizado** e **instalador integrado de skills complementares** via `scripts/cinema.py`.

---

## 1. Diagnóstico Instantâneo do Ambiente (`Fase 0`)

Na raiz do plugin (`cinema-studio-orchestrator`), execute:

```bash
python scripts/cinema.py doctor
```

O comando verifica automaticamente GPU/VRAM (`nvidia-smi`), binários (`ffmpeg`, `ffprobe`, `blender`, `node`, `npx`, `yt-dlp`, `watch-skill`, `comfy`, `edge-tts`, `gh`), bibliotecas Python (`Pillow`, `numpy`, `scipy`, `opencv`, `faster-whisper`, `kokoro-onnx`, `soundfile`) e informa quais dos **4 Motores de Produção** estão ativos:

| Motor | Tecnologias | Papel no Estúdio |
| :--- | :--- | :--- |
| **Motor A (Código & Edição)** | Python, FFmpeg 8+, Pillow, Node / Remotion | Montagem fluida, Color Grading, EQ/Mixagem, Legendas `<=17 CPS`, Thumbnails 3D |
| **Motor B (2D → Filme)** | Keyframes + `still-to-film` / Zoompan / ComfyUI | *Character sheets*, *concept frames* e movimento de paralaxe/câmera sobre stills |
| **Motor C (Estúdio 3D)** | Blender 4.x/5.x Headless GPU (OptiX/CUDA) + `blender-mcp` | Cenas 3D completas, validação em Clay Mode, benchmark de 4 quadros e `Persistent Data` |
| **Motor D (Áudio/Vídeo IA)** | Kokoro ONNX (offline), Faster-Whisper, Edge-TTS, Watch-Skill, ComfyUI | Narração neural fluida, transcrição com timestamps, percepção de vídeo e geração IA |

---

## 2. Baixar Skills Complementares Automaticamente (`cinema.py skills`)

Veja o catálogo de skills externas que potencializam os 4 agentes:

```bash
python scripts/cinema.py skills --list
```

Para baixar e instalar todas de uma vez tanto no **Claude Code (`~/.claude/skills`)** quanto no **diretório universal (`~/.agents/skills`)**:

```bash
python scripts/cinema.py skills --install all --target both
```

Ou instale pacotes individuais:
- `python scripts/cinema.py skills --install cinematic-skills` → instala **`shot-director`** + **`still-to-film`** (`AustinZ21/cinematic-skills`)
- `python scripts/cinema.py skills --install remotion-skills` → instala **`remotion-best-practices`** (`remotion-dev/skills`)
- `python scripts/cinema.py skills --install addy-agent-skills` → instala skills de especificação e verificação (`addyosmani/agent-skills`)
- `python scripts/cinema.py skills --install anthropic-creative` → instala **`frontend-design`** + **`canvas-design`** (`anthropics/skills`)

*(Alternativa via Node `skills` CLI da Vercel: `npx skills add brunexkiks/cinema-studio-orchestrator` e `npx skills add AustinZ21/cinematic-skills`.)*

---

## 3. Instalar Dependências de Sistema para Nível Máximo (`Profissional`)

### Essenciais (Motor A + Voz/Transcrição)
```bash
# Windows (winget)
winget install Gyan.FFmpeg
winget install OpenJS.NodeJS.LTS

# macOS (Homebrew)
brew install ffmpeg node

# Pacotes Python do Estúdio
pip install pillow numpy scipy soundfile faster-whisper kokoro-onnx edge-tts yt-dlp
```

### Estúdio 3D GPU (Motor C — Blender LTS + MCP)
```bash
# Windows
winget install BlenderFoundation.Blender
# macOS
brew install --cask blender

# Opcional: servidor MCP interativo para Blender aberto
uv tool install mcp-for-blender
```

### Percepção Visual Avançada (`watch-skill`)
```bash
uv tool install "watch-skill[perceive,index,mcp,ocr,whisper,loop]"
watch-skill doctor
```
