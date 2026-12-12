#!/usr/bin/env python3
"""Testa conjecturas de curvatura contra a biblioteca de métricas.

Uma conjectura universal morre com um único contraexemplo. Sobreviver não é
prova: é licença para tentar demonstrar ou procurar um contraexemplo melhor.

Uso:
    .venv/bin/python conjecturas.py
    .venv/bin/python conjecturas.py --json
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Callable

import sympy as sp

import curvatura as cv


@dataclass
class Conjecture:
    name: str
    domain: set[str]
    predicate: Callable[[dict[str, sp.Expr], dict[str, float]], bool]
    statement: str


CONJECTURES = [
    Conjecture(
        "R = 0 em todas as métricas",
        set(cv.CASES),
        lambda inv, val: abs(val["R"]) < 1e-9,
        "O escalar de Ricci se anula para qualquer métrica da biblioteca.",
    ),
    Conjecture(
        "K = C2 em todas as métricas",
        set(cv.CASES),
        lambda inv, val: abs(val["K"] - val["C2"]) < 1e-8 * max(1.0, abs(val["K"])),
        "Kretschmann e Weyl ao quadrado coincidem em qualquer métrica.",
    ),
    Conjecture(
        "K = C2 no vácuo",
        {"schwarzschild"},
        lambda inv, val: abs(val["K"] - val["C2"]) < 1e-8 * max(1.0, abs(val["K"])),
        "No vácuo, o tensor de Riemann é o tensor de Weyl.",
    ),
    Conjecture(
        "C2 = 0 em métricas conformemente planas",
        {"ds", "flrw"},
        lambda inv, val: abs(val["C2"]) < 1e-8,
        "de Sitter e FLRW têm Weyl nulo.",
    ),
    Conjecture(
        "K >= Ricci2 em todas as métricas",
        set(cv.CASES),
        lambda inv, val: val["K"] >= val["Ricci2"] - 1e-9,
        "Kretschmann domina o quadrado do Ricci em qualquer métrica.",
    ),
    Conjecture(
        "R^2 <= 4 Ricci2 em todas as métricas",
        set(cv.CASES),
        lambda inv, val: val["R"] ** 2 <= 4 * val["Ricci2"] + 1e-8,
        "O escalar de Ricci não pode ser grande demais para o tamanho do Ricci.",
    ),
    Conjecture(
        "K >= |C2| em todas as métricas",
        set(cv.CASES),
        lambda inv, val: val["K"] >= abs(val["C2"]) - 1e-8,
        "A parte de Weyl não supera o Riemann total.",
    ),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    results = []
    for conj in CONJECTURES:
        row = {
            "conjecture": conj.name,
            "statement": conj.statement,
            "domain": sorted(conj.domain),
            "status": "SOBREVIVE",
            "counterexample": None,
        }
        for key in sorted(conj.domain):
            case = cv.CASES[key]()
            subs = {**case.params, **case.point}
            inv = cv.invariants(case)
            val = {k: cv.numeric(v, subs) for k, v in inv.items()}
            if not conj.predicate(inv, val):
                row["status"] = "MORTA"
                row["counterexample"] = {
                    "metric": key,
                    "point": {str(k): v for k, v in subs.items()},
                    "values": val,
                }
                break
        results.append(row)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0

    for row in results:
        print(f"\n## {row['conjecture']}")
        print(f"  {row['statement']}")
        print(f"  domínio: {', '.join(row['domain'])}")
        print(f"  status: {row['status']}")
        if row["counterexample"]:
            ce = row["counterexample"]
            print(f"  contraexemplo: {ce['metric']} em {ce['point']}")
            print(
                "  valores: "
                + ", ".join(f"{k}={v:.6g}" for k, v in ce["values"].items())
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
