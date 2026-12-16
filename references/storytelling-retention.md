# Referência: Storytelling, Roteiro, Montagem e Retenção

Consolidado da base de estudos do estúdio (Tim Runia, Gabriel Saab, Philipp Humm, StudioBinder *Directing* & *Editing*, Walter Murch e Checklist dos 21 Erros).

## 1. Concepção e Estrutura Narrativa

- **Método das 5 Linhas (Tim Runia):** Toda história precisa caber em 5 frases antes de expandir para 10 ou 20:
  1. **Situação:** Quem está onde e qual é o equilíbrio inicial?
  2. **Desejo:** O que o protagonista/espectador quer alcançar?
  3. **Conflito:** O que impede ou ameaça esse desejo agora?
  4. **Mudança:** Qual decisão, descoberta ou virada quebra o impasse?
  5. **Resultado:** Como o mundo ou a compreensão mudou no final?
- **Pergunta Emocional Única:** Um vídeo perde retenção quando tenta responder 3 teses ao mesmo tempo. Defina: *"Qual única pergunta emocional mantém a pessoa assistindo?"* — corte qualquer plano que não avance essa pergunta.
- **Curiosity Gap & Open Loop:** Abra nos primeiros **3 segundos** (vídeo curto) ou **15 segundos** (YouTube longo) *In Media Res*, mostrando uma consequência ou contraste visual antes da explicação.
- **Zoom into the Moment (Philipp Humm):** Nunca conte histórias em "nível de helicóptero" (resumos abstratos). Ancore cada cena em 5 elementos concretos: **Localização física + Ação visível + Pensamento cru + Emoção corporal + Diálogo curto**.
- **Fórmula de Retenção em 5 Elementos (Gabriel Saab):** `Gancho → Contexto Mínimo → Tensão Crescente → Progressão com Micro-Recompensas → Transformação`. Sem desafio ninguém continua; sem tensão ninguém se importa; sem transformação ninguém lembra.

## 2. Direção Visual & Contraste Dramático

- **Contraste Visual = Conflito do Roteiro (Spike Jonze):** Planeje uma diferença visível entre o *Antes* e o *Depois* nos 5 eixos: **Tom (Luminosidade P&B), Direção de Arte, Blocking, Movimento de Câmera e Paleta de Cor (HSB)**.
- **Blocking Psicológico & Geometria:**
  - **Círculo:** acolhimento, segurança, comunidade.
  - **Quadrado / Moldura dentro da moldura:** confinamento, prisão, pressão social.
  - **Triângulo:** hierarquia, agressividade, ápice apontando o olhar.
  - **Linhas:** verticais = poder; horizontais = estabilidade/submissão; diagonais = conflito/instabilidade.
  - O *blocking* atinge potência máxima quando **contrasta com o diálogo** (personagem diz que está calmo enquanto recua para um canto comprimido).

## 3. Montagem, Ritmo Fluido e Legendas

- **Regra dos 6 de Walter Murch:** `1. Emoção (51%) > 2. História (23%) > 3. Ritmo (10%) > 4. Eye Trace/Espaço (7%) > 5. Plano Bidimensional/Tempo (5%) > 6. Espaço 3D (4%)`.
- **Os 7 Cortes Essenciais:**
  1. *Flow Cut:* continuidade de direção de movimento entre planos.
  2. *Smash Cut:* corte brusco visual + sonoro para choque ou ironia.
  3. *Jump Cut:* avanço temporal no mesmo eixo (ancorado no beat).
  4. *Action Cut / Cut on Impact:* corte no meio do gesto ou impacto físico.
  5. *Wide → Medium → Close* (e inversão *Wide → Close* para impacto emocional súbito).
  6. *Match Cut / Match Dissolve:* mesma forma/posição ocular entre cenas distintas (*Shutter 180°* em rotações).
  7. *Speed of Cuts:* contraste deliberado entre aceleração (tensão) e planos sustentados (*held moments* para emoção).
- **Antídoto Contra Fluxo "Slideshow" Robótico:**
  - Pausas fixas de `0.5s` entre frases transformam cinema em apresentação de slides.
  - Mantenha pausas respiratórias curtas (`0.06–0.12s` em `cinema.py tts --pause 0.08`), atravesse os cortes visuais com **J-Cuts** (som entra `0.15–0.30s` antes da imagem) e **L-Cuts** (voz/reação continua sobre o próximo plano), e alinhe a média de duração de plano (`avg_shot_sec`) ao vídeo de referência medido em `cinema.py analyze`.
- **Regras Broadcast de Legendas:** Máximo **2 linhas**, **<= 50 caracteres/linha**, **<= 17 caracteres por segundo (CPS)**, intervalo de **2–4 frames** entre blocos, sem separar sintagmas curtos.

## 4. Os 21 Erros Fatais a Evitar (Auditoria Agente 01)

1. Takes bonitos sem história · 2. Complexidade desnecessária · 3. Rigidez diante de imprevistos · 4. Gravar sem intenção · 5. Falta de cobertura (*Wide/Medium/Close*) · 6. Ausência de *shotlist* · 7. Paralisia por excesso de teoria · 8. Excesso de transições/plugins chamativos · 9. Não conferir *playback*/foco/áudio · 10. Sem backup/organização · 11. Áudio negligenciado · 12. Timeline "espaguete" · 13. Tratar montagem como etapa menor · 14. Copiar estilo sem intenção · 15. Perfeccionismo paralisante · 16. Quebrar o *momentum* do ritmo · 17. Não concluir o corte · 18. Comparação improdutiva · 19. Não delegar ao agente especialista · 20. Corrigir tudo quando só 1 faixa falhou · 21. Perder clareza emocional.
