# 🎬 Cinema Studio Orchestrator

Skill multi-agente completa de **storytelling, direção, produção cinematográfica e pós-produção audiovisual** para vídeos curtos verticais (`9:16` — Reels, TikTok, Shorts) e longos horizontais (`16:9` / `2.39:1` — YouTube, documentários e curtas).

Projetada para funcionar tanto como **Skill** (Antigravity / Claude / Hermes) quanto como playbook estruturado de produção para múltiplos motores (**Código / HyperFrames / Remotion / FFmpeg**, **2D → Vídeo**, **Blender 3D** e **Vídeo IA**).

---

## 🏗️ Arquitetura: 1 Diretor + 4 Agentes Mutáveis (*Context Switching*)

Em vez de manter uma equipe inchada de dezenas de agentes sem contexto compartilhado, o estúdio opera com **1 Orquestrador (Diretor/Roteirista)** e **4 Agentes Especialistas** que **trocam de chapéu** entre a Fase de Produção e a Fase de Pós-Produção:

| Agente | Fase 2 / Fase 3 (Pré-Produção & "Filmagem") | Fase 4 (Pós-Produção — Troca de Chapéus) | Especificação |
| :--- | :--- | :--- | :--- |
| **Diretor (Orquestrador)** | Concepção, Roteiro, Escaleta, Cronograma & Portão de Aprovação | Revisão Final (*Director's Cut*) & Entrega Executiva | [`SKILL.md`](./SKILL.md) |
| **Agente 01** | **Produtor Executivo** (Escopo, Orçamento, Nível Amador/Semi/Pro, Motores) | **Supervisor de Pós & QA** (Auditoria técnica, orçamento restante, checklist) | [`agents/agente-01-produtor-qa.md`](./agents/agente-01-produtor-qa.md) |
| **Agente 02** | **Diretor de Fotografia & Câmera** (Lentes, Luz, Ângulos, Movimento, FPS) | **Colorista & Especialista em VFX** (LUTs, Color Grading, Inpainting, Upscaling) | [`agents/agente-02-fotografia-vfx.md`](./agents/agente-02-fotografia-vfx.md) |
| **Agente 03** | **Diretor de Arte** (Paleta HSB, Cenografia, Props, Trava de Continuidade) | **Montador / Editor de Vídeo** (Regra dos 6, 7 Cortes, J/L-Cuts, Legendas) | [`agents/agente-03-arte-edicao.md`](./agents/agente-03-arte-edicao.md) |
| **Agente 04** | **Figurinista & Cenógrafo** (*Character Sheets*, Arquitetura, Materiais, 3D) | **Designer de Som, Foley & Dublagem** (Foley coerente com materiais, Ambience, Mix EQ, Lip-Sync) | [`agents/agente-04-figurino-som.md`](./agents/agente-04-figurino-som.md) |

---

## 🔄 Fluxo das 4 Fases (+ Fase 0)

```text
[Fase 0: Auto-Diagnóstico (SETUP_SKILLS.md)]
        │  Identifica motores ativos (A: Código, B: 2D, C: Blender 3D, D: Vídeo IA)
        ▼
[Fase 1: Ideia & Roteiro (Diretor/Roteirista)]
        │  5 Linhas + Pergunta Emocional Única + Escaleta + Cronograma
        ▼
[Fase 2: Pré-Produção (Agente 01 — Produtor Executivo)]
        │  Define Nível (Amador / Semi-Profissional / Profissional) + Orçamento
        ▼
[Fase 3: Produção / "Set Virtual"]
        │  Agente 04 (Figurino/Cenário) ──▶ Agente 03 (Arte/Continuidade) ──▶ Agente 02 (Foto/Câmera)
        ▼
   ┌────┴────────────────────────────────────────┐
   │ Portão do Diretor: Reprovado? ──▶ Volta com notas técnicas │
   │ Aprovado? ("Cortou! Fim da filmagem")       │
   └────┬────────────────────────────────────────┘
        ▼  [Troca de Chapéus / Context Switching]
[Fase 4: Pós-Produção]
        │  Agente 03 (Montagem) ──▶ Agente 02 (Cor/VFX) ──▶ Agente 04 (Som/Foley/Voz) ──▶ Agente 01 (QA)
        ▼
[Director's Cut & Packaging YouTube (Opcional)] ──▶ Entrega ao Usuário + A/B Test
```

---

## 🎯 Os 4 Cenários Suportados

1. **Material Bruto:** Analisa múltiplos clipes já gravados, encontra a melhor história e gera o roteiro de edição, cortes e mixagem.
2. **Ideia do Zero:** Desenvolve o projeto inteiro da concepção à renderização final em 4 fases.
3. **Otimização de Rascunho:** Audita roteiros ou vídeos sem retenção e propõe correções cirúrgicas de gancho, ritmo e clareza.
4. **Adaptação Multi-Formato:** Converte vídeos longos (YouTube/documentário) em **5 cortes verticais dinâmicos** (`9:16`) com re-enquadramento, legendas calibradas e ganchos de 3 segundos.

---

## 📂 Estrutura do Repositório

```text
cinema-studio-orchestrator/
├── SKILL.md                 # Orquestrador Principal (Diretor / Roteirista) + Base de Conhecimento
├── SETUP_SKILLS.md          # Diagnóstico do ambiente e guia de instalação por motor
├── README.md                # Visão geral da arquitetura
├── modules/
│   └── youtube-growth-thumbnails.md  # Passo YouTube: Channel Bubble, Retenção 15s, 14 Arquétipos & A/B
└── agents/
    ├── agente-01-produtor-qa.md
    ├── agente-02-fotografia-vfx.md
    ├── agente-03-arte-edicao.md
    └── agente-04-figurino-som.md
```

---

## 🚀 Como Usar

1. Clone ou copie esta pasta para seu diretório de skills (ex.: `~/.agents/skills/cinema-studio-orchestrator` ou `~/.hermes/skills/cinema-studio-orchestrator`).
2. Consulte [`SETUP_SKILLS.md`](./SETUP_SKILLS.md) para verificar quais motores (FFmpeg, HyperFrames, Remotion, Blender 5.2, ComfyUI, Watch Skill) estão ativos no seu ambiente.
3. Inicie descrevendo seu projeto (ideia, clipes brutos, rascunho para melhorar ou vídeo longo para fatiar em cortes verticais).
