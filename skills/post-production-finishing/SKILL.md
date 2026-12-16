---
name: post-production-finishing
description: "Use na Fase 4 (após 'Cortou! Fim da filmagem') ou ao finalizar qualquer vídeo com voz, trilha, Foley, color grading, legendas e controle de qualidade. Executa síntese/alinhamento fluido de voz, mixagem StudioBinder (-1200 Hz vocal pocket, -1.5 dBFS), montagem J/L-cut e QA determinístico."
---

# Post-Production Finishing & QA Gate (Fase 4 — Troca de Chapéus)

## Overview

Executa a linha de montagem determinística de **Pós-Produção** após o comando **`"Cortou! Fim da filmagem"`**. Garante três qualidades que separam cinema profissional de vídeo amador gerado por IA: **fluidez contínua de corte** (voz atravessando transições sem buracos mudos), **clareza vocal acústica** (EQ `-1200 Hz` nos fundos + *ducking* + teto `-1.5 dBFS`) e **QA automatizado** (`cinema.py qa`).

## When to Use

- Fase 4 de qualquer projeto (`/cinema-pos`).
- Remasterizar áudio, cor ou legendas de um rascunho auditado (`/cinema-auditar`).

## Step-by-Step CLI Process

### 1. Agente 04 — Voz Fluida & Legendas Broadcast (`<= 17 CPS`)
Gere narração neural (Kokoro ONNX offline ou Edge-TTS) aparando silêncios mortos e mantendo respiração curta (`0.08s`), OU alinhe uma gravação real via Whisper:
```bash
# Opção A: Síntese TTS fluida a partir do roteiro
python "<PLUGIN_ROOT>/scripts/cinema.py" tts \
  --script "<projeto>/voice/script_lines.json" \
  --pause 0.08 \
  --fps 24 \
  --out-dir "<projeto>/voice"

# Opção B: Alinhar locução humana existente
python "<PLUGIN_ROOT>/scripts/cinema.py" tts \
  --align-audio "<locucao_humana.wav>" \
  --fps 24 \
  --out-dir "<projeto>/voice"
```
Use os campos `recommended_visual_cut_sec` do `timing.json` gerado para calibrar os tempos de corte visual em `edit_manifest.json` (criando **J-Cuts** naturais onde a próxima frase começa `~0.15–0.20s` antes da troca de plano).

### 2. Agente 04 — Mixagem de 3 Camadas + Vocal Pocket EQ
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" mix \
  --voice "<projeto>/voice/voice_master.wav" \
  --music "<trilha.wav>" --music-gain-db -16 \
  --ambience "<ambience.wav>" --ambience-gain-db -22 \
  --sfx-config "<sfx_events.json>" \
  --out "<projeto>/voice/final_mix.wav"
```
*(Aplica automaticamente `HPF 85Hz + 160Hz + 5kHz + 7.5kHz` na voz, corte `-6dB @ 1200Hz` + sidechain ducking na música/ambiência e limiter `-1.5 dBFS`.)*

### 3. Agente 03 + Agente 02 — Montagem, Color Grading e Legendas Safe-Zone
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" finish \
  --manifest "<projeto>/edit_manifest.json" \
  --audio "<projeto>/voice/final_mix.wav" \
  --subtitles "<projeto>/voice/captions.srt" \
  --grade warm-cinema \
  --vignette \
  --out "<projeto>/renders/final_cut.mp4"
```

### 4. Agente 01 — Portão Determinístico de QA + Folha de Contato Final
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" qa "<projeto>/renders/final_cut.mp4" \
  --subtitles "<projeto>/voice/captions.srt"

python "<PLUGIN_ROOT>/scripts/cinema.py" contact-sheet "<projeto>/renders/final_cut.mp4" \
  --cols 4 --rows 3 \
  --out "<projeto>/previews/final_cut_sheet.png"
```
Se `cinema.py qa` retornar `exit_code 2` (`"passed": false`), corrija **apenas** o departamento apontado em `issues[].owner` e repita o `qa`.

## Common Rationalizations

| Rationalization | Reality |
| :--- | :--- |
| *"Vou juntar áudio e vídeo de cada cena separadamente e depois concatenar os MP4s."* | Concatenar clipes com áudio embutido por cena impede *J/L-Cuts*, corta a cauda da ambiência/música e cria engasgos audíveis em cada transição! Sempre muxe o `final_mix.wav` contínuo em `cinema.py finish --audio`. |
| *"A música está em `-12 dB`, não precisa de EQ nem ducking."* | Sem o corte em `1.200 Hz` e *sidechain ducking*, a trilha mascara as consoantes da fala em alto-falantes de celular. |

## Red Flags

- `max_volume_db >= -0.2 dBFS` (risco real de *clipping* digital).
- `frame_0_luma < 0.015` (vídeo começando com tela preta que derruba o autoplay no feed).
- Legendas com mais de 2 linhas ou `> 17.5 CPS`.

## Verification

- [ ] Áudio contínuo (`final_mix.wav`) muxado sobre a montagem visual (sem cortes secos na ambiência/trilha).
- [ ] `cinema.py qa` retornou `"passed": true`.
- [ ] `final_cut_sheet.png` inspecionado visualmente confirmando cor, enquadramento e legendas legíveis.
