"""Testes do modelo hierárquico e das marchas.

Roda sem pytest:  python3 test_hierarchy.py

Os testes de cinemática (FK) usam só numpy. Os testes de renderização
usam OpenGL offscreen (moderngl+EGL) e são pulados se moderngl não
estiver instalado."""

import numpy as np

import figure as F
import hierarchy as H
import mathutils as mu
from figure import GROUND_LIFT
from gaits import walk, run


def test_fk_neutral():
    root, joints = F.build_figure()
    F.apply_pose(joints, {})
    draws = H.collect_draws(root)
    assert len(draws) == 14, f"esperado 14 ossos, veio {len(draws)}"
    head = H.joint_world_position(root, "head")
    ankleL = H.joint_world_position(root, "ankleL")
    hipL = H.joint_world_position(root, "hipL")
    assert head[1] > 0.5, "cabeça acima da raiz"
    assert ankleL[1] < -0.7, "tornozelo abaixo da raiz"
    assert hipL[0] > 0, "quadril esquerdo no lado +X"


def test_hierarchy_child_follows_parent():
    root, joints = F.build_figure()
    a0 = np.array(H.joint_world_position(root, "ankleL"))
    F.apply_pose(joints, {"hipL": 40})
    a1 = np.array(H.joint_world_position(root, "ankleL"))
    assert np.linalg.norm(a1 - a0) > 0.2, "girar o quadril deve mover o tornozelo (filho)"


def test_hierarchy_parent_independent():
    root, joints = F.build_figure()
    h0 = np.array(H.joint_world_position(root, "hipL"))
    F.apply_pose(joints, {"kneeL": 50})
    h1 = np.array(H.joint_world_position(root, "hipL"))
    assert np.linalg.norm(h1 - h0) < 1e-9, "girar o joelho não pode mover o quadril (pai)"


def test_gaits_opposite_legs():
    # pernas em oposição de fase: numa passada, um quadril à frente, o outro atrás
    for gait in (walk, run):
        pose, _ = gait(0.25)
        assert abs(pose["hipL"] + pose["hipR"]) < 1e-6, "pernas devem estar em contra-fase"


def test_gaits_distinct():
    # correr difere de caminhar: mais flexão de joelho, cotovelo e inclinação
    pw, _ = walk(0.1)
    pr, _ = run(0.1)
    assert pr["elbowL"] > pw["elbowL"] + 30, "corrida dobra mais o cotovelo"
    assert pr["spine"] > pw["spine"] + 8, "corrida inclina mais o tronco"
    assert abs(pr["hipL"]) > abs(pw["hipL"]), "corrida tem passada maior"


def _render_tests():
    try:
        from renderer import make_offscreen_renderer
    except Exception as e:  # moderngl ausente
        print("  (render tests pulados — moderngl indisponível:", repr(e)[:60], ")")
        return
    r = make_offscreen_renderer(240, 240)
    root, joints = F.build_figure()

    def frame(gait, p):
        pose, bob = gait(p)
        F.apply_pose(joints, pose)
        base = mu.translate(0, GROUND_LIFT + bob, 0)
        return r.render(H.collect_draws(root, base), base)

    img = frame(walk, 0.0)
    assert img.shape == (240, 240, 3)
    # a figura ocupa parte da tela (nem tudo é fundo)
    fg = int((img.sum(2) > 120).sum())
    assert fg > 2000, f"figura muito pequena/ausente ({fg} px)"
    # movimento: quadros diferentes do ciclo mudam a imagem
    d = np.abs(frame(walk, 0.0).astype(int) - frame(walk, 0.25).astype(int)).mean()
    assert d > 1.0, f"os quadros deveriam mudar ao longo do ciclo (dif={d:.2f})"
    # marchas distintas: walk vs run no mesmo instante diferem
    dwr = np.abs(frame(walk, 0.15).astype(int) - frame(run, 0.15).astype(int)).mean()
    assert dwr > 1.0, f"walk e run deveriam diferir (dif={dwr:.2f})"
    print("  render: figura visível, anima, e walk≠run  OK")


def main():
    tests = [test_fk_neutral, test_hierarchy_child_follows_parent,
             test_hierarchy_parent_independent, test_gaits_opposite_legs,
             test_gaits_distinct]
    for t in tests:
        t()
        print(f"  {t.__name__} OK")
    _render_tests()
    print("TODOS OS TESTES PASSARAM")


if __name__ == "__main__":
    main()
