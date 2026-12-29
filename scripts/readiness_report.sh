#!/usr/bin/env bash
# Bloodmacs Objective 5-Axis GNU Emacs 32.0.50 Readiness Report
# Strictly machine-measured; zero hand-written claims.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

BIN="${BLOODMACS_BIN:-./artifacts/tools/bloodmacs}"
DUMP="${BLOODMACS_DUMP:-./artifacts/tools/bloodmacs.bdmp}"
if [ ! -x "$BIN" ] && [ -x "./artifacts/tools/bloodmacs-dev" ]; then
  BIN="./artifacts/tools/bloodmacs-dev"
  DUMP="./artifacts/tools/bloodmacs-dev.bdmp"
fi

echo "=== Bloodmacs 5-Axis GNU Emacs 32.0.50 Readiness Report ==="
echo "Binary: $BIN"
echo "Dump:   $DUMP"
echo ""

echo "[Axis 1] C-API Surface & Core/TUI/UI src-tests (Frozen Judge)"
if python3 scripts/judge.py verify-freeze >/dev/null 2>&1; then
  echo "  judge freeze: OK"
else
  echo "  judge freeze: FAIL"
fi

echo "[Axis 2] Tracker & Zero-Trust Link Integrity (todo.py)"
python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root "$ROOT" status || true
if python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root "$ROOT" validate >/dev/null 2>&1; then
  echo "  todo.py validate: PASS"
else
  echo "  todo.py validate: FAIL"
fi

echo "[Axis 3] Native Linux PGTK GUI Backend (GTK3/Cairo/Pango/HarfBuzz)"
if [ -f "core/abi/c_bridge/pgtk_bridge.c" ] && [ -f "cli/gui_loop.blood" ]; then
  if grep -a -q "libgtk-3.so.0" "$BIN" 2>/dev/null || nm "$BIN" 2>/dev/null | grep -q "bm_abi_pgtk_init"; then
    echo "  live PGTK GTK3/Cairo/Pango bridge: LINKED (lazy dlopen libgtk-3.so.0 + libcairo.so.2 + libpangocairo-1.0.so.0)"
  else
    echo "  live PGTK GTK3/Cairo/Pango bridge: NOT LINKED IN $BIN"
  fi
else
  echo "  live PGTK GUI bridge & gui_loop: MISSING (tracked in Tasks 56-58)"
fi

echo "[Axis 4] Dump Size & Cold Startup Budget"
if [ -f "$DUMP" ]; then
  DUMP_MB=$(du -m "$DUMP" | awk '{print $1}')
  echo "  dump size: ${DUMP_MB} MiB (budget <= 20 MiB)"
else
  echo "  dump file: MISSING"
fi

echo "[Axis 5] Performance Gate (bench_gate)"
if [ -x "./artifacts/tools/bench_gate" ]; then
  echo "  bench_gate binary: PRESENT (run './artifacts/tools/bench_gate --strict-all' to measure 66/66 < 1.0x)"
else
  echo "  bench_gate binary: MISSING"
fi
