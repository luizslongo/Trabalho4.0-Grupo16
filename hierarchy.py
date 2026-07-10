"""Modelo hierárquico — a árvore cinemática do personagem.

Este é o coração do trabalho: um **grafo de cena** (árvore de juntas).
Cada `Node` (junta) tem uma transformação LOCAL, relativa ao seu pai, e
uma geometria opcional (um "osso", desenhado como caixa). A transformação
de mundo de uma junta é a composição das transformações locais desde a
raiz até ela:

    world(junta) = world(pai) · translate(offset) · R(rotação da junta)

Assim, girar o ombro move todo o braço (antebraço, mão) junto — a
essência de um modelo hierárquico. `collect_draws` percorre a árvore
mantendo uma PILHA de matrizes (equivalente explícito de
glPushMatrix/glPopMatrix do OpenGL clássico) e devolve, para cada osso,
a matriz de mundo e a caixa a desenhar."""

import numpy as np

import mathutils as mu


class Node:
    """Uma junta da hierarquia.

    offset : (x, y, z) translação da junta em relação à junta do pai.
    box    : dict {size:(sx,sy,sz), center:(cx,cy,cz), color:(r,g,b)} ou
             None (junta sem osso, só articulação). O cubo unitário
             (centrado na origem) é escalado por `size` e transladado
             para `center`, tudo no referencial local da junta.
    rot    : [rx, ry, rz] em graus — a rotação animada da junta.
    """

    def __init__(self, name, offset=(0, 0, 0), box=None, rot=(0.0, 0.0, 0.0)):
        self.name = name
        self.offset = tuple(float(v) for v in offset)
        self.box = box
        self.rot = list(float(v) for v in rot)
        self.children = []

    def add(self, child):
        self.children.append(child)
        return child

    def local_matrix(self):
        """Transformação local: primeiro posiciona a junta (offset),
        depois aplica a rotação da junta (Z·Y·X, X mais interna)."""
        rx, ry, rz = self.rot
        return mu.compose(
            mu.translate(*self.offset),
            mu.rotate_z(rz), mu.rotate_y(ry), mu.rotate_x(rx),
        )


def collect_draws(node, base=None):
    """Percorre a árvore e devolve uma lista de (world_matrix, box).

    `base` é a matriz de mundo da raiz (translação/postura global do
    personagem — p.ex. o "sobe-e-desce" do quadril na caminhada). O
    percurso mantém a pilha de matrizes implícita na recursão: cada nível
    multiplica a matriz do pai pela local e a repassa aos filhos."""
    draws = []
    stack = [(node, np.eye(4) if base is None else np.asarray(base, dtype=float))]
    while stack:
        n, parent_world = stack.pop()
        world = parent_world @ n.local_matrix()
        if n.box is not None:
            draws.append((world, n.box))
        for c in n.children:
            stack.append((c, world))
    return draws


def joint_world_position(root, name, base=None):
    """Posição de mundo (x, y, z) da junta `name` (origem do seu
    referencial local). Útil para testes de cinemática direta."""
    target = [None]

    def walk(n, parent_world):
        world = parent_world @ n.local_matrix()
        if n.name == name:
            target[0] = world
        for c in n.children:
            walk(c, world)

    walk(root, np.eye(4) if base is None else np.asarray(base, dtype=float))
    if target[0] is None:
        raise KeyError(f"junta '{name}' não encontrada")
    return tuple(target[0][:3, 3])
