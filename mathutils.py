"""Matrizes 4x4 em coordenadas homogêneas (convenção vetor-coluna).

Um ponto p = [x, y, z, 1]^T é transformado por p' = M · p. A composição
"primeiro A, depois B" é  B · A. É a mesma convenção do OpenGL clássico
(destra, câmera olhando para -Z).

As funções devolvem arrays numpy 4x4 (float64). Ao enviar para um shader
GLSL (que é column-major), transpomos (`.T`) — ver renderer.py."""

import numpy as np


def identity():
    return np.eye(4)


def translate(tx, ty, tz):
    m = np.eye(4)
    m[0, 3], m[1, 3], m[2, 3] = tx, ty, tz
    return m


def scale(sx, sy, sz):
    return np.diag([sx, sy, sz, 1.0])


def rotate_x(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0, 0],
                     [0, c, -s, 0],
                     [0, s,  c, 0],
                     [0, 0,  0, 1]], dtype=float)


def rotate_y(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[ c, 0, s, 0],
                     [ 0, 1, 0, 0],
                     [-s, 0, c, 0],
                     [ 0, 0, 0, 1]], dtype=float)


def rotate_z(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0, 0],
                     [s,  c, 0, 0],
                     [0,  0, 1, 0],
                     [0,  0, 0, 1]], dtype=float)


def compose(*mats):
    """Multiplica uma sequência de matrizes: compose(A, B, C) = A·B·C."""
    out = np.eye(4)
    for m in mats:
        out = out @ m
    return out


def perspective(fovy_deg, aspect, near, far):
    """Projeção em perspectiva do OpenGL (destra, olha para -Z)."""
    f = 1.0 / np.tan(np.radians(fovy_deg) / 2.0)
    m = np.zeros((4, 4))
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m


def look_at(eye, center, up):
    """Matriz de view: posiciona a câmera em `eye` olhando para `center`."""
    eye = np.asarray(eye, dtype=float)
    center = np.asarray(center, dtype=float)
    up = np.asarray(up, dtype=float)
    f = center - eye
    f = f / np.linalg.norm(f)
    s = np.cross(f, up)
    s = s / np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4)
    m[0, :3] = s
    m[1, :3] = u
    m[2, :3] = -f
    m[0, 3] = -np.dot(s, eye)
    m[1, 3] = -np.dot(u, eye)
    m[2, 3] = np.dot(f, eye)
    return m


def transform_point(m, p):
    """Aplica a matriz 4x4 a um ponto 3D, devolve (x, y, z)."""
    v = m @ np.array([p[0], p[1], p[2], 1.0])
    return v[:3] / v[3] if v[3] != 0 else v[:3]
