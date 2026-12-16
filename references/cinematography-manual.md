# Referência: Manual Técnico de Cinematografia, Óptica, Iluminação e Câmera

Extraído do Manual de Cinematografia (123 páginas), StudioBinder *The Shot List* e catálogo de 38 movimentos para produção real, 3D (Blender) e vídeo IA.

## 1. Tamanhos de Plano (9), Enquadramentos (5) e Ângulos (9)

- **9 Tamanhos:** *Establishing* (geografia/mundo), *Master* (cena completa), *Wide (WS)* (escala sujeito × espaço), *Full (FS)* (corpo inteiro/ação), *Cowboy / Medium Full* (coxa acima — tensão/confronto), *Medium (MS)* (cintura acima — diálogo natural), *Medium Close-Up (MCU)* (peito acima — reação íntima), *Close-Up (CU)* ("máquina de empatia"), *Extreme Close-Up (ECU)* (olhos, gatilho, detalhe sensorial).
- **5 Enquadramentos:** *Clean Single* (isolamento), *Dirty Single* (pressão espacial de outro personagem desfocado), *Two-Shot* (relação/conflito direto), *Over-the-Shoulder (OTS)* (conexão conversacional respeitando a **Regra dos 180°**), *POV* (1ª pessoa) e *Insert* (pista visual decisiva).
- **9 Ângulos:** *Eye-Level* (empatia neutra), *Shoulder-Level*, *Low Angle* (poder/ameaça), *High Angle* (vulnerabilidade/isolamento), *Overhead / Zenital 90°* (padrão geométrico/destino), *Dutch Angle 20°–45°* (desequilíbrio psicológico), *Hip-Level*, *Knee-Level*, *Ground-Level*.

## 2. Óptica, Distância Focal e Foco

| Faixa Focal | Efeito Espacial e Psicológico | Uso Ideal |
| :--- | :--- | :--- |
| **14–24mm (Ultra-Wide)** | Exagera profundidade, acelera movimento no eixo Z, distorce rostos de perto | *Establishing*, arquitetura, ação imersiva, *hand-to-lens* (rosto a `0.6–1.5m`) |
| **28–35mm (Wide Cinema)** | Contexto ambiental com presença humana vibrante | Documentário, *tracking shots*, cenas dinâmicas em grupo |
| **40–50mm (Standard)** | Perspectiva natural próxima ao olho humano | Narrativa transparente, *Medium Shots*, realismo dramático |
| **75–135mm+ (Telephoto)** | Comprime fundo, achata feições com elegância, isola em bokeh | *Close-ups* emocionais, tensão *voyeurística*, retratos |
| **Macro (1:1)** | Revela microtexturas invisíveis a olho nu | *Inserts* sensoriais (pupila, engrenagem, gota, tecido) |

- **6 Modos de Foco:** *Deep Focus* (`f/8–f/16`), *Shallow Focus* (`f/1.4–f/2.8` reservado a picos emocionais), *Soft Focus* (memória/sonho), *Rack Focus* (muda o foco entre 1º plano e fundo como verbo narrativo sem corte), *Split Diopter* (foco duplo simultâneo) e *Tilt-Shift*.

## 3. Física da Iluminação e Temperatura de Cor

- **Lei do Inverso do Quadrado ($I = 1/d^2$):** Dobrar a distância da fonte reduz a intensidade luminosa a `25%`. Fonte próxima ao sujeito gera *falloff* dramático rápido contra o fundo; fonte distante ilumina sujeito e fundo de modo uniforme.
- **Contraste Térmico (Kelvin):**
  - `< 3200K` (Tungstênio / Vela / Pôr do Sol): calor, nostalgia, intimidade.
  - `5600K` (Daylight): neutralidade documental.
  - `6500K–8500K` (Sombra / Luar / Industrial): frieza, isolamento, suspense sci-fi.
  - Combinar *Key* quente motivada por *practical* interna (`2900K`) com *Rim/Ambient* fria de janela (`6800K`) cria separação tridimensional instantânea.
- **Setups Clássicos:** *3-Point (Soft Key 45° + Fill/Negative Fill + Crisp Rim)*, *Rembrandt* (triângulo de luz na face sombreada), *Butterfly*, *Split Lighting* (dualidade moral 50/50), *Chiaroscuro* (alto contraste noir), *Overhead* (interrogatório/pressão) e *Eyelight* obrigatório nos olhos.

## 4. Coreografia de Câmera & Prompting Estruturado

- **Regra de Ouro:** Mover a câmera apenas para mover a **atenção** do espectador. Definir sempre: **Quadro Inicial → Trajetória/Velocidade → Quadro Final → Âncora Estática**.
- **Adaptação por Formato:**
  - `9:16` Vertical: priorizar eixos **Z** (*Push-In / Pull-Out / Dolly Zoom / FPV Dive*) e **Y** (*Tilt / Pedestal / Crane*); evitar *Pans/Trucks* laterais rápidos que cortam o sujeito.
  - `16:9` / `2.39:1` Horizontal: explorar *Trucking* lateral, *Arc Orbit 180°*, *Reveal from Behind* e composições amplas em 3 planos.
- **Fórmula de Prompt IA (Motores B e D):**
  `[Câmera: tamanho de plano, ângulo, lente mm, abertura f/, movimento exato] + [Sujeito: ação física concreta, figurino travado, expressão contida] + [Ambiente & Luz: 3 camadas de profundidade, practicals, Kelvin, textura de filme/grão]`.
