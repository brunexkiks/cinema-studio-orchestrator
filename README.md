# 🎬 Cinema Studio Orchestrator (`v2.0`)

**Plugin e pacote de skills executáveis de produção audiovisual e storytelling cinematográfico** para **Claude Code**, **Antigravity**, **Gemini CLI**, **Codex** e **Cursor**.

Em vez de apenas textos teóricos, este repositório entrega:
1. **9 Comandos Slash Guiados** (`/cinema-setup`, `/cinema-personagem`, `/cinema-bruto`, `/cinema-roteiro`, `/cinema-filmar`, `/cinema-pos`, `/cinema-auditar`, `/cinema-cortes`, `/cinema-youtube`).
2. **14 Ferramentas CLI Determinísticas em Python** (`scripts/cinema.py`) para diagnóstico de hardware, download de skills complementares, auditoria de roteiro/personagens magnéticos (`audit-script`), análise matemática de ritmo de vídeos de referência, renderização Blender 3D GPU com Clay Mode e benchmark, síntese/alinhamento fluido de voz (sem pausas robóticas), mixagem em 3 camadas com EQ `-1200 Hz`, montagem com *J/L-Cuts*, extração de Shorts `9:16`, thumbnails 3D A/B para YouTube e portão de QA.
3. **Arquitetura Enxuta de 1 Diretor + 4 Agentes Mutáveis (*Context Switching*)** que trocam de chapéu entre **Produção** e **Pós-Produção**.

---

## 🔄 Fluxo do Estúdio (4 Fases + Troca de Chapéus)

```text
  FASE 0 (/cinema-setup)      FASE 1 (/cinema-roteiro | /cinema-bruto)      FASE 2 (Agente 01)
 ┌──────────────────────┐    ┌────────────────────────────────────────┐    ┌───────────────────────┐
 │ cinema.py doctor     │───▶│ 5 Linhas + Pergunta Emocional Única    │───▶│ Produtor Executivo    │
 │ cinema.py skills     │    │ cinema.py analyze --reference <video>  │    │ Nível: Amador /       │
 └──────────────────────┘    │ Escaleta + script_lines.json           │    │ Semi-Pro / Pro        │
                             └────────────────────────────────────────┘    └───────────┬───────────┘
                                                                                       │
  FASE 4 (/cinema-pos — TROCA DE CHAPÉUS)                FASE 3 (/cinema-filmar)       ▼
 ┌──────────────────────────────────────────────────┐   ┌──────────────────────────────────────────┐
 │ Ag.04 Som/Foley  -> cinema.py tts + cinema.py mix│◀──│ Ag.04 Figurino/Cenário (Clay Mode 3D)    │
 │ Ag.03 Montador   -> cinema.py finish (J/L-Cuts)  │   │ Ag.03 Arte (Paleta HSB + Continuidade)   │
 │ Ag.02 Color/VFX  -> Grade HSB + Upscale + Subs   │   │ Ag.02 Fotografia/Câmera (6 params / GPU) │
 │ Ag.01 Pós & QA   -> cinema.py qa (Zero defeitos) │   │ Portão Diretor: "Cortou! Fim da filmagem"│
 └────────────────────────┬─────────────────────────┘   └──────────────────────────────────────────┘
                          ▼
   ENTREGA + DISTRIBUIÇÃO (/cinema-youtube -> cinema.py thumbnail A/B | /cinema-cortes -> 9:16)
```

---

## 🚀 Instalação Rápida

### Opção 1 — Claude Code (Plugin Marketplace ou Instalação Local Direta)

Dentro do Claude Code:
```text
/plugin marketplace add brunexkiks/cinema-studio-orchestrator
/plugin install cinema-studio-orchestrator@cinema-studio-orchestrator
```

**Ou** clonando e instalando os comandos `/cinema-*`, skills e subagentes diretamente em `~/.claude/` e `~/.agents/`:
```bash
git clone https://github.com/brunexkiks/cinema-studio-orchestrator.git
cd cinema-studio-orchestrator
python scripts/cinema.py skills --install-self --target both
```

### Opção 2 — `npx skills` (Claude Code, Cursor, Windsurf, Codex, Antigravity)
```bash
npx skills add brunexkiks/cinema-studio-orchestrator
```

### Opção 3 — Baixar Skills Complementares (`shot-director`, `still-to-film`, `remotion`, etc.)
```bash
python scripts/cinema.py doctor
python scripts/cinema.py skills --list
python scripts/cinema.py skills --install all --target both
```

---

## 🎛️ Comandos Slash Disponíveis

