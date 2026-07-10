"""Gera os quadros de uma marcha (headless) — GIF animado + folha de
contato (contact sheet).

É o caminho de renderização SEM tela: cria um contexto OpenGL standalone
(EGL) e desenha a hierarquia posada por `gaits.py` em cada quadro. Serve
para produzir os artefatos da entrega e para verificar o resultado.

Uso:
    python3 render_anim.py            # renderiza walk e run
    python3 render_anim.py walk 36    # só walk, 36 quadros
"""

import sys

import numpy as np
from PIL import Image

import figure as F
import hierarchy as H
import mathutils as mu
from figure import GROUND_LIFT
from gaits import GAITS
from renderer import make_offscreen_renderer


def render_frames(renderer, gait_fn, n_frames):
    """Devolve uma lista de imagens (numpy RGB) de um ciclo da marcha."""
    root, joints = F.build_figure()
    frames = []
    for i in range(n_frames):
        p = i / n_frames
        pose, bob = gait_fn(p)
        F.apply_pose(joints, pose)
        base = mu.translate(0.0, GROUND_LIFT + bob, 0.0)
        frames.append(renderer.render(H.collect_draws(root, base), base))
    return frames


def save_gif(frames, path, fps=24):
    imgs = [Image.fromarray(f) for f in frames]
    imgs[0].save(path, save_all=True, append_images=imgs[1:],
                 duration=int(1000 / fps), loop=0, disposal=2)


def save_contact_sheet(frames, path, cols=8, thumb=180):
    """Monta uma folha de contato com `cols` quadros igualmente espaçados
    — útil para inspecionar a pose ao longo do ciclo numa imagem só."""
    n = len(frames)
    picks = [frames[round(k * n / cols) % n] for k in range(cols)]
    ims = [Image.fromarray(f).resize((thumb, thumb)) for f in picks]
    sheet = Image.new("RGB", (cols * thumb, thumb), (0, 0, 0))
    for k, im in enumerate(ims):
        sheet.paste(im, (k * thumb, 0))
    sheet.save(path)


def main():
    args = sys.argv[1:]
    which = [args[0]] if args and args[0] in GAITS else list(GAITS)
    n_frames = int(args[1]) if len(args) > 1 else 24

    renderer = make_offscreen_renderer(480, 480)
    for name in which:
        frames = render_frames(renderer, GAITS[name], n_frames)
        save_gif(frames, f"frames/{name}.gif")
        save_contact_sheet(frames, f"frames/{name}_sheet.png")
        print(f"{name}: {len(frames)} quadros -> frames/{name}.gif, "
              f"frames/{name}_sheet.png")


if __name__ == "__main__":
    main()
