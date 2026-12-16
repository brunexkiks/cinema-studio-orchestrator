---
name: blender-3d-studio
description: "Use quando o projeto acionar o Motor C (Blender 3D headless ou blender-mcp) para criar cenas 3D cinematográficas, inserts científicos/espaciais, produtos ou B-rolls impossíveis de filmar. Impõe validação em Clay Mode, benchmark GPU de 4 frames e render rápido com Persistent Data."
---

# Blender 3D Studio Workflow (Motor C — Agentes 04 e 02)

## Overview

Orquestra produções 3D no **Blender 4.x / 5.x** via `scripts/blender_runner.py` (ou `blender-mcp` interativo quando aberto). Aplica três travas de engenharia que evitam renders cegos, lentos ou estourados: **Clay Mode** (ocultando cascas de atmosfera/vidro), **Benchmark GPU de 4 Quadros** (OptiX/CUDA) e **`use_persistent_data = True` com `animation=True`** (~15x mais rápido que `write_still` quadro a quadro).

## When to Use

- Cenas 3D completas (planetas, arquitetura, produtos, simulações, diagramas espaciais).
- Inserts 3D cinematográficos para cobrir lacunas visuais de um vídeo bruto (**Cenário 1**).

## Step-by-Step CLI Process

### 1. Construir o Script da Cena (`<projeto>/scene_shot_01.py`)
Parta de `templates/blender_scene_template.py` aplicando:
- **Agente 04 (Cenografia/Materiais):** 3 camadas de profundidade (*Foreground / Midground / Background*), texturas PBR reais (Poly Haven / NASA) em vez de cubos lisos, e animação com *Slow In / Slow Out* (curvas Bézier em S, nunca interpolação linear seca).
- **Agente 02 (Fotografia/Óptica):** lente real em milímetros (`24mm`, `35mm`, `50mm`, `85mm`), `dof.focus_object`, contraste térmico de 3 pontos (*Warm Key 3200K + Negative Fill + Cool Rim 6500K*) e 1 movimento motivado de câmera.

### 2. Etapa A — Validar Silhueta e Geometria em Clay Mode (Agente 04)
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" blender \
  --scene "<projeto>/scene_shot_01.py" \
  --mode clay \
  --samples 24 \
  --out-dir "<projeto>/previews/clay_shot_01"
```
*O modo `clay` oculta automaticamente malhas externas com nomes `atmo`, `cloud`, `fog`, `volume` ou `glass_shell` e aplica tons distintos de argila fosca a cada objeto.* Leia os PNGs gerados para confirmar enquadramento e leitura de silhueta.

### 3. Etapa B — Benchmark GPU de 4 Quadros & Luz/Textura (Agente 02 + Agente 01)
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" blender \
  --scene "<projeto>/scene_shot_01.py" \
  --mode preview \
  --samples 48 \
  --out-dir "<projeto>/previews/lit_shot_01"
```
Verifique no JSON retornado: `gpu_backend` (`OPTIX` / `CUDA`), `sec_per_frame` e `projected_full_render_sec`. Ajuste `--samples` ou resolução caso o tempo projetado exceda o orçamento do nível escolhido.

### 4. Etapa C — Render Final com `Persistent Data` + MP4
```bash
python "<PLUGIN_ROOT>/scripts/cinema.py" blender \
  --scene "<projeto>/scene_shot_01.py" \
  --mode render \
  --samples 64 \
  --out-dir "<projeto>/raw/frames_shot_01" \
  --mp4 "<projeto>/raw/shot_01.mp4"
```

## Common Rationalizations

| Rationalization | Reality |
| :--- | :--- |
| *"Vou renderizar os 240 frames direto em Cycles 256 samples."* | Sem o benchmark de 4 frames (`--mode preview`), um shader volumétrico mal calibrado pode travar a máquina por 40 minutos. |
| *"Posso renderizar num loop Python chamando `write_still=True` por frame."* | `write_still` reconstrói o BVH da GPU a cada frame (~15x mais lento). Use sempre `--mode render` (`animation=True` + `use_persistent_data=True`). |

## Red Flags

- Cascas de atmosfera/nuvens encobrindo a geometria no teste de argila (nomeie malhas atmosféricas com `Atmo_` ou `Cloud_` para o `clay` ocultá-las).
- Movimento de câmera sem objeto de foco (`dof.focus_object`) ou com interpolação linear brusca.

## Verification

- [ ] PNGs de `--mode clay` inspecionados (silhueta limpa e sem clipping de câmera).
- [ ] `--mode preview` confirmou `gpu_backend` ativo e tempo total dentro do orçamento.
- [ ] Sequência final renderizada e convertida em `.mp4` sem frames pretos ou artefatos de denoising.
