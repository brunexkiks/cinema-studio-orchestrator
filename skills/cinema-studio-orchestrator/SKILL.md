---
name: cinema-studio-orchestrator
description: "Use quando o usuário quiser criar um vídeo curto (9:16 Reels/TikTok/Shorts) ou longo (16:9 YouTube/documentário/filme) do zero, editar vídeos brutos seguindo um vídeo de referência, auditar um rascunho sem retenção ou extrair cortes verticais. Coordena um estúdio completo em 4 Fases (1 Diretor + 4 Agentes mutáveis com Troca de Chapéus) apoiado pelos comandos CLI determinísticos de scripts/cinema.py."
---

# Cinema Studio Orchestrator (`Diretor / Roteirista`)

## Overview

Transforma o agente em um **Estúdio de Cinema Multi-Agente Executável**. Em vez de despejar texto genérico, o **Diretor (Orquestrador)** comanda **4 Agentes Especialistas Mutáveis** (`agents/agente-01` a `04`) ao longo de **4 Fases + Fase 0**, executando ferramentas CLI reais (`scripts/cinema.py`) para inspecionar ritmo de referências, renderizar 3D/keyframes, sintetizar voz fluida sem pausas robóticas, mixar áudio com EQ `-1200 Hz` e validar o corte final em QA determinístico.

## When to Use

- Criar vídeos curtos (`9:16`) ou longos (`16:9`, `2.39:1`) do zero (**Cenário 2** — `/cinema-roteiro` → `/cinema-filmar` → `/cinema-pos`).
- Transformar **vídeos brutos + vídeo de referência** em obra fluida (**Cenário 1** — `/cinema-bruto`, ativando `video-intake-and-rhythm`).
- Diagnosticar e consertar roteiro ou vídeo editado que perde retenção (**Cenário 3** — `/cinema-auditar`).
- Extrair múltiplos cortes verticais dinâmicos (`9:16`) de um vídeo longo (**Cenário 4** — `/cinema-cortes` + `youtube-packaging-and-shorts`).
- Configurar o ambiente e baixar skills complementares (`/cinema-setup`).

## Localização do CLI do Estúdio

Encontre `scripts/cinema.py` na pasta raiz deste plugin (`<PLUGIN_ROOT>`, ex.: `./scripts/cinema.py`, `~/.claude/skills/cinema-studio-orchestrator/scripts/cinema.py` ou `~/.agents/skills/cinema-studio-orchestrator/scripts/cinema.py`) e execute sempre via `python "<PLUGIN_ROOT>/scripts/cinema.py" <subcomando>`.

## Step-by-Step Studio Process (4 Fases + Fase 0)

### FASE 0 — Auto-Diagnóstico & Skills Complementares (Obrigatória)
1. Execute o diagnóstico real antes de prometer motores:
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" doctor
   python "<PLUGIN_ROOT>/scripts/cinema.py" skills --list
   ```
2. Adapte o plano aos motores ativos (**Motor A** Código/FFmpeg, **Motor B** 2D→Vídeo, **Motor C** Blender 3D GPU, **Motor D** TTS/Whisper/ComfyUI). Se faltarem skills úteis (`cinematic-skills`, `remotion-skills`), ofereça `cinema.py skills --install <pack>`.

### FASE 1 — Ideia, Roteiro e Escaleta (`Diretor / Roteirista`)
1. Se for **Cenário 1 (Material Bruto + Referência)**, rode primeiro a skill `video-intake-and-rhythm` (`cinema.py analyze <brutos> --reference <ref> --transcribe --contact-sheet`) para medir `avg_shot_sec`, `cuts_per_min` e pausas reais.
2. Inicialize a estrutura padronizada do projeto:
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" init --name "<slug>" --scenario <1|2|3|4> --aspect <16:9|9:16>
   ```
3. Construa (ativando `skills/magnetic-screenwriting-and-characters/SKILL.md` e consultando `references/storytelling-retention.md` + `references/magnetic-characters-and-screenwriting.md`):
   - **5 Linhas de Tim Runia:** `1. Situação → 2. Desejo → 3. Conflito → 4. Mudança → 5. Resultado`.
   - **Bíblia de Personagem Magnético (`<projeto>/assets/character_bible.md`):** 3 Sliders de Sanderson (`>= 2` acima de `8/10`), Paradoxo + *Save the Cat*, *Ghost/Lie/Want vs. Need*, Antagonista-Espelho, Tique Somático e Objeto-Totem.
   - **Pergunta Emocional Única** + **Contraste Visual Antes vs. Depois** (Tom, Arte, Blocking, Câmera, Cor).
   - **Gancho:** `3s` iniciais *In Media Res* (curtos `9:16`) ou `15s` entregando resultado + objetivo + habilidade antes de apresentação (YouTube `16:9` — ler `skills/youtube-packaging-and-shorts/SKILL.md`).
   - **Escaleta Causal (`[MAS]` / `[PORTANTO]`, zero `"e então"`)** + `<projeto>/voice/script_lines.json` (pausas curtas `0.06–0.12s` e `j_cut: 0.18`), validada via `cinema.py audit-script`.