| Comando | O que faz na prática |
| :--- | :--- |
| `/cinema-setup` | Audita GPU, FFmpeg, Blender, Kokoro TTS e Whisper (`cinema.py doctor`) e baixa skills complementares (`cinema.py skills`). |
| `/cinema-bruto` | **Cenário 1:** Analisa seus vídeos brutos + um vídeo de referência (`--reference`), extraindo cortes/min, duração média de plano, transcrição e gerando roteiro de edição fluido sem pausas robóticas. |
| `/cinema-personagem` | **Dramaturgia Viciante:** Cria personagens magnéticos (`character_bible.md`: 3 Sliders de Sanderson, Ferida/Mentira, *Want vs. Need*, Antagonista-Espelho, Tique Somático e Objeto-Totem) + Escaleta Causal `MAS / PORTANTO` validada via `cinema.py audit-script`. |
| `/cinema-roteiro` | **Cenário 2 (Fases 1–2):** Cria concepção em 5 Linhas, Bíblia de Personagem, Pergunta Emocional Única, escaleta causal, inicializa `project.json` e aciona o Agente 01 para escolha do nível (*Amador / Semi-Pro / Profissional*). |
| `/cinema-filmar` | **Fase 3:** Executa a linha de montagem visual (Agente 04 Figurino/Cenário/Clay Mode → Agente 03 Paleta HSB/Continuidade → Agente 02 Óptica/Câmera/Blender GPU) até o Portão do Diretor. |
| `/cinema-pos` | **Fase 4:** Faz a Troca de Chapéus — voz neural fluida (`--pause 0.08`), mixagem com EQ `-1200 Hz` nos fundos e teto `-1.5 dBFS`, montagem *J/L-cut*, *color grading*, legendas `<= 17 CPS` e QA automático. |
| `/cinema-auditar` | **Cenário 3:** Audita um vídeo ou roteiro que não retém público, apontando o segundo exato das quedas e a correção cirúrgica. |
| `/cinema-cortes` | **Cenário 4:** Extrai 5 cortes verticais `9:16` (`1080x1920`) para Reels/TikTok/Shorts a partir de um vídeo longo `16:9`. |
| `/cinema-youtube` | **Módulo YouTube:** Aplica o framework 100K (`@kaye_creatives`), seleciona entre os 14 Arquétipos Outlier e renderiza 2–3 thumbnails A/B com tipografia 3D e preview mobile `160px`. |

---

## 🧰 Uso Direto da CLI (`scripts/cinema.py`)

Todos os scripts emitem logs em `stderr` e JSON estruturado em `stdout` (prontos tanto para humanos quanto para agentes):

```bash
# 1. Diagnóstico completo de motores (A, B, C, D) e hardware
python scripts/cinema.py doctor

# 2. Analisar vídeos brutos + extrair cadência matemática de um vídeo de referência
python scripts/cinema.py analyze meu_bruto.mp4 --reference referencia.mp4 --transcribe --contact-sheet --out-dir ./analise

# 3. Inicializar estrutura de projeto cinematográfico
python scripts/cinema.py init --name "meu-filme" --scenario 1 --aspect 16:9

# 4. Renderizar cena Blender 3D (Clay Mode -> Benchmark GPU 4 frames -> Render Persistent Data)
python scripts/cinema.py blender --scene templates/blender_scene_template.py --mode clay --out-dir ./previews/clay
python scripts/cinema.py blender --scene templates/blender_scene_template.py --mode preview --samples 32 --out-dir ./previews/lit
python scripts/cinema.py blender --scene templates/blender_scene_template.py --mode render --samples 64 --out-dir ./raw/frames --mp4 ./raw/shot_01.mp4

# 5. Gerar voz fluida (pausa respiratória curta de 0.08s) + legendas SRT (<= 17 CPS)
python scripts/cinema.py tts --script templates/script_lines.template.json --pause 0.08 --out-dir ./voice

# 6. Mixar Voz + Música + Ambience + Foley com EQ -1200 Hz e limiter -1.5 dBFS
python scripts/cinema.py mix --voice ./voice/voice_master.wav --music trilha.wav --out ./voice/final_mix.wav

# 7. Montar vídeo final com Color Grading, áudio contínuo (J/L-cuts) e legendas safe-zone
python scripts/cinema.py finish --manifest edit_manifest.json --audio ./voice/final_mix.wav --subtitles ./voice/captions.srt --grade warm-cinema --out ./renders/final_cut.mp4

# 8. Renderizar 3 variações A/B de Thumbnail YouTube com tipografia 3D + check mobile 160px
python scripts/cinema.py thumbnail --image frame_limpo.png --ab-texts "EM 90 DIAS|0 -> 100K|SEM SORTE" --position left --out ./thumbnails/thumb.png

# 9. Portão determinístico de Qualidade (Agente 01 QA)
python scripts/cinema.py qa ./renders/final_cut.mp4 --subtitles ./voice/captions.srt
```

---

## 🗂️ Estrutura do Repositório

```text
cinema-studio-orchestrator/
├── .claude-plugin/          # Manifestos nativos Claude Code (plugin.json + marketplace.json)
├── .claude/commands/        # 8 comandos slash (/cinema-*) para Claude Code
├── .codex-plugin/           # Manifesto OpenAI Codex
├── .gemini/commands/        # 8 comandos slash TOML para Gemini CLI
├── commands/                # 8 comandos slash TOML para Antigravity
├── plugin.json              # Manifesto raiz Antigravity
├── CLAUDE.md & AGENTS.md    # Mapa rápido de operação e limites para agentes
├── SKILL.md                 # Orquestrador raiz compatível com instalação direta
├── SETUP_SKILLS.md          # Guia de instalação de motores e skills complementares
├── skills/                  # 5 skills modulares (<300 linhas, com Rationalizations & Verification)
│   ├── cinema-studio-orchestrator/SKILL.md
│   ├── video-intake-and-rhythm/SKILL.md
│   ├── blender-3d-studio/SKILL.md
│   ├── post-production-finishing/SKILL.md
│   └── youtube-packaging-and-shorts/SKILL.md
├── agents/                  # 4 agentes especialistas mutáveis (Troca de Chapéus Fase 3 ⇄ Fase 4)
│   ├── agente-01-produtor-qa.md
│   ├── agente-02-fotografia-vfx.md
│   ├── agente-03-arte-edicao.md
│   └── agente-04-figurino-som.md
├── scripts/                 # 13 ferramentas CLI determinísticas (JSON stdout / logs stderr)
├── templates/               # Templates prontos de Blender 3D, roteiro TTS, montagem e SFX
└── references/              # Manuais condensados (Cinematografia, Storytelling, Som e YouTube)
```

---

## 📄 Licença

MIT © `brunexkiks`
