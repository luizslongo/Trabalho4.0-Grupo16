"""As duas marchas do personagem — CAMINHAR e CORRER.

O enunciado exige DOIS tipos de movimentação. Cada marcha é uma função do
`fase` p ∈ [0, 1) (um ciclo completo = uma passada de cada perna) que
devolve os ângulos das juntas (graus) e o deslocamento vertical do quadril
(o "sobe-e-desce"). As pernas ficam em oposição de fase (meia passada de
diferença) e os braços balançam em contra-fase às pernas do mesmo lado.

Diferenças que caracterizam cada marcha:
  - CAMINHAR: amplitudes moderadas, joelhos pouco flexionados, cotovelos
    quase retos, tronco quase ereto, um pé sempre próximo ao chão.
  - CORRER: amplitudes grandes, joelhos bem altos, cotovelos ~90°, tronco
    inclinado à frente, quadril sobe mais (fase de voo)."""

import numpy as np


def _osc(p, phase=0.0):
    return np.sin(2.0 * np.pi * p + phase)


def _knee(p, amp, base, phase):
    """Flexão do joelho: uma dobra por passada (durante o balanço da
    perna). max(0, ...) mantém o joelho só flexionando (nunca hiper-
    estende)."""
    return amp * max(0.0, _osc(p, phase)) + base


def walk(p):
    """Marcha de caminhada. Devolve (pose, bob)."""
    h = 26.0 * _osc(p)
    pose = {
        "hipL": h,        "hipR": -h,
        "kneeL": _knee(p,        24.0, 6.0, -1.3),
        "kneeR": _knee(p + 0.5,  24.0, 6.0, -1.3),
        "shoulderL": -18.0 * _osc(p),  "shoulderR": 18.0 * _osc(p),
        "elbowL": 20.0,   "elbowR": 20.0,
        "spine": 6.0,     "head": -3.0,
        "ankleL": -6.0,   "ankleR": -6.0,
    }
    bob = 0.028 * abs(_osc(p))
    return pose, bob


def run(p):
    """Marcha de corrida. Devolve (pose, bob)."""
    h = 43.0 * _osc(p)
    pose = {
        "hipL": h,        "hipR": -h,
        "kneeL": _knee(p,        62.0, 16.0, -0.7),
        "kneeR": _knee(p + 0.5,  62.0, 16.0, -0.7),
        "shoulderL": -44.0 * _osc(p),  "shoulderR": 44.0 * _osc(p),
        "elbowL": 88.0,   "elbowR": 88.0,
        "spine": 20.0,    "head": -8.0,
        "ankleL": -12.0,  "ankleR": -12.0,
    }
    bob = 0.10 * abs(_osc(p)) + 0.03
    return pose, bob


GAITS = {"walk": walk, "run": run}
