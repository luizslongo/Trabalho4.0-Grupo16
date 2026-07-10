"""Constrói o personagem (humanoide) como uma árvore de juntas.

Proporções em "metros" (figura ~1,7 de altura). O tronco sobe do quadril
(raiz) e as pernas descem; braços saem dos ombros. As caixas (ossos) são
desenhadas do referencial de cada junta. Os nomes das juntas são a chave
usada pelas marchas (gaits.py) para impor os ângulos por quadro."""

import hierarchy as H

# Paleta (RGB em [0,1])
AZUL = (0.32, 0.53, 0.85)   # corpo (tronco, coxas, canelas, braços)
PELE = (0.90, 0.80, 0.70)   # cabeça e antebraços
ESCURO = (0.18, 0.20, 0.26)  # pés

# Altura em que a raiz (quadril) fica para os pés tocarem o solo (y=0)
# quando as pernas estão retas. Os pés ficam em y ≈ -GROUND_LIFT.
GROUND_LIFT = 0.90

# Juntas que as marchas podem animar (rotação, em graus)
POSE_JOINTS = [
    "spine", "head",
    "shoulderL", "elbowL", "shoulderR", "elbowR",
    "hipL", "kneeL", "ankleL", "hipR", "kneeR", "ankleR",
]


def _box(size, center, color):
    return {"size": size, "center": center, "color": color}


def build_figure():
    """Monta a árvore e devolve (raiz, juntas), onde `juntas` é um dict
    nome->Node para posicionar rapidamente."""
    joints = {}

    def node(name, parent, offset, box):
        n = H.Node(name, offset=offset, box=box)
        joints[name] = n
        if parent is not None:
            parent.add(n)
        return n

    # Raiz: quadril (pélvis)
    pelvis = node("pelvis", None, (0, 0, 0),
                  _box((0.30, 0.16, 0.18), (0, 0, 0), AZUL))

    # ── Tronco (sobe do quadril) ──
    spine = node("spine", pelvis, (0, 0.08, 0),
                 _box((0.26, 0.26, 0.16), (0, 0.13, 0), AZUL))
    chest = node("chest", spine, (0, 0.26, 0),
                 _box((0.32, 0.26, 0.18), (0, 0.13, 0), AZUL))
    node("head", chest, (0, 0.26, 0),
         _box((0.18, 0.20, 0.18), (0, 0.14, 0), PELE))

    # ── Braços (saem do peito) ──
    for side, sx in (("L", +1), ("R", -1)):
        sh = node(f"shoulder{side}", chest, (sx * 0.21, 0.20, 0),
                  _box((0.09, 0.28, 0.09), (0, -0.14, 0), AZUL))
        node(f"elbow{side}", sh, (0, -0.28, 0),
             _box((0.08, 0.26, 0.08), (0, -0.13, 0), PELE))

    # ── Pernas (descem do quadril) ──
    for side, sx in (("L", +1), ("R", -1)):
        hip = node(f"hip{side}", pelvis, (sx * 0.10, -0.04, 0),
                   _box((0.12, 0.42, 0.12), (0, -0.21, 0), AZUL))
        knee = node(f"knee{side}", hip, (0, -0.42, 0),
                    _box((0.10, 0.40, 0.10), (0, -0.20, 0), AZUL))
        node(f"ankle{side}", knee, (0, -0.40, 0),
             _box((0.11, 0.06, 0.22), (0, -0.03, 0.07), ESCURO))

    return pelvis, joints


def apply_pose(joints, pose):
    """Impõe uma pose (dict junta->ângulo) à figura.

    O valor de cada junta pode ser um escalar (rotação em X — o plano
    sagital, onde acontece a marcha) ou uma tupla (rx, ry, rz). Juntas
    não citadas voltam a zero, para cada quadro partir da pose neutra."""
    for name in POSE_JOINTS:
        joints[name].rot = [0.0, 0.0, 0.0]
    for name, val in pose.items():
        if name not in joints:
            continue
        if isinstance(val, (tuple, list)):
            rx, ry, rz = (list(val) + [0.0, 0.0, 0.0])[:3]
            joints[name].rot = [rx, ry, rz]
        else:
            joints[name].rot = [float(val), 0.0, 0.0]
