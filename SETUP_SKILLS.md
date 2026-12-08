# Diagnóstico do Ambiente & Guia de Instalação (`SETUP_SKILLS.md`)

Este documento registra a **auditoria real do ambiente (Passo 1)** executada antes da criação da skill `cinema-studio-orchestrator` e define exatamente o que já está ativo e o que deve ser instalado para operar no nível **Profissional**.

---

## 1. Auditoria do Ambiente Atual

### 1.1 CLIs e Binários Verificados no Sistema

| Ferramenta | Status | Caminho / Detalhes Observados |
| :--- | :---: | :--- |
| **Git** | ✅ Ativo | `C:\Program Files\Git\cmd\git.exe` |
| **GitHub CLI (`gh`)** | ✅ Ativo | `C:\Program Files\GitHub CLI\gh.exe` (autenticado como `brunexkiks`, escopos: `repo`, `workflow`, `gist`, `read:org`) |
| **Python 3.12 (venv Hermes)** | ✅ Ativo | `C:\Users\bamen\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe` (`numpy`, `openai`, `pillow`, `scipy`, `youtube-transcript-api` instalados) |
| **Node.js / npm / pnpm** | ✅ Ativo | `node.exe`, `npm.ps1`, `pnpm@11.5.0`, `playwright@1.65.1`, `@anthropic-ai/claude-code` |
| **uv / uvx** | ✅ Ativo | `C:\Users\bamen\.local\bin\uv.exe` |
| **FFmpeg** | ✅ Ativo | `ffmpeg-8.1.1-full_build` (com `librubberband`, filtros de áudio/vídeo e encode H.264/MP4) |
| **Blender** | ✅ Ativo | `Blender 5.2` (`C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`) — validado em modo headless (`bpy`) com EEVEE e Cycles |
| **yt-dlp** | ❌ Ausente | Não encontrado no `PATH` |
| **watch-skill CLI** | ⚠️ Parcial | Pasta `~/.watch-skill` e plugin instalados, mas binário/CLI precisa de verificação/instalação (`pip install watch-skill`) |
| **ComfyUI** | ❌ Ausente | Skill instalada, porém sem instalação local detectada em `~/ComfyUI` ou `C:\ComfyUI` |
| **Remotion CLI global** | ⚠️ Parcial | Skills instaladas, mas não está instalado globalmente (usar via `npx` por projeto) |

### 1.2 Skills e Plugins Relevantes Já Instalados

- **Direção, Câmera & Storyboard:**
  - `cinematic-skills`: `shot-director`, `still-to-film`
  - `viral-storytelling`: `storytelling`, `storytelling-and-narrative`, `data-storytelling`, `tiktok-captions`
  - `psicologia-persuasao` (retórica, ganchos e psicologia narrativa)
- **Motor A (Código & Motion Graphics):**
  - `hyperframes`: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `captions-overlay`, `changelog-video`, `cut-the-curve`, `motion-doctrine`, `oversized-cursor`, `remotion-to-hyperframes`, `reverse-any-video`, `seam-craft`, `slideshow`, `style-sampling`, `figma`
  - `remotion-skills`: `remotion-best-practices`, `remotion-create`, `remotion-captions`, `remotion-elements`, `remotion-markup`, `remotion-multimedia`, `remotion-render`, `remotion-studio`, `remotion-maps`
  - `iart-motion-skills`: `after-effects`, `animation-principles`, `beat-sync-editing`, `caption-animation`, `color-motion`, `countdown-video`, `kinetic-typography`, `logo-animation`, `lower-thirds`, `motion-art-direction`, `motion-background`, `particle-system`, `remotion-video`, `shader-glsl`, `short-form-video`, `shot-composition`, `threejs-animation`
  - `motion-graphics-skills`: `animated-chart`, `apple-launch-film`, `brand-intake`, `launch-video`, `loop-cover`, `milestone-reveal`, `model-showdown`, `motion-brief-writer`, `motion-effects`, `motion-prompt-writer`, `newsletter-promo`, `reel-export`, `reference-to-motion`, `title-sequence-3d`, `vox-explainer`
  - `motion-design-skill`: `motion-design`
  - `~/.hermes/skills`: `manim-video`, `p5js`, `ascii-video`
- **Motor B (2D, Design & Imagem -> Vídeo):**
  - Built-in / `~/.agents/skills`: `image`, `image-generator` (subagente nativo), `video`, `canvas-design`, `algorithmic-art`
  - `~/.hermes/skills`: `comfyui`, `baoyu-article-illustrator`, `baoyu-comic`, `baoyu-infographic`, `pixel-art`
  - Plugins dedicados: `gbro-collage-broll`, `lemo-opuscar`, `onetake`, `rea-video`, `still-to-film`
- **Análise de Vídeo, Áudio & Pesquisa:**
  - `watch-skill`: `watch`, `watching-videos`, `asking-with-evidence`, `extracting-structure`, `the-loop`, `video-memory`, `sharing-results`, `configuring-vision`, `recovering-from-errors`
  - `~/.agents/skills`: `youtube-content`, `songsee`, `songwriting-and-ai-music`, `heartmula`, `audiocraft`
  - `elevenlabs-v4-guide`: `elevenlabs-v4-tags`
