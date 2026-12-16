---
name: youtube-packaging-and-shorts
description: "Use quando o destino for YouTube 16:9 (títulos pesquisáveis, hook de 15 segundos, 14 arquétipos de Outlier Thumbnails com tipografia 3D e teste A/B Test & Compare) ou na extração multi-formato de vídeos longos para cortes verticais 9:16 (Reels, TikTok, Shorts)."
---

# YouTube Packaging, Outlier Thumbnails A/B & Vertical Shorts

## Overview

Cobre as duas pontas de distribuição de alta retenção:
1. **Packaging Viral para YouTube (`16:9`):** Sistema `@kaye_creatives` (*100K in 90 Days*) + workflow `viral-youtube-thumbnails` (14 arquétipos *Outlier*, `35–45%` de área limpa e renderização CLI de **tipografia 3D extrudada** com check mobile de `160px` para **YouTube Test & Compare**).
2. **Adaptação Multi-Formato (`16:9` → `9:16`, Cenário 4):** Extração de ganchos verticais (`1080x1920`) para Shorts, Reels e TikTok via `cinema.py shorts`.

Consulte `references/youtube-thumbnails.md` para a tabela completa dos **14 Arquétipos de Hook** e templates de prompt com *Identity Block*.

## When to Use

- Comandos `/cinema-youtube` ou `/cinema-cortes`.
- Sempre que um projeto do estúdio tiver destino YouTube ou exigir reaproveitamento em `9:16`.

## Step-by-Step Process A — YouTube Packaging & Outlier Thumbnails

1. **Direção Pré-Roteiro (Passo YT-1):**
   - Travar **1 Channel Bubble** (*"Meu canal é o lugar certo para ___"*) + **1 Ideal Viewer** (Frustração, Sonho, Dúvida Secreta).
   - Definir **Título Search-First** antes da gravação.
2. **Abertura de 15 Segundos (Passo YT-2):**
   - Proibido *"Fala galera, bem-vindos"*. Entregar nos primeiros `15s`: **(1) Resultado final na tela → (2) O que faremos hoje → (3) Habilidade concreta entregue**.
   - Ao longo do roteiro: nomear o erro de 90% antes da solução, trocar jargão por analogias cotidianas e fechar cada bloco com uma frase-ponte.
3. **Renderização de Thumbnails A/B com Tipografia 3D + Check `160px` (Passo YT-3):**
   - Gere ou selecione o frame base `16:9` seguindo as **7 Regras de Ouro**: 1 ideia legível em `< 1s`, rosto real com expressão calma/confiante, câmera `20–35mm` dentro da cena, **35–45% de fundo liso vazio** e **zero texto gerado por IA**.
   - Aplique **2 a 4 palavras gigantes** que *completam* (nunca repetem) o título e gere `2–3` variações A/B em um comando:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" thumbnail \
       --image "<projeto>/thumbnails/base_clean.png" \
       --ab-texts "EM 90 DIAS|0 -> 100K|SEM SORTE" \
       --position left \
       --accent "#FF2A2A" \
       --out "<projeto>/thumbnails/yt_thumb.png"
     ```
   - Abra os arquivos `*_160px_check.png` gerados ao lado das thumbnails para validar se a ideia e as palavras continuam instantaneamente legíveis no tamanho de feed mobile.

## Step-by-Step Process B — Extração de Cortes Verticais (`16:9` → `9:16`)

1. **Mapear os Melhores Ganchos do Vídeo Longo:**
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" analyze "<video_longo.mp4>" --transcribe --out-dir "./shorts_work/analysis"
   ```
2. **Definir Segmentos Cirúrgicos (`segments.json`) ou Auto-Extrair:**
   Crie `segments.json` escolhendo `5` trechos de `25–55s` cujo início (`start_sec`) já abra *In Media Res*:
   ```json
   [
     {"title": "gancho_01", "start_sec": 14.2, "duration_sec": 34.0, "x_focus": 0.5}
   ]
   ```
3. **Exportar `1080x1920` e Rodar QA:**
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" shorts "<video_longo.mp4>" \
     --segments "./shorts_work/segments.json" \
     --mode crop \
     --out-dir "./shorts_work/renders"

   python "<PLUGIN_ROOT>/scripts/cinema.py" qa "./shorts_work/renders/01_gancho_01_9x16.mp4"
   ```

## Common Rationalizations

| Rationalization | Reality |
| :--- | :--- |
| *"Vou pedir para o gerador de imagem escrever o texto da thumbnail direto na foto."* | Geradores de imagem erram kerning, ortografia e dificultam teste A/B. Gere sempre a zona de `35–45%` limpa e aplique tipografia 3D nítida com `cinema.py thumbnail`. |
| *"Vou colocar o mesmo título do vídeo escrito na thumbnail."* | Repetir o título desperdiça metade do clique. A imagem mostra o truque visual; as `2–4` palavras da thumbnail abrem a lacuna de curiosidade. |

## Red Flags

- Rosto com careta exagerada/boca escancarada gerada por IA (*AI slop* que destrói semelhança).
- Mais de `4` palavras na thumbnail ou ilegibilidade no preview `*_160px_check.png`.
- Variar 4 coisas ao mesmo tempo no teste A/B (mude **1 único eixo** por variante no *YouTube Test & Compare*).

## Verification

- [ ] Título *Search-First* + Hook dos primeiros `15s` alinhados à promessa da thumbnail.
- [ ] `2–3` variantes PNG renderizadas por `cinema.py thumbnail` com `<= 4` palavras cada.
- [ ] Previews `*_160px_check.png` inspecionados visualmente e legíveis em `< 1s`.
- [ ] (Se Shorts) Todos os cortes `9:16` aprovados em `cinema.py qa`.
