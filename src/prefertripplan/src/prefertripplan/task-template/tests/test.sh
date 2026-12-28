#!/bin/bash
set -euo pipefail

mkdir -p /logs/verifier
python3 -I /tests/grade.py
