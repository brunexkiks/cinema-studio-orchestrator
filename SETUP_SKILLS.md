# Diagnóstico do Ambiente & Guia de Instalação (`SETUP_SKILLS.md`)

Este documento registra a **auditoria real do ambiente** e a **instalação completa das dependências opcionais** para a skill `cinema-studio-orchestrator` operar no nível **Profissional**.

---

## 1. Status Atual do Ambiente (100% das Ferramentas Locais Instaladas)

### 1.1 Hardware Detectado
- **GPU:** NVIDIA GeForce RTX 4070 Laptop GPU (`8 GB VRAM`, CUDA `13.3`)
- **Memória & Disco:** `32 GB RAM`, `~260+ GB` livres em disco

### 1.2 CLIs, Motores e Pacotes Verificados

| Ferramenta / Pacote | Status | Versão / Caminho Verificado |
| :--- | :---: | :--- |
| **Git & GitHub CLI (`gh`)** | ✅ Ativo | `git.exe`, `gh.exe` (autenticado como `brunexkiks`) |
| **FFmpeg** | ✅ Ativo | `ffmpeg-8.1.1-full_build` (com `librubberband`, filtros de áudio/vídeo e H.264) |
| **Node.js / Playwright / Claude CLI** | ✅ Ativo | `node.exe`, `pnpm@11.5.0`, `playwright@1.65.1`, `@anthropic-ai/claude-code` |
| **Blender 5.2 CLI (`blender`)** | ✅ Ativo | `Blender 5.2.1 LTS` no `PATH` (`~/.local/bin/blender.cmd`) — EEVEE & Cycles headless (`bpy`) |
| **MCP for Blender (`mcp-for-blender`)** | ✅ Ativo | `mcp-for-blender 2.5.2` registrado em `~/.gemini/config/mcp_config.json` + addon instalado no Blender 5.2 |
| **Watch Skill (`watch-skill`)** | ✅ Ativo | `watch-skill 1.4.3` com todos os extras (`perceive`, `index`, `mcp`, `ocr`, `whisper`, `loop`) — `16/16 checks OK` |
| **yt-dlp** | ✅ Ativo | `yt-dlp 2026.12.06` (CLI em `~/.local/bin` + biblioteca Python) |
| **TTS Neural Local & Voz** | ✅ Ativo | `kokoro-onnx 0.6.1`, `edge-tts 7.4.2` (CLI + Python), `espeakng-loader`, `phonemizer` |
| **Transcrição Offline (Whisper)** | ✅ Ativo | `faster-whisper 1.2.1` + `ctranslate2` + `onnxruntime` |
| **Áudio, Vídeo & Motion em Python** | ✅ Ativo | `manim 0.22.1`, `moviepy 2.2.1`, `opencv-python 5.1.0`, `librosa 1.0.1`, `pydub 0.25.1`, `soundfile 0.14.0`, `pillow` |
| **ComfyUI + ComfyUI-Manager** | ✅ Ativo | `comfy-cli 1.29.0` + ComfyUI instalado em `C:\Users\bamen\ComfyUI` com `torch 2.14.1+cu130` (CUDA) |

---

## 2. Diagnóstico dos 4 Motores de Produção

| Motor | Descrição | Status Atual | Capacidade Operacional |
| :--- | :--- | :---: | :--- |
| **Motor A (Código)** | Python (`manim`, `moviepy`, `opencv`, `librosa`, `pydub`), Node/Playwright, HyperFrames, Remotion (`npx`), FFmpeg 8.1 | 🟢 **PRONTO (100%)** | Renders determinísticos 9:16/16:9, cortes, legendas, mixagem EQ, motion graphics e thumbnails |
| **Motor B (2D → Vídeo)** | `ComfyUI` local (CUDA `cu130`), subagente `image-generator`, `still-to-film`, `canvas-design` | 🟢 **PRONTO (Local)** | Flux/SDXL local em `C:\Users\bamen\ComfyUI` (baixar checkpoints sob demanda com `comfy model download`) + `still-to-film` |
| **Motor C (Estúdio 3D)** | `Blender 5.2.1 LTS` no `PATH` + `mcp-for-blender` addon & MCP | 🟢 **PRONTO (100%)** | Headless `bpy` (EEVEE/Cycles) + controle interativo via MCP |
| **Motor D (Vídeo IA & Voz)** | `watch-skill` (OCR + Whisper + Scene Detect + Loop), `kokoro-onnx`, `edge-tts`, `ComfyUI` Video | 🟢 **PRONTO (Local)** / 🟡 **Cloud Opcional** | Análise completa de brutos, voz neural gratuita e fluxos locais prontos; APIs pagas em nuvem são opcionais |

---

## 3. Operações Rápidas Pós-Instalação

### 3.1 Baixar Checkpoints no ComfyUI (Sob Demanda — RTX 4070 8 GB VRAM)
Para iniciar o servidor local e baixar um modelo otimizado para 8 GB de VRAM:
```powershell
# Iniciar ComfyUI em background na porta 8188
comfy --workspace C:\Users\bamen\ComfyUI launch --background

# Exemplo: Baixar SDXL Base (~6.5 GB — roda com folga em 8 GB VRAM)
comfy --workspace C:\Users\bamen\ComfyUI model download --url "https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors" --relative-path models/checkpoints
```

### 3.2 Ativar a Ponte Interativa no Blender 5.2 (Quando Quiser Usar o MCP Ao Vivo)
O modo headless (`blender --background --python script.py`) já funciona imediatamente sem abrir janela. Para usar o MCP interativo com a janela aberta:
1. Abra o **Blender 5.2** → `Edit → Preferences → Add-ons`.
2. Ative **Interface: MCP for Blender** e clique em **Start MCP Server** na barra lateral (`N`).

### 3.3 Chaves de API em Nuvem (100% Opcionais)
Caso deseje usar provedores pagos externos (Veo, Kling, Runway, Flux Pro Cloud, ElevenLabs v4), salve as chaves apenas em `~/.env` ou `~/.hermes/.env` (sem nunca colar chaves no chat):
- `ELEVENLABS_API_KEY` (narração emocional v4 / dublagem)
- `FAL_KEY` ou `REPLICATE_API_TOKEN` (vídeo generativo em nuvem e *lip-sync* pesado)
- `GEMINI_API_KEY` (família Gemini / Imagen / Veo)
