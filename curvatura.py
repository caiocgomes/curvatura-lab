#!/usr/bin/env python3
"""Laboratório de curvatura: calcula invariantes e testa conjecturas.

Uso:
    .venv/bin/python curvatura.py --metric all
    .venv/bin/python curvatura.py --metric schwarzschild --json
    .venv/bin/python curvatura.py --metric rn --point r=3

O script é deliberadamente pequeno e explícito. Ele não usa xAct; calcula
Christoffel, Riemann, Ricci, escalar de Ricci, Kretschmann e Weyl direto das
definições, para que cada sinal e cada índice possam ser auditados.
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field
from typing import Callable

import sympy as sp

# Coordenadas e parâmetros. r > 0 é assumido apenas na hora de avaliar.
t, r, theta, phi = sp.symbols("t r theta phi", real=True)
x, y, z = sp.symbols("x y z", real=True)
M, Q, H = sp.symbols("M Q H", positive=True)


def _diag(*vals):
    return sp.Matrix(sp.diag(*vals))


def schwarzschild():
    f = 1 - 2 * M / r
    return _diag(-f, 1 / f, r**2, r**2 * sp.sin(theta) ** 2)


def reissner_nordstrom():
    f = 1 - 2 * M / r + Q**2 / r**2
    return _diag(-f, 1 / f, r**2, r**2 * sp.sin(theta) ** 2)


def de_sitter():
    f = 1 - H**2 * r**2
    return _diag(-f, 1 / f, r**2, r**2 * sp.sin(theta) ** 2)


def flrw_matter():
    # a(t) = t^(2/3), universo dominado por matéria, espacialmente plano.
    a = t ** sp.Rational(2, 3)
    return _diag(-1, a**2, a**2, a**2)


@dataclass
class Case:
    name: str
    coords: list[sp.Symbol]
    g: sp.Matrix
    params: dict[sp.Symbol, float]
    point: dict[sp.Symbol, float]
    expected: dict[str, float] = field(default_factory=dict)
    notes: str = ""


CASES: dict[str, Callable[[], Case]] = {
    "schwarzschild": lambda: Case(
        "Schwarzschild",
        [t, r, theta, phi],
        schwarzschild(),
        {M: 1.0},
        {r: 3.0, theta: math.pi / 2},
        {"R": 0.0, "K": 48.0 / 3.0**6, "C2": 48.0 / 3.0**6},
        "Vácuo esférico. K = 48 M^2 / r^6.",
    ),
    "rn": lambda: Case(
        "Reissner-Nordström",
        [t, r, theta, phi],
        reissner_nordstrom(),
        {M: 1.0, Q: 0.5},
        {r: 3.0, theta: math.pi / 2},
        {"R": 0.0},
        "Esférico com carga. R = 0; K e C2 diferem.",
    ),
    "ds": lambda: Case(
        "de Sitter (patch estático)",
        [t, r, theta, phi],
        de_sitter(),
        {H: 1.0},
        {r: 0.5, theta: math.pi / 2},
        {"R": 12.0, "Ricci2": 36.0, "K": 24.0, "C2": 0.0},
        "Maximamente simétrico. C2 = 0.",
    ),
    "flrw": lambda: Case(
        "FLRW poeira (a=t^(2/3))",
        [t, x, y, z],
        flrw_matter(),
        {},
        {t: 1.0},
        {"R": 4.0 / 3.0},
        "R = 4/(3 t^2); K não é constante.",
    ),
}


def christoffel(g: sp.Matrix, coords: list[sp.Symbol]) -> list[list[list[sp.Expr]]]:
    n = len(coords)
    ginv = g.inv()
    Gamma = [[[sp.Integer(0) for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            for c in range(n):
                s = sp.Integer(0)
                for d in range(n):
                    s += ginv[a, d] * (
                        sp.diff(g[d, b], coords[c])
                        + sp.diff(g[d, c], coords[b])
                        - sp.diff(g[b, c], coords[d])
                    )
                Gamma[a][b][c] = sp.simplify(s / 2)
    return Gamma


def riemann_up(
    Gamma: list[list[list[sp.Expr]]], coords: list[sp.Symbol]
) -> list[list[list[list[sp.Expr]]]]:
    n = len(coords)
    R = [
        [
            [[sp.Integer(0) for _ in range(n)] for _ in range(n)]
            for _ in range(n)
        ]
        for _ in range(n)
    ]
    for a in range(n):
        for b in range(n):
            for c in range(n):
                for d in range(n):
                    val = sp.diff(Gamma[a][b][d], coords[c]) - sp.diff(
                        Gamma[a][b][c], coords[d]
                    )
                    for e in range(n):
                        val += Gamma[a][c][e] * Gamma[e][b][d]
                        val -= Gamma[a][d][e] * Gamma[e][b][c]
                    R[a][b][c][d] = sp.simplify(val)
    return R


def lower(g: sp.Matrix, Rup) -> list[list[list[list[sp.Expr]]]]:
    n = g.shape[0]
    Rdown = [
        [
            [[sp.Integer(0) for _ in range(n)] for _ in range(n)]
            for _ in range(n)
        ]
        for _ in range(n)
    ]
    for a in range(n):
        for b in range(n):
            for c in range(n):
                for d in range(n):
                    s = sp.Integer(0)
                    for e in range(n):
                        s += g[a, e] * Rup[e][b][c][d]
                    Rdown[a][b][c][d] = sp.simplify(s)
    return Rdown


def raise_all(g: sp.Matrix, T) -> list[list[list[list[sp.Expr]]]]:
    n = g.shape[0]
    ginv = g.inv()
    out = T
    for pos in range(4):
        novo = [
            [
                [[sp.Integer(0) for _ in range(n)] for _ in range(n)]
                for _ in range(n)
            ]
            for _ in range(n)
        ]
        for a in range(n):
            for b in range(n):
                for c in range(n):
                    for d in range(n):
                        idx = [a, b, c, d]
                        s = sp.Integer(0)
                        for e in range(n):
                            idx2 = idx.copy()
                            idx2[pos] = e
                            s += ginv[idx[pos], e] * out[idx2[0]][idx2[1]][idx2[2]][idx2[3]]
                        novo[a][b][c][d] = sp.simplify(s)
        out = novo
    return out


def invariants(case: Case) -> dict[str, sp.Expr]:
    g = case.g
    coords = case.coords
    n = len(coords)
    ginv = g.inv()
    Gamma = christoffel(g, coords)
    Rup = riemann_up(Gamma, coords)
    Rdown = lower(g, Rup)

    Ricc = [
        [sp.Integer(0) for _ in range(n)] for _ in range(n)
    ]
    for b in range(n):
        for d in range(n):
            s = sp.Integer(0)
            for a in range(n):
                s += Rup[a][b][a][d]
            Ricc[b][d] = sp.simplify(s)

    Ricc_up = ginv * sp.Matrix(Ricc) * ginv
    Ricci2 = sp.simplify(sum(Ricc[i][j] * Ricc_up[i, j] for i in range(n) for j in range(n)))
    R = sp.simplify(sum(ginv[i, j] * Ricc[i][j] for i in range(n) for j in range(n)))

    Rall = raise_all(g, Rdown)
    K = sp.simplify(
        sum(
            Rdown[a][b][c][d] * Rall[a][b][c][d]
            for a in range(n)
            for b in range(n)
            for c in range(n)
            for d in range(n)
        )
    )

    # Weyl: C_{abcd} = R_{abcd}
    # - 1/(n-2)(g_ac R_bd - g_ad R_bc + g_bd R_ac - g_bc R_ad)
    # + R/((n-1)(n-2))(g_ac g_bd - g_ad g_bc)
    Cdown = [
        [
            [[sp.Integer(0) for _ in range(n)] for _ in range(n)]
            for _ in range(n)
        ]
        for _ in range(n)
    ]
    for a in range(n):
        for b in range(n):
            for c in range(n):
                for d in range(n):
                    term = Rdown[a][b][c][d]
                    term -= (
                        g[a, c] * Ricc[b][d]
                        - g[a, d] * Ricc[b][c]
                        + g[b, d] * Ricc[a][c]
                        - g[b, c] * Ricc[a][d]
                    ) / (n - 2)
                    term += (
                        R
                        * (g[a, c] * g[b, d] - g[a, d] * g[b, c])
                        / ((n - 1) * (n - 2))
                    )
                    Cdown[a][b][c][d] = sp.simplify(term)

    Cup = raise_all(g, Cdown)
    C2 = sp.simplify(
        sum(
            Cdown[a][b][c][d] * Cup[a][b][c][d]
            for a in range(n)
            for b in range(n)
            for c in range(n)
            for d in range(n)
        )
    )

    return {"R": R, "Ricci2": Ricci2, "K": K, "C2": C2}


def numeric(expr: sp.Expr, subs: dict[sp.Symbol, float]) -> float:
    val = sp.N(expr.subs(subs), 15)
    try:
        return float(val)
    except (TypeError, ValueError):
        return float("nan")


def fmt(x: float) -> str:
    if math.isnan(x):
        return "nan"
    if abs(x) >= 1e4 or (x != 0 and abs(x) < 1e-3):
        return f"{x:.6e}"
    return f"{x:.6f}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metric", default="all", choices=["all", *CASES])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--point", default=None, help="substituição extra, ex. r=3,M=1")
    args = ap.parse_args()

    names = list(CASES) if args.metric == "all" else [args.metric]
    out = []
    for name in names:
        case = CASES[name]()
        subs = {**case.params, **case.point}
        if args.point:
            for part in args.point.split(","):
                k, v = part.split("=", 1)
                sym = {"r": r, "t": t, "theta": theta, "M": M, "Q": Q, "H": H}.get(k.strip())
                if sym is not None:
                    subs[sym] = float(v)
        inv = invariants(case)
        vals = {k: numeric(v, subs) for k, v in inv.items()}
        out.append(
            {
                "metric": case.name,
                "key": name,
                "point": {str(k): v for k, v in subs.items() if k in case.coords or k in case.params},
                "invariants": vals,
                "expected": case.expected,
                "notes": case.notes,
            }
        )

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    for item in out:
        print(f"\n## {item['metric']}")
        print(f"ponto: {item['point']}")
        for k, v in item["invariants"].items():
            print(f"  {k:8s} = {fmt(v)}")
        if item["expected"]:
            print("  esperado:")
            for k, v in item["expected"].items():
                got = item["invariants"][k]
                ok = "OK" if abs(got - v) < 1e-7 * max(1.0, abs(v)) else "DIVERGE"
                print(f"    {k}: {fmt(got)} vs {fmt(v)}  [{ok}]")
        print(f"  nota: {item['notes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
