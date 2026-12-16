---
description: "Cenário 4 — Extrai múltiplos cortes verticais 9:16 (Shorts/Reels/TikTok) de um vídeo longo 16:9 com ganchos, reframe e legendas."
---

# /cinema-cortes — Extração de Cortes Verticais Dinâmicos (`16:9` → `9:16`)

Ative **`youtube-packaging-and-shorts`** e **`video-intake-and-rhythm`** (Cenário 4).

Vídeo de origem e quantidade/instruções: `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. **Mapeamento de Ganchos e Energia:**
   - Analise e transcreva o vídeo longo para localizar os picos narrativos e emocionais:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" analyze <video_longo.mp4> --transcribe --out-dir ./shorts_work/analysis
     ```
2. **Seleção dos Melhores Arcos (Diretor):**
   - Escolha os `N` melhores segmentos (padrão: `5` cortes de `25–55s`) onde os primeiros **3 segundos** já abrem *In Media Res* ou *Curiosity Gap* forte.
3. **Extração, Re-enquadramento `9:16` e Acabamento (`cinema.py shorts`):**
   - Execute o extrator vertical (`crop` inteligente centralizado ou `blur-pad`, normalização de áudio mobile e queima opcional de legendas nas *safe zones* `80%`):
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" shorts <video_longo.mp4> --count 5 --mode crop --out-dir ./shorts_work/renders
     ```
   - (Ou passe segmentos cirúrgicos escolhidos pelo Diretor via `--segments ./shorts_work/segments.json`.)
4. **QA de Cada Corte (Agente 01):**
   - Rode `python "<PLUGIN_ROOT>/scripts/cinema.py" qa <short_N.mp4>` em cada corte exportado e entregue a tabela final com gancho, duração, arquivo e sugestão de legenda/título para Reels, TikTok e Shorts.