- **Infraestrutura & Versionamento:**
  - `github-auth`, `github-repo-management`, `github-pr-workflow`, `github-code-review`, `github-issues`, `skill-creator`, `agy-customizations`

### 1.3 Diagnóstico dos 4 Motores de Produção

| Motor | Descrição | Status Atual | Capacidade Imediata |
| :--- | :--- | :---: | :--- |
| **Motor A (Código)** | Python, Node, HTML/GSAP/Playwright, HyperFrames, Remotion, SVG, FFmpeg | 🟢 **PRONTO (100%)** | Renders determinísticos 9:16 e 16:9, cortes via FFmpeg, legendas, mixagem de áudio, motion graphics |
| **Motor B (2D -> Vídeo)** | Geração de keyframes/assets + animação (`image-generator`, `still-to-film`, ComfyUI) | 🟡 **PARCIAL** | Subagente `image-generator` e `still-to-film` operacionais; ComfyUI local/cloud ausente |
| **Motor C (Estúdio 3D)** | Blender 5.2 headless (`bpy`) / `blender-mcp` | 🟢 **OPERACIONAL (CLI)** | Scripts Python completos no Blender 5.2 (EEVEE/Cycles) funcionando; falta apenas `blender-mcp` para controle interativo |
| **Motor D (Vídeo IA)** | Modelos generativos de vídeo (Veo, Runway, Kling, Luma, Sora, Wan/Hunyuan) + Voz IA | 🔴 **NÃO CONFIGURADO** | Nenhuma API key de vídeo/voz ou servidor ComfyUI Video configurado em `~/.hermes/.env` ou `mcp_config.json` |

### 1.4 Servidores MCP & Chaves de API

- `Antigravity mcp_config.json`: `[]` (nenhum MCP customizado adicionado ainda além dos built-in/plugins: `chrome_devtools`, `cloudrun`, `firebase-mcp-server`).
- `Hermes mcp_servers`: `[]`.
- `~/.hermes/.env`: **nenhuma chave de API configurada** para geração de imagem/vídeo/áudio (ex.: `GEMINI_API_KEY`, `FAL_KEY`, `REPLICATE_API_TOKEN`, `ELEVENLABS_API_KEY`, `RUNWAYML_API_SECRET`, `OPENAI_API_KEY`).

---

## 2. O Que Falta para o Nível Máximo (**Profissional**)

Para liberar todos os recursos do **Nível Profissional** (análise automática de material bruto com transcrição offline, TTS neural realista, upscaling/inpainting/controlnet em fluxo 2D/Vídeo IA, e controle 3D interativo):

### Passo A — Utilitários Essenciais de Análise, Corte e Voz Local (Recomendado Primeiro)
```powershell
# 1. Watch Skill + Whisper local + yt-dlp (para Cenário 1: Material Bruto e Cenário 4: Cortes)
pip install watch-skill yt-dlp faster-whisper
watch-skill doctor --json

# 2. TTS Neural gratuito/local e manipulação de áudio em Python
pip install kokoro soundfile pydub librosa moviepy manim
```

### Passo B — Motor C (Blender MCP Interativo)
- Manter o **Blender 5.2** no `PATH` ou usar o caminho completo `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`.
- Opcional (para controle em tempo real pelo agente além dos scripts `bpy`): instalar o `blender-mcp` via `uvx blender-mcp` e registrar no `mcp_config.json`.

### Passo C — Motor B & D (Geração de Imagem/Vídeo IA e Dublagem/Lip-Sync)
1. **Local gratuito (se houver GPU NVIDIA com ≥ 12 GB VRAM):**
   - Instalar **ComfyUI** usando a skill `comfyui` (`comfy-cli`) + modelos **Flux** (keyframes/character sheets) + **Wan 2.1 / HunyuanVideo** (Image-to-Video) + **ControlNet / IP-Adapter** (consistência de personagem) + **Real-ESRGAN** (upscaling 4K).
2. **Via Cloud APIs (configurar apenas as que desejar usar em `~/.hermes/.env`):**
   - `ELEVENLABS_API_KEY` (ou conectar MCP `https://api.elevenlabs.io/v1/mcp`) — narração emocional com tags v4 e dublagem.
   - `FAL_KEY` ou `REPLICATE_API_TOKEN` — acesso unificado a **Flux Pro / Kontext** (edição/inpainting), **Kling / Veo / Wan / Seedance** (vídeo IA) e modelos de **Lip-Sync** (Sync/LatentSync/MuseTalk).
   - `GEMINI_API_KEY` — acesso direto à família Gemini / Veo / Imagen.

---

## 3. Regra de Adaptação Automática da Fase 0

Se o ambiente ainda não tiver o Motor D configurado, o **Agente 01 (Produtor Executivo)** **não trava a produção**:
- Roteia automaticamente para **Motor A** (HyperFrames/HTML+GSAP+FFmpeg), **Motor B** (`image-generator` + `still-to-film` parallax/Ken Burns) e/ou **Motor C** (Blender 5.2 headless EEVEE/Cycles).
- Informa claramente ao usuário quais recursos do nível escolhido exigem chaves externas e oferece o equivalente local disponível.
