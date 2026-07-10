# Trabalho 4.0 — Modelo Hierárquico com OpenGL

Simulação da movimentação de uma figura articulada (humanoide) por um
**modelo hierárquico** (grafo de cena / árvore de juntas), em **OpenGL**
(Python + moderngl). O personagem tem **duas movimentações distintas**,
conforme o enunciado: **caminhar (walk)** e **correr (run)**. — INE5420
(UFSC), Grupo 16.

![walk](frames/walk_sheet.png)
![run](frames/run_sheet.png)

## Como rodar

Instale as dependências (de preferência num ambiente virtual):

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

**Visualizador interativo (tempo real, precisa de tela):**

```bash
python3 main.py
```
Teclas: **W** = caminhar · **R** = correr · **ESPAÇO** = alterna · **ESC** = sair.

**Geração dos quadros / animação (headless, sem tela):**

```bash
python3 render_anim.py            # gera frames/walk.gif e frames/run.gif
python3 render_anim.py run 36     # só a corrida, com 36 quadros
```
O modo headless usa OpenGL **offscreen** via EGL — roda em servidor sem
display (inclusive com renderizador de software Mesa/llvmpipe).

## O modelo hierárquico

O personagem é uma **árvore de juntas** (`hierarchy.py` + `figure.py`).
Cada junta tem uma transformação **local** (posição relativa ao pai +
rotação da junta) e um "osso" (uma caixa). A transformação de mundo de uma
junta é a composição das locais, da raiz até ela:

```
world(junta) = world(pai) · translate(offset) · R(rotação da junta)
```

Assim, girar o **ombro** move todo o braço (antebraço junto); girar o
**quadril** move coxa, canela e pé. O percurso da árvore
(`collect_draws`) mantém uma **pilha de matrizes** — o equivalente
explícito de `glPushMatrix`/`glPopMatrix` do OpenGL clássico.

Hierarquia (raiz = quadril):

```
pelvis (raiz)
├── spine → chest → head
│                 ├── shoulderL → elbowL
│                 └── shoulderR → elbowR
├── hipL → kneeL → ankleL
└── hipR → kneeR → ankleR
```

## As duas marchas (`gaits.py`)

Cada marcha é função da fase `p ∈ [0,1)` (um ciclo = uma passada de cada
perna) e devolve os ângulos das juntas + o "sobe-e-desce" do quadril. As
pernas ficam em **oposição de fase** e os braços em **contra-fase** às
pernas do mesmo lado.

| | Caminhar | Correr |
|---|---|---|
| Amplitude da passada | moderada | grande |
| Flexão do joelho | pouca | alta (joelho alto) |
| Cotovelo | quase reto | ~90° |
| Tronco | quase ereto | inclinado à frente |
| Quadril (sobe-e-desce) | pouco | muito (fase de voo) |
| Cadência (visualizador) | 1,15 s/ciclo | 0,62 s/ciclo |

## Arquivos

```
hierarchy.py    → Node (junta) + travessia da árvore com pilha de matrizes
figure.py       → monta o humanoide (proporções, ossos) e aplica poses
gaits.py        → marchas walk e run (ângulos por fase)
mathutils.py    → matrizes 4x4 (translate/rotate/scale, perspective, look_at)
renderer.py     → renderizador OpenGL (moderngl): shader difuso, offscreen/janela
main.py         → visualizador interativo (GLFW), alterna walk/run
render_anim.py  → gera GIF + folha de contato (headless, OpenGL offscreen)
test_hierarchy.py → testes de cinemática e de renderização
frames/         → saídas de demonstração (walk.gif, run.gif, *_sheet.png)
```

## Testes

```bash
python3 test_hierarchy.py
```
Verifica a cinemática (o filho segue o pai; o pai independe do filho),
que as marchas são distintas, e — se o OpenGL estiver disponível — que a
figura aparece, anima e que `walk ≠ run`.

## Observações

- É **OpenGL de verdade** (moderngl, contexto EGL, shaders GLSL). A
  hierarquia é uma pilha de matrizes explícita (equivalente moderno ao
  `glPushMatrix`/`glPopMatrix`).
- Sem GPU/tela, o EGL cai no renderizador de software do Mesa
  (**llvmpipe**) — mais lento, porém idêntico no resultado.
