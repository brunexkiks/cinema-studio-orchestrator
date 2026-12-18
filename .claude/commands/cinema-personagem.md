---
description: "Cria personagens magnéticos (3 Sliders, Ferida/Mentira, Want vs Need, Antagonista-Espelho) e escaleta viciante (MAS/PORTANTO + Loops) validados por CLI."
---

# /cinema-personagem — Engenharia de Personagens Magnéticos & Roteiro Viciante

Ative a skill **`magnetic-screenwriting-and-characters`** e consulte `references/magnetic-characters-and-screenwriting.md`.

Ideia / universo / tema do usuário: `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. **Inicialização (se ainda não houver pasta do projeto):**
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" init --name "<slug>" --scenario 2 --aspect <16:9|9:16>
   ```
2. **Construção da Bíblia de Personagens Magnéticos (`<projeto>/assets/character_bible.md`):**
   - **Os 3 Sliders de Sanderson (`0–10`):** defina *Empatia/Vulnerabilidade*, *Proatividade (Agência)* e *Competência* (mínimo 2 sliders `>= 8/10`, Proatividade `>= 6/10`).
   - **Paradoxo Magnético + *Save the Cat*:** combine um arquétipo forte com uma contradição humana inesperada + 1 micro-ação nos primeiros `30–90s` que gera conexão imediata.
   - **Motor Psicológico Interno:** defina **Ferida Fantasma (*Ghost*)**, **Mentira Interna (*Lie*)**, **Desejo Externo Filmável (*Want*)**, **Necessidade Interna (*Need*)** e o tipo de arco (*Positivo*, *Trágico* ou *Catalisador*).
   - **Antagonista-Espelho:** construa o antagonista (ou força/armadilha em vídeos de canal) atacando exatamente a *Mentira Interna* do protagonista, com um **Argumento Moral Sedutor** que pareça racional.
   - **Assinatura Física para o Set Virtual:** defina **Tique Somático sob pressão**, **Objeto-Totem (*Prop* + som de *Foley*)**, evolução de **Paleta HSB** e **Idioleto único**.
3. **Escaleta Viciante (`MAS / PORTANTO` + *Loop Stacking* + Dilema Impossível):**
   - Conecte todas as cenas exclusivamente com **`[PORTANTO]`** ou **`[MAS]`** (zero *"e então"*).
   - Sobreponha **Loops Abertos** (abra o Loop B antes de fechar o Loop A) e plante 1 **Dilema Impossível** no clímax.
   - Gere também as falas com subtexto e *Zoom into the Moment* em `<projeto>/voice/script_lines.json`.
4. **Validação Determinística Obrigatória:**
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" audit-script "<projeto>/assets/character_bible.md" --script-json "<projeto>/voice/script_lines.json"
   ```
   Corrija qualquer item apontado até `"passed": true` e apresente ao usuário a Bíblia do Personagem + Escaleta Causal pronta para avançar ao `/cinema-roteiro` (Fase 2) ou `/cinema-filmar` (Fase 3).
