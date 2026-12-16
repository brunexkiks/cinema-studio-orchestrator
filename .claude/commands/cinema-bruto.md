---
description: "Cenário 1 — Analisa vídeos brutos + vídeo de referência (ritmo, cortes/min, J/L-cuts, transcrição) e monta o projeto fluido."
---

# /cinema-bruto — Decupagem de Material Bruto + Extração de Ritmo de Referência

Ative as skills **`video-intake-and-rhythm`** e **`cinema-studio-orchestrator`** (Cenário 1).

Arquivos / referências informados pelo usuário: `$ARGUMENTS`

## Passos Obrigatórios de Execução

1. **Fase 0 — Checagem Rápida:** Confirme os motores ativos com `python "<PLUGIN_ROOT>/scripts/cinema.py" doctor`.
2. **Inspeção Técnica & Cadência Real (Sem "Achismo"):**
   - Para cada vídeo bruto e para o vídeo de referência (`--reference`, arquivo local ou URL), execute:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" analyze <caminho_bruto_1> [<caminho_bruto_2> ...] --reference <video_referencia> --transcribe --contact-sheet --out-dir ./projeto-cinema/analysis
     ```
   - Gere também folhas de contato visuais numeradas (`contact_sheet.png`) se ainda não geradas:
     ```bash
     python "<PLUGIN_ROOT>/scripts/cinema.py" contact-sheet <video> --cols 4 --rows 3 --out ./projeto-cinema/analysis/sheet.png
     ```
3. **Leitura Visual:** Abra/leia as folhas de contato geradas e o JSON de `analyze` para extrair números concretos:
   - **Ritmo da Referência:** duração média de plano (`avg_shot_sec`), cortes por minuto (`cuts_per_min`), perfil de ritmo (`fast-cut`, `dynamic-narrative`, `cinematic-fluid`, `contemplative`), volume/LUFS e sobreposição de voz sobre os cortes (*J/L-Cuts*).
   - **Decupagem dos Brutos:** melhores momentos, falas transcritas com timestamps, lacunas visuais que pedem B-roll ou cena 3D no Blender.
4. **Inicialização do Projeto:**
   ```bash
   python "<PLUGIN_ROOT>/scripts/cinema.py" init --name "<slug-do-projeto>" --scenario 1 --aspect <16:9|9:16> --out-dir ./<slug-do-projeto>
   ```
5. **Fase 1 & Fase 2:**
   - Entregue o **Roteiro de Edição Fluido** (proibindo pausas robóticas fixas entre planos — alinhando os cortes à cadência medida na referência via *Flow Cuts* e *J/L-Cuts*) + lista exata de *inserts*/3D necessários.
   - Como **Agente 01 (Produtor Executivo)**, pergunte ao usuário o nível desejado (**Amador**, **Semi-Profissional** ou **Profissional**) antes de iniciar a geração de B-rolls/3D ou render final.
