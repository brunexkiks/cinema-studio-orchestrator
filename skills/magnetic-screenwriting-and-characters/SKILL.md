---
name: magnetic-screenwriting-and-characters
description: "Use sempre que precisar criar ou revisar personagens magnéticos, vilões/antagonistas memoráveis, diálogos com subtexto ou roteiros viciantes (ficção, animação 3D, documentário ou ensaio/psicologia para YouTube e Shorts). Aplica os 3 Sliders de Sanderson, motor Ghost/Lie/Want vs Need, Antagonista-Espelho, teste causal MAS/PORTANTO, sobreposição de Loops Abertos e auditoria via cinema.py audit-script."
---

# Magnetic Screenwriting & Characters (`Diretor / Roteirista — Dramaturgia Viciante`)

## Overview

Impede que o agente escreva personagens planos ("corajoso e inteligente") ou roteiros episódicos ("acontece X, e então acontece Y"). Toda narrativa — seja curta 3D, filme de ficção ou vídeo de canal/ensaio — é construída como um **sistema psicológico sob pressão**, documentado em `<projeto>/assets/character_bible.md` e validado deterministicamente por `scripts/audit_script.py`.

Consulte o manual completo em [`references/magnetic-characters-and-screenwriting.md`](../../references/magnetic-characters-and-screenwriting.md) e o modelo em [`templates/character_bible.template.md`](../../templates/character_bible.template.md).

## When to Use

- Comandos `/cinema-personagem` e `/cinema-roteiro`.
- Criar protagonistas, anti-heróis, mentores ou antagonistas do zero (**Cenário 2**).
- Consertar um roteiro que parece "morno", didático demais ou sem retenção (**Cenário 3** — `/cinema-auditar`).
- Roteirizar vídeos narrativos/ensaios (ex.: psicologia, comportamento, negócios) onde o **Espectador ou Estudo de Caso** ocupa o papel de protagonista diante de uma armadilha/antagonista.

## Step-by-Step Executable Process

### 1. Inicializar o Projeto e a Bíblia do Personagem
Se o projeto ainda não existir, inicialize-o (isso já cria `assets/character_bible.md` automaticamente):
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" init --name "<slug>" --scenario 2 --aspect <16:9|9:16>
```

### 2. Construir o Protagonista Magnético (5 Travas Obrigatórias)
Preencha `<projeto>/assets/character_bible.md` garantindo:
1. **Os 3 Sliders (0–10):** *Empatia/Vulnerabilidade*, *Proatividade (Agência)* e *Competência*. **Regra:** pelo menos **2 sliders `>= 8/10`** e **Proatividade nunca `<= 5`** (proibido protagonista passivo).
2. **Paradoxo Magnético + *Save the Cat*:** Combine um traço dominante com uma contradição humana inesperada e crie 1 micro-ação nos primeiros `30–90s` que faça o público torcer por ele.
3. **Motor *Ghost → Lie → Want vs. Need*:**
   - *Ferida Fantasma (Ghost):* trauma/evento específico anterior à história.
   - *Mentira Interna (Lie):* crença errada usada como armadura.
   - *Desejo Externo (Want):* meta concreta e filmável na tela.
   - *Necessidade Interna (Need):* verdade que ele precisa aceitar (arco positivo) ou trair (arco trágico) no clímax.
4. **Antagonista-Espelho & Argumento Moral:** O antagonista (ou força antagonista/armadilha) deve atacar exatamente a *Mentira Interna* do protagonista e defender um argumento racional quase convincente.
5. **Tradução Física para os Agentes 02, 03 e 04:**
   - *Tique Somático sob pressão* (microexpressão ou gesto involuntário ao mentir/temer);
   - *Objeto-Totem* (*prop* desgastado ligado à Mentira, com som próprio de *Foley*);
   - *Idioleto distinto* (ritmo de frase e vocabulário únicos — deve passar no **Teste da Tarja no Nome**).

### 3. Escrever a Escaleta Viciante (Causalidade + Loops + Dilemas)
1. **5 Linhas de Tim Runia + Pergunta Emocional Única:** reduza o núcleo a *Situação → Desejo → Conflito → Mudança → Resultado*.
2. **Teste Causal `MAS / PORTANTO` (Zero `"E ENTÃO"`):** conecte **100% das cenas** usando explicitamente `[PORTANTO]` (consequência) ou `[MAS]` (complicação).
3. **Sobreposição de Loops Abertos (*Loop Stacking*):** abra o *Loop B* antes de responder o *Loop A* para a curiosidade nunca cair a zero no meio do vídeo.
4. **Dilema Impossível no Clímax:** force uma escolha entre **dois bens irreconciliáveis** ou **dois males** (nunca entre o óbvio certo e o óbvio errado).
5. **Diálogo com Subtexto + *Zoom into the Moment*:** ancore local físico, verbo ativo e reação corporal; proíba falas *on-the-nose* (use uma "terceira coisa" física na cena para carregar a tensão) e corte cumprimentos (*Enter Late, Leave Early*).
6. *(Se o usuário tiver uma skill local de domínio no ambiente — como `psicologia-persuasao` para temas de comportamento/manipulação — consulte-a para extrair o mecanismo psicológico exato do antagonista/defesa, sem copiar trechos protegidos).*

### 4. Validar Deterministicamente o Roteiro e Personagem
Antes de passar para a Fase 2/3, execute o auditor de dramaturgia:
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" audit-script "<projeto>/assets/character_bible.md" --script-json "<projeto>/voice/script_lines.json"
```
Corrija qualquer alerta (sliders baixos, falta de *Lie/Want/Need*, conectores `"e então"`, gancho fraco com *"Fala galera"* ou falas longas sem ritmo) até obter `"passed": true`.

