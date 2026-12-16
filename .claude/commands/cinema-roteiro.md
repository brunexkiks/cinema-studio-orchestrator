---
description: "Fases 1 e 2 — Cria concepção (5 Linhas), roteiro de retenção, escaleta numerada e abre seleção de nível (Agente 01)."
---

# /cinema-roteiro — Concepção, Roteiro, Escaleta e Pré-Produção

Ative a skill **`cinema-studio-orchestrator`** (Fases 0, 1 e 2) e consulte `references/storytelling-retention.md`.

Ideia / briefing do usuário: `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. **Fase 0:** Rode `python "<PLUGIN_ROOT>/scripts/cinema.py" doctor` para saber quais motores (A, B, C, D) estão prontos na máquina.
2. **Inicialize a pasta e estado do projeto:**
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" init --name "<slug>" --scenario 2 --aspect <9:16|16:9> --out-dir ./<slug>
   ```
3. **Fase 1 (Diretor / Roteirista):**
   - Escreva o **Núcleo em 5 Linhas (Tim Runia)**: `1. Situação` -> `2. Desejo` -> `3. Conflito` -> `4. Mudança` -> `5. Resultado`.
   - Defina a **Pergunta Emocional Única** e o **Contraste Visual Antes vs. Depois** (Tom, Arte, Blocking, Câmera, Cor).
   - Estruture o **Gancho** (3s iniciais *In Media Res* para `9:16`, ou 15s mostrando resultado + objetivo + habilidade para YouTube `16:9` usando `skills/youtube-packaging-and-shorts/SKILL.md`).
   - Monte a **Escaleta Numerada & Shot List Base**, salvando também as falas em `<projeto>/voice/script_lines.json` (seguindo `templates/script_lines.template.json`) com pausas fluidas (`0.06s` a `0.12s` e transições *J/L-cut*).
4. **Fase 2 (Agente 01 — `agents/agente-01-produtor-qa.md` Chapéu A):**
   - Apresente a estimativa de planos/motores e **pergunte obrigatoriamente ao usuário** qual nível deseja aprovar antes de filmar/renderizar:
     - **Amador** (rápido, 1 take/cena, pós básica)
     - **Semi-Profissional** (keyframes-guia, consistência de paleta/personagem, 2-3 variações, mixagem 3 camadas)
     - **Profissional** (character sheets, trava rigorosa de continuidade, múltiplos ângulos Wide/Medium/Close, Blender Cycles GPU benchmarkado / 4K upscale, QA completo)