### FASE 2 — Pré-Produção (`Agente 01: Produtor Executivo`)
Leia `agents/agente-01-produtor-qa.md` (Chapéu A):
1. Estime takes, tempo de render e recursos conforme os motores ativos.
2. **Pergunte obrigatoriamente ao usuário** (se ainda não definido) qual nível aprova:
   - **Amador:** rápido, 1 take/plano, pós essencial.
   - **Semi-Profissional:** keyframes-guia obrigatórios, consistência cromática, 2–3 variações, mixagem 3 camadas.
   - **Profissional:** *character sheets*, trava rigorosa de continuidade, múltiplos ângulos (*Wide/Medium/Close*), Blender Cycles GPU benchmarkado / 4K upscale, QA completo e thumbnails A/B.
3. Salve o nível aprovado em `<projeto>/project.json`.

### FASE 3 — Produção no "Set Virtual" (Linha de Montagem Visual)
Execute em sequência rigorosa (carregando os Chapéus A):
1. **Agente 04 (`agents/agente-04-figurino-som.md`):** Cria *character sheets* (tecidos, desgaste) e cenários em 3 camadas com *practicals*. Em Blender 3D (`skills/blender-3d-studio/SKILL.md`), valida geometria em **Clay Mode** (`cinema.py blender --mode clay`).
2. **Agente 03 (`agents/agente-03-arte-edicao.md`):** Define paleta **HSB + Leitmotiv** e preenche `<projeto>/assets/continuity_lock.md`.
3. **Agente 02 (`agents/agente-02-fotografia-vfx.md`):** Aplica os **6 parâmetros ópticos** por plano (`references/cinematography-manual.md`), prompts `[Câmera] + [Sujeito] + [Ambiente]` ou render Blender benchmarkado (`--mode preview` → `--mode render`), e gera folha de contato (`cinema.py contact-sheet`).
4. **🎬 Portão do Diretor:** Inspecione visualmente as folhas de contato/takes. Se reprovado, devolva com nota óptica exata; se aprovado, declare **`"Cortou! Fim da filmagem"`** e inicie a Troca de Chapéus.

### FASE 4 — Pós-Produção com Troca de Chapéus (`skills/post-production-finishing/SKILL.md`)
Os mesmos 4 agentes limpam o contexto de filmagem e assumem novos papéis:
1. **Agente 04 (Designer de Som & Foley):** `cinema.py tts --pause 0.08` (ou `--align-audio`) + `cinema.py mix` (EQ `-1200 Hz` nos fundos, `+160 Hz / +5 kHz` na voz, *ducking* e teto `-1.5 dBFS`).
2. **Agente 03 (Montador) + Agente 02 (Colorista & VFX):** `cinema.py finish` (montagem fluida com *J/L-Cuts* contínuos seguindo o ritmo da referência, *color grade* unificado e legendas `<= 17 CPS`).
3. **Agente 01 (Supervisor de Pós & QA):** `cinema.py qa <final_cut.mp4> --subtitles <captions.srt>`. Se reprovar, devolva **apenas ao agente dono do erro** até `passed: true`.
4. **Passo YT-3 (se YouTube):** gere `2–3` variações de thumbnail 3D A/B com `cinema.py thumbnail --ab-texts "..."`.
5. **Director's Cut:** Entregue o vídeo validado + **Resumo Executivo** (nível, motores/skills usados, métricas de QA e arquivos).

## Common Rationalizations

| Rationalization | Reality |
| :--- | :--- |
| *"Posso pular o `cinema.py doctor` e assumir que tudo está instalado."* | Sem auditar o ambiente na Fase 0, o plano quebra no meio da Fase 3 ou ignora GPU/Kokoro/Blender já disponíveis. |
| *"Vou colocar `0.5s` fixos de pausa entre todas as falas para facilitar os cortes."* | Pausas fixas de `0.5s` criam um efeito *slideshow* robótico que destrói a retenção. Use `--pause 0.08` e atravesse cortes com *J/L-Cuts*. |
| *"O usuário mandou um vídeo de referência, mas posso estimar o ritmo de cabeça."* | Nunca adivinhe ritmo: rode `cinema.py analyze --reference <ref>` para obter `avg_shot_sec` e `cuts_per_min` exatos. |
| *"O FFmpeg terminou sem erro, então o vídeo está pronto para entregar."* | `returncode 0` não impede Frame 0 preto, áudio clipando em `0 dBFS` ou legenda a `26 CPS`. `cinema.py qa` é obrigatório. |

## Red Flags

- Pular a pergunta de nível (**Amador / Semi-Profissional / Profissional**) na Fase 2.
- Escrever prompts vagos como *"cinematic shot, beautiful lighting"* sem os 6 parâmetros ópticos do Agente 02.
- Renderizar centenas de frames no Blender sem antes rodar `--mode clay` e o benchmark de 4 frames (`--mode preview`).
- Entregar o arquivo final sem rodar `cinema.py qa` e sem inspecionar a `contact-sheet` final.

## Verification

- [ ] `cinema.py doctor` executado na Fase 0 e motores mapeados.
- [ ] Nível de produção confirmado pelo usuário e registrado em `project.json`.
- [ ] Trava de continuidade (`assets/continuity_lock.md`) preenchida antes da filmagem.
- [ ] Portão do Diretor (`"Cortou! Fim da filmagem"`) validado sobre takes/folha de contato.
- [ ] `cinema.py qa` executado no vídeo final retornando `"passed": true` (exit code `0`).
