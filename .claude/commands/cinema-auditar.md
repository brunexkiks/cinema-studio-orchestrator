---
description: "Cenário 3 — Audita um vídeo ou roteiro que está sem retenção, localiza o segundo exato das quedas e propõe correções cirúrgicas."
---

# /cinema-auditar — Auditoria Cirúrgica de Retenção, Ritmo e Qualidade Técnica

Ative **`video-intake-and-rhythm`**, **`post-production-finishing`** e consulte `references/storytelling-retention.md`.

Alvo da auditoria (vídeo e/ou roteiro + referência opcional): `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. **Se houver arquivo de vídeo:**
   - Rode a telemetria completa de cortes, ritmo, áudio e transcrição:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" analyze <video.mp4> [--reference <ref.mp4>] --transcribe --contact-sheet --out-dir ./audit_report
     ```
   - Rode o verificador técnico de QA:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" qa <video.mp4> [--subtitles <legendas.srt>]
     ```
2. **Diagnóstico Narrativo & Cinematográfico (Diretor + Agente 01 + Agente 03):**
   - Avalie os **3 primeiros segundos** (curto) ou **15 primeiros segundos** (YouTube longo): existe *Curiosity Gap* / resultado imediato ou há introdução lenta?
   - Avalie a **Pergunta Emocional Única** e as **5 Linhas de Tim Runia**: onde há gordura narrativa ou tese duplicada?
   - Avalie a **Cadência de Cortes**: aponte os intervalos exatos (`MM:SS - MM:SS`) onde planos estáticos longos, pausas mortas entre falas ou falta de *J/L-Cuts* derrubam o *momentum*.
   - Cheque a **Regra dos 6 de Walter Murch** e o **Checklist dos 21 Erros Fatais**.
3. **Plano de Correção Cirúrgica:**
   - Entregue uma lista priorizada de cortes/reescritas com **timestamp exato**, **causa da queda**, **agente responsável (01..04)** e **comando pronto** para re-editar sem refazer o que já funciona.
