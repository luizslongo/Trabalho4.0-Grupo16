"""Visualizador interativo em tempo real (OpenGL + GLFW).

Abre uma janela e anima o personagem. Alterne as marchas pelo teclado:

    W .... caminhar (walk)
    R .... correr (run)
    ESPAÇO  alterna entre as duas
    ESC ... sair

Precisa de um display (X11/Wayland). Sem tela (servidor headless), use
`render_anim.py`, que gera GIF e folha de contato via OpenGL offscreen."""

import time

import glfw
import moderngl

import figure as F
import hierarchy as H
import mathutils as mu
from figure import GROUND_LIFT
from gaits import GAITS
from renderer import Renderer

# Segundos por ciclo de cada marcha — a corrida tem cadência mais rápida.
CYCLE = {"walk": 1.15, "run": 0.62}


def main():
    if not glfw.init():
        raise SystemExit("Falha ao iniciar o GLFW (é preciso um display).")
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    w, h = 720, 720
    win = glfw.create_window(w, h, "Trabalho 4.0 - Modelo Hierarquico (W: walk / R: run)",
                             None, None)
    if not win:
        glfw.terminate()
        raise SystemExit("Falha ao criar a janela OpenGL.")
    glfw.make_context_current(win)

    ctx = moderngl.create_context()
    renderer = Renderer(ctx, w, h, offscreen=False)
    root, joints = F.build_figure()
    state = {"gait": "walk"}

    def on_key(_win, key, _sc, action, _mods):
        if action != glfw.PRESS:
            return
        if key == glfw.KEY_W:
            state["gait"] = "walk"
        elif key == glfw.KEY_R:
            state["gait"] = "run"
        elif key == glfw.KEY_SPACE:
            state["gait"] = "run" if state["gait"] == "walk" else "walk"
        elif key == glfw.KEY_ESCAPE:
            glfw.set_window_should_close(_win, True)

    glfw.set_key_callback(win, on_key)

    t0 = time.time()
    while not glfw.window_should_close(win):
        fw, fh = glfw.get_framebuffer_size(win)
        if fw > 0 and fh > 0:
            renderer.width, renderer.height = fw, fh
            ctx.viewport = (0, 0, fw, fh)

        gait = state["gait"]
        p = ((time.time() - t0) / CYCLE[gait]) % 1.0
        pose, bob = GAITS[gait](p)
        F.apply_pose(joints, pose)
        base = mu.translate(0.0, GROUND_LIFT + bob, 0.0)
        renderer.render(H.collect_draws(root, base), base)

        glfw.swap_buffers(win)
        glfw.poll_events()

    glfw.terminate()


if __name__ == "__main__":
    main()