## Common Rationalizations

| Rationalization | Reality |
| :--- | :--- |
| *"É um vídeo curto de 45s ou ensaio de YouTube, não precisa de psicologia de personagem."* | Em vídeos curtos/ensaios, o **Espectador** (ou caso real) é o protagonista: sem *Mentira Interna*, *Antagonista* claro e conectores `MAS/PORTANTO`, vira aula genérica de Wikipédia e o público desliza o dedo. |
| *"Vou descrever o personagem dizendo que ele é misterioso, genial e determinado."* | Adjetivos abstratos não são filmáveis. Mostre competência/paradoxo por **uma ação física sob risco** nos primeiros segundos e um *Objeto-Totem* concreto. |
| *"O personagem precisa explicar em voz alta o que está sentindo para o público entender."* | Diálogo explicativo (*on-the-nose*) mata o magnetismo. Deixe o *blocking* (Agente 03), a lente/luz (Agente 02) e a hesitação/Foley (Agente 04) mostrarem o que ele esconde. |

## Red Flags

- Protagonista passivo que só observa ou sofre eventos sem tomar decisões difíceis.
- Vilão/antagonista caricato sem argumento lógico sedutor.
- Cenas conectadas por *"e então"*, *"depois disso"*, *"em seguida"* em vez de `[MAS]` / `[PORTANTO]`.
- Abertura com autoapresentação (*"Olá pessoal, hoje vamos falar sobre..."*) em vez de *In Media Res* / *Curiosity Gap*.
- Todos os personagens falando com a mesma voz polida de assistente de IA.

## Verification

- [ ] `<projeto>/assets/character_bible.md` preenchido com 3 Sliders, Paradoxo, *Ghost/Lie/Want/Need*, Antagonista-Espelho, Tique Somático e Objeto-Totem.
- [ ] Escaleta inteira conectada por `[MAS]` ou `[PORTANTO]` com pelo menos 2 loops sobrepostos e 1 Dilema Impossível.
- [ ] `cinema.py audit-script` executado com `"passed": true` (exit code `0`).
