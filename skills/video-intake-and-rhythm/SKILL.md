---
name: video-intake-and-rhythm
description: "Use quando o usuário fornecer vídeos brutos já gravados, um vídeo de referência de ritmo/estilo (arquivo local ou URL), ou um vídeo editado que parece lento, picotado ou sem retenção (Cenários 1 e 3). Extrai telemetria real de cortes/minuto, duração média de plano, pausas de fala, transcrição Whisper e folhas de contato."
---

# Video Intake & Reference Rhythm Analysis (Cenários 1 e 3)

## Overview

Substitui o "olhômetro" por **decupagem determinística**. Antes de planejar cortes ou gerar inserts 3D/B-roll, esta skill mede matematicamente a cadência de cortes, o comprimento médio dos planos, as pausas de voz, o volume e a transcrição com timestamps tanto dos **arquivos brutos** quanto do **vídeo de referência** desejado pelo usuário.

## When to Use

- **Cenário 1 (`/cinema-bruto`):** O usuário traz vídeos brutos e/ou um vídeo de referência (*"quero um vídeo nesse estilo/fluxo usando este meu vídeo bruto"*).
- **Cenário 3 (`/cinema-auditar`):** Um vídeo já renderizado está "travado", parecendo slideshow ou perdendo retenção.

## Step-by-Step CLI Process

### 1. Extrair Telemetria Completa + Transcrição + Folha de Contato
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" analyze <bruto_1.mp4> [<bruto_2.mp4> ...] \
  --reference <referencia_local_ou_url> \
  --transcribe \
  --contact-sheet \
  --out-dir ./analysis
```
*(Se `--reference` for uma URL do YouTube/Reels/TikTok e `yt-dlp` estiver ativo, o script baixa automaticamente a referência para medir os cortes reais.)*

### 2. Inspecionar Visualmente as Folhas de Contato
Leia os arquivos `*_contact_sheet.png` gerados em `./analysis/` (e, se o ambiente tiver `watch-skill`, você também pode complementar com `watch` para OCR de textos em tela).

### 3. Traduzir `reference_rhythm_recipe` em Plano de Montagem Fluida
No arquivo `./analysis/analysis_report.json`, leia o bloco `reference_rhythm_recipe`:
- `target_avg_shot_sec` e `target_cuts_per_min`: definem de quantos em quantos segundos a imagem deve mudar ou receber um *insert* 3D / B-roll.
- `recommended_voice_pause_sec` (`0.04–0.14s`): define `--pause` no `cinema.py tts` para eliminar buracos robóticos.
- `recommended_j_cut_overlap_sec` (`0.12–0.30s`): define quanto o áudio da próxima ideia antecipa o corte visual.

### 4. Montar o `edit_manifest.json` Combinando Brutos + Inserts
- Selecione os melhores trechos (`in_sec` e `duration_sec`) dos vídeos brutos a partir da transcrição `transcript`.
- Onde a fala continuar por mais tempo que `target_avg_shot_sec * 1.5`, insira um **B-roll / close-up / cena Blender 3D** cobrindo a imagem enquanto a voz original ou narrada continua fluindo por baixo (*L-Cut*).

## Common Rationalizations

| Rationalization | Reality |
| :--- | :--- |
| *"Já entendi o vídeo bruto só pelo nome do arquivo."* | Sem rodar `cinema.py analyze --transcribe --contact-sheet`, você corta falas no meio e perde os melhores momentos visuais. |
| *"Vou cortar a imagem só quando cada frase terminar."* | Cortar imagem e frase sempre no mesmo milissegundo cria ritmo quadrado e amador. Desloque imagem e som com *J/L-Cuts*. |

## Red Flags

- Iniciar roteiro de edição de material bruto sem gerar `analysis_report.json` e `*_contact_sheet.png`.
- Ignorar a diferença de proporção/FPS entre os brutos e os inserts 3D (sempre normalize via `cinema.py finish`).

## Verification

- [ ] `analysis_report.json` gerado com `rhythm`, `audio` e `transcript`.
- [ ] Folhas de contato PNG inspecionadas visualmente pelo agente.
- [ ] `edit_manifest.json` respeita `target_avg_shot_sec` da referência e evita pausas mudas artificiais.
