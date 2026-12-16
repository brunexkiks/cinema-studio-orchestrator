---
description: "Fase 4 — Troca de Chapéus (Edição fluida J/L-cut, Voz/Foley/EQ -1200Hz, Color Grading/Legendas <=17 CPS e QA determinístico)."
---

# /cinema-pos — Fase 4: Pós-Produção com Troca de Chapéus & Director's Cut

Ative **`post-production-finishing`** e **`cinema-studio-orchestrator`** (Fase 4).

Projeto / parâmetros: `$ARGUMENTS`

## Protocolo de Troca de Chapéus (Context Switching)

Abandone os papéis de filmagem e execute a pipeline determinística de pós-produção nesta ordem:

1. **Agente 04 (Chapéu B: Voz, Foley & Mixagem Calibrada — `agents/agente-04-figurino-som.md`):**
   - Gere ou alinhe a narração/diálogo com pausas naturais curtas (`--pause 0.08`, sem buracos robóticos de `0.5s`) e exporte `timing.json` + legendas `.srt` (`<= 17 CPS`, máx. 2 linhas):
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" tts --script <projeto>/voice/script_lines.json --out-dir <projeto>/voice --pause 0.08
     ```
   - Mixe Diálogo + Foley (coerente com os materiais da Fase 3) + Ambience + Música aplicando EQ StudioBinder (`HPF 85Hz`, `+160Hz`, `+5kHz` na voz; corte `-6dB @ 1200Hz` + *sidechain ducking* nos fundos; teto `-1.5 dBFS`):
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" mix --voice <projeto>/voice/voice_master.wav --music <musica.wav> --ambience <ambience.wav> --sfx-config <sfx.json> --out <projeto>/voice/final_mix.wav
     ```
2. **Agente 03 (Chapéu B: Montador — `agents/agente-03-arte-edicao.md`) + Agente 02 (Chapéu B: Colorista & VFX — `agents/agente-02-fotografia-vfx.md`):**
   - Monte os takes aplicando a **Regra dos 6 de Walter Murch**, transições fluidas (*J/L-Cuts*, *Flow Cuts* ou cadência da referência), *color grading* unificado, *upscaling* Lanczos e queima opcional de legendas nas *safe zones*:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" finish --manifest <projeto>/edit_manifest.json --audio <projeto>/voice/final_mix.wav --subtitles <projeto>/voice/captions.srt --out <projeto>/renders/final_cut.mp4
     ```
3. **Agente 01 (Chapéu B: Supervisor de Pós & QA — `agents/agente-01-produtor-qa.md`):**
   - Execute o portão determinístico de qualidade:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" qa <projeto>/renders/final_cut.mp4 --subtitles <projeto>/voice/captions.srt
     ```
   - Se o QA apontar qualquer defeito (*Frame 0* escuro, flash/strobe, *clipping* `>= -0.2 dBFS`, CPS `> 17`), devolva **cirurgicamente apenas ao agente dono do erro** e rode `qa` novamente até passar 100%.
4. **Director's Cut & Resumo Executivo:**
   - Gere uma folha de contato final (`cinema.py contact-sheet`) para conferência visual e entregue o arquivo final com o **Resumo Executivo** (nível executado, motores/skills usados, métricas de QA e caminhos dos arquivos).
