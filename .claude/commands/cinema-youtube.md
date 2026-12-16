---
description: "Módulo YouTube — Cria estratégia de clique/retenção (100K Framework), prompts dos 14 arquétipos Outlier e renderiza Thumbnails A/B 3D."
---

# /cinema-youtube — Packaging Viral YouTube (Título + Hook 15s + Outlier Thumbnails A/B)

Ative **`youtube-packaging-and-shorts`** e consulte `references/youtube-thumbnails.md`.

Tema / título / imagens do usuário: `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. **Passo YT-1 — Direção & Título Pesquisável:**
   - Defina o **Channel Bubble** (1 frase), o **Ideal Viewer** (Frustração, Sonho, Dúvida Secreta) e **3 opções de Título Search-First**.
2. **Passo YT-2 — Hook de 15 Segundos (Sem Enrolação):**
   - Escreva a abertura entregando nos primeiros 15s: **(1) Resultado final na tela**, **(2) O que faremos hoje**, **(3) Habilidade/entrega concreta**.
3. **Passo YT-3 — Outlier Thumbnails & Tipografia 3D para Test & Compare (A/B):**
   - Escolha 3 conceitos dentre os **14 Arquétipos Outlier** (`Exit from interface`, `Hand to lens`, `Social proof number`, `Scale play`, `Time pressure`, etc.), garantindo **1 ideia legível em `< 1s` a `160px`**, expressão calma/confiante, câmera `20–35mm` dentro da cena e **35–45% de fundo liso vazio** (zero texto gerado pela IA).
   - Gere os frames base `16:9` (via gerador de imagem disponível, ComfyUI ou Blender) OU use a foto/frame fornecido pelo usuário.
   - Renderize as **2 a 3 variações finais A/B** com tipografia gigante de **2–4 palavras** que *completam* (não repetem) o título e extrusão 3D limpa usando o CLI:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" thumbnail --image <base_frame.png> --text "EM 90 DIAS" --position left --accent "#FF2A2A" --out ./thumbnails/thumb_A.png
     ```
   - Lembre a regra do **YouTube Test & Compare**: variar **apenas 1 eixo** entre A, B e C (ex.: texto A vs. texto B, ou close-up vs. plano aberto).
