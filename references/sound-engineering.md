# Referência: Engenharia de Som, Foley, Voz e Mixagem Cinematográfica

> *"O público perdoa imagem imperfeita, mas abandona imediatamente um vídeo com som ruim ou pausas robóticas."*

## 1. Arquitetura em 4 Barramentos (Ordem de Construção na Fase 4)

1. **Diálogo / Narração (`48 kHz / 16–24 bit`):**
   - Sempre editado/gerado primeiro para ditar a espinha dorsal rítmica.
   - Em `cinema.py tts`, o padrão de pausa respiratória é **`0.08s`** (`0.06–0.12s`), aparando silêncios mortos nas bordas de cada frase para manter cadência humana fluida.
   - Use **J-Cuts** (`0.15–0.25s`) para a próxima frase começar um instante antes do corte visual.
2. **Foley Tátil (Coerência com o Agente 04):**
   - Cada material criado na Fase 3 exige assinatura acústica correspondente: passos (madeira, cascalho, concreto molhado), tecido do figurino (couro, nylon, lã) e manuseio de *props* (metal, vidro, papel).
3. **Ambience / Room Tone Contínuo:**
   - Colchão sonoro ininterrupto (`-22 dB` a `-28 dB`) que situa a acústica do espaço e esconde costuras entre clipes de voz.
4. **SFX Cinematográficos & Score Musical:**
   - *Whooshes* (*short, long, riser, reverse*) cravados no ápice dos movimentos de câmera.
   - *Impacts / Hits* (*sub-drop, cinematic hit*) nos cortes de virada.
   - **Espaço Negativo Sonoro:** interromper subitamente a música antes de uma revelação cria mais impacto do que aumentar o volume.

## 2. Curva StudioBinder de EQ, Ducking e Teto (Implementada em `scripts/audio_mixer.py`)

| Barramento | Processamento Aplicado | Objetivo Técnico |
| :--- | :--- | :--- |
| **Voz Principal** | `High-Pass 85 Hz` | Remove grave lamacento (*rumble* / plosivas) |
| **Voz Principal** | `+3.0 dB @ 160 Hz (Q=1.1)` | Corpo, peso e autoridade vocal |
| **Voz Principal** | `+2.6 dB @ 5.000 Hz (Q=1.2)` | Presença imediata à frente da mix |
| **Voz Principal** | `+1.8 dB @ 7.500 Hz (Q=1.5)` | Nitidez e inteligibilidade de consoantes |
| **Música + Ambience** | **`-6.0 dB @ 1.200 Hz (Q=1.0)`** | Abre o "bolsão vocal" (*Vocal Pocket*) sem abafar a trilha |
| **Música + Ambience** | `Sidechain Compress (ratio 4:1)` | Reduz suavemente a música apenas enquanto há fala ativa |
| **Master Final** | `Limiter -1.5 dBFS (0.841)` | Garante **zero clipping (`< -0.2 dBFS`)** em celulares e fones |
