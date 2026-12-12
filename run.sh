#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
.venv/bin/python curvatura.py --metric all | tee resultados_curvatura.txt
.venv/bin/python conjecturas.py | tee resultados_conjecturas.txt
