"""Renderizador OpenGL (moderngl) do modelo hierárquico.

Desenha cada osso (caixa) da hierarquia com sua matriz de mundo, usando
um shader simples com iluminação difusa (Lambert) + ambiente, de modo que
a forma 3D e o movimento fiquem legíveis. Um plano de chão dá referência
de contato com o solo.

Funciona tanto offscreen (contexto standalone via EGL — usado para gerar
os quadros da animação sem tela, e para os testes) quanto numa janela
(basta passar o contexto da janela). O laço de desenho é o mesmo: é só
mudar para onde o resultado vai (framebuffer offscreen ou o da janela)."""

import moderngl
import numpy as np

import mathutils as mu
from figure import GROUND_LIFT

_VERT = """
#version 330
in vec3 in_pos;
in vec3 in_nrm;
uniform mat4 u_mvp;
uniform mat4 u_model;
out vec3 v_nrm;
void main() {
    gl_Position = u_mvp * vec4(in_pos, 1.0);
    v_nrm = mat3(transpose(inverse(u_model))) * in_nrm;
}
"""

_FRAG = """
#version 330
in vec3 v_nrm;
uniform vec3 u_color;
uniform vec3 u_lightdir;   // direção de propagação da luz
out vec4 f_color;
void main() {
    vec3 N = normalize(v_nrm);
    vec3 L = normalize(-u_lightdir);      // do ponto para a luz
    float diff = max(dot(N, L), 0.0);
    vec3 c = u_color * (0.35 + 0.75 * diff);   // ambiente + difusa
    f_color = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""


def _cube():
    """36 vértices (12 triângulos) de um cubo unitário centrado na origem,
    com normal por face."""
    faces = [
        ((0, 0, 1),  [(-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]),
        ((0, 0, -1), [(.5, -.5, -.5), (-.5, -.5, -.5), (-.5, .5, -.5), (.5, .5, -.5)]),
        ((1, 0, 0),  [(.5, -.5, .5), (.5, -.5, -.5), (.5, .5, -.5), (.5, .5, .5)]),
        ((-1, 0, 0), [(-.5, -.5, -.5), (-.5, -.5, .5), (-.5, .5, .5), (-.5, .5, -.5)]),
        ((0, 1, 0),  [(-.5, .5, .5), (.5, .5, .5), (.5, .5, -.5), (-.5, .5, -.5)]),
        ((0, -1, 0), [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5)]),
    ]
    data = []
    for n, quad in faces:
        a, b, c, d = quad
        for v in (a, b, c, a, c, d):
            data += [*v, *n]
    return np.array(data, dtype="f4")


def _ground():
    """Quadrilátero grande no plano y=0 (normal +Y)."""
    n = (0, 1, 0)
    q = [(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)]
    a, b, c, d = q
    data = []
    for v in (a, b, c, a, c, d):
        data += [*v, *n]
    return np.array(data, dtype="f4")


class Renderer:
    def __init__(self, ctx, width, height, offscreen=True, bg=(0.10, 0.11, 0.14)):
        self.ctx = ctx
        self.width, self.height = width, height
        self.bg = bg
        self.prog = ctx.program(vertex_shader=_VERT, fragment_shader=_FRAG)
        self.prog["u_lightdir"].value = (-0.4, -0.85, -0.45)

        self.cube_vao = ctx.vertex_array(
            self.prog, [(ctx.buffer(_cube().tobytes()), "3f 3f", "in_pos", "in_nrm")])
        self.ground_vao = ctx.vertex_array(
            self.prog, [(ctx.buffer(_ground().tobytes()), "3f 3f", "in_pos", "in_nrm")])

        ctx.enable(moderngl.DEPTH_TEST)
        self.fbo = ctx.simple_framebuffer((width, height)) if offscreen else None

    def _camera(self):
        aspect = self.width / self.height
        proj = mu.perspective(42.0, aspect, 0.1, 60.0)
        view = mu.look_at(eye=(3.0, 1.25, 2.15),
                          center=(0.0, 0.85, 0.0), up=(0, 1, 0))
        return proj @ view

    def _draw(self, vao, model, color, vp):
        self.prog["u_mvp"].write((vp @ model).T.astype("f4").tobytes())
        self.prog["u_model"].write(model.T.astype("f4").tobytes())
        self.prog["u_color"].value = tuple(color)
        vao.render()

    def render(self, draws, base=None):
        """Desenha a cena (lista de (world_matrix, box)) e o chão.
        Se offscreen, devolve a imagem RGB (H, W, 3) uint8; caso
        contrário desenha no framebuffer atual e devolve None."""
        target = self.fbo if self.fbo is not None else self.ctx.screen
        target.use()
        self.ctx.clear(*self.bg, depth=1.0)
        vp = self._camera()

        # Chão em y=0 (nível dos pés)
        self._draw(self.ground_vao,
                   mu.compose(mu.translate(0, 0, 0), mu.scale(14, 1, 14)),
                   (0.16, 0.17, 0.20), vp)

        # Ossos
        for world, box in draws:
            model = mu.compose(world,
                               mu.translate(*box["center"]),
                               mu.scale(*box["size"]))
            self._draw(self.cube_vao, model, box["color"], vp)

        if self.fbo is not None:
            data = self.fbo.read(components=3, alignment=1)
            img = np.frombuffer(data, np.uint8).reshape(self.height, self.width, 3)
            return img[::-1].copy()   # GL: origem embaixo → inverte vertical
        return None


def make_offscreen_renderer(width, height, **kw):
    """Cria um contexto OpenGL standalone (EGL, sem tela) e um Renderer
    offscreen — usado para gerar quadros da animação e nos testes."""
    ctx = moderngl.create_standalone_context(backend="egl")
    return Renderer(ctx, width, height, offscreen=True, **kw)
