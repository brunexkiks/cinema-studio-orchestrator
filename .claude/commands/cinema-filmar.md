---
description: "Fase 3 — Executa o Set Virtual (Agentes 04 Figurino/Cenário, 03 Arte/Continuidade, 02 Fotografia/Câmera/Blender) até o Portão do Diretor."
---

# /cinema-filmar — Fase 3: Produção no Set Virtual (Agentes 04 → 03 → 02 → Portão do Diretor)

Ative **`cinema-studio-orchestrator`** (Fase 3) e, se usar 3D, **`blender-3d-studio`**.

Instruções / projeto alvo: `$ARGUMENTS`

## Sequência Obrigatória da Linha de Montagem Visual

1. **Agente 04 — Figurinista & Cenógrafo** (`agents/agente-04-figurino-som.md` Chapéu A):
   - Gere/documente os *Character Sheets* (silhueta, tecidos, desgaste físico) e *Environment Concepts* (3 camadas de profundidade + luzes práticas *practicals*) em `<projeto>/assets/`.
   - Se usar **Motor C (Blender 3D)**: valide primeiro a geometria e silhueta em **Clay Mode**:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" blender --scene <cena.py> --mode clay --out-dir <projeto>/previews/clay
     ```
2. **Agente 03 — Diretor de Arte** (`agents/agente-03-arte-edicao.md` Chapéu A):
   - Defina o código cromático **HSB** (*Hue, Saturation, Brightness* + cor *Leitmotiv*) e separe *Props* de *Set Dressing*.
   - Grave a **Tabela de Trava de Continuidade** em `<projeto>/assets/continuity_lock.md`.
3. **Agente 02 — Diretor de Fotografia & Operador de Câmera** (`agents/agente-02-fotografia-vfx.md` Chapéu A):
   - Especifique os **6 parâmetros ópticos** por plano (Tamanho, Ângulo, Lente mm, Foco/DoF, Kelvin/Estilo de Luz, Movimento com início/fim/âncora estática).
   - Em **Motor B/D (IA)**: estruture prompts estritamente em `[Câmera & Óptica] + [Sujeito & Blocking] + [Ambiente & Luz]`.
   - Em **Motor C (Blender 3D)**: rode obrigatoriamente o **benchmark de 4 quadros GPU + Persistent Data** antes do render completo:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" blender --scene <cena.py> --mode preview --out-dir <projeto>/previews
     python "<PLUGIN_ROOT>/scripts/cinema.py" blender --scene <cena.py> --mode render --out-dir <projeto>/raw
     ```
   - Gere uma folha de contato dos takes brutos (`cinema.py contact-sheet`) para inspeção visual.
4. **🎬 Portão do Diretor:**
   - Inspecione visualmente as folhas de contato/takes contra a escaleta, *Frame 0* e trava de continuidade.
   - Se houver falha óptica/continuidade, refilme apenas o plano defeituoso com nota técnica.
   - Se aprovado, declare **`"Cortou! Fim da filmagem"`** e oriente o avanço para `/cinema-pos`.
