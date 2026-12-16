---
description: "Fase 0 — Diagnostica motores (FFmpeg, GPU, Blender, TTS, Whisper) e baixa/instala skills complementares de cinema."
---

# /cinema-setup — Diagnóstico do Estúdio & Instalador de Skills Complementares

Use a skill **`cinema-studio-orchestrator`** (Fase 0).

Contexto adicional do usuário: `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. Localize a pasta raiz desta skill/plugin (onde fica `scripts/cinema.py`, por exemplo `./scripts/cinema.py`, `~/.claude/skills/cinema-studio-orchestrator/scripts/cinema.py` ou `~/.agents/skills/cinema-studio-orchestrator/scripts/cinema.py`).
2. Rode o diagnóstico completo do ambiente:
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" doctor
   ```
3. Liste o catálogo de **skills complementares** recomendadas para elevar o estúdio ao nível máximo (`shot-director`, `still-to-film`, `remotion`, `addy-agent-skills`, `watch-skill`):
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" skills --list
   ```
4. Se o usuário pediu para instalar alguma skill (ou `all` em `$ARGUMENTS`), execute:
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" skills --install <nome|all> --target both
   ```
5. Apresente ao usuário uma tabela clara com:
   - **Motores Ativos:** Motor A (Código/FFmpeg), Motor B (2D->Vídeo), Motor C (Blender 3D GPU), Motor D (Vídeo IA / ComfyUI) + Voz/Transcrição (Kokoro TTS / Edge-TTS / Faster-Whisper).
   - **Skills Complementares Instaladas vs. Disponíveis para Baixar** (com o comando exato para instalar qualquer item faltante).
