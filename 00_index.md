# bloodmacs — индекс рабочего пространства

1. Прочитай [TZ.md](TZ.md) (требования `FR-01..12` с ревизией 2026-12-26, `NFR-01..10`), [AGENTS.md](AGENTS.md), [TODO.md](TODO.md) (30 задач, 3 волны `Core -> TUI -> UI` с явными `RETRO` и `WAVE-EXIT`) и `docs/contracts/`.
2. Проверь состояние трекером и замороженным судьёй (обязательно exit 0):
   ```sh
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs validate
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs audit-links
   python3 scripts/judge.py verify-freeze
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs next
   ```
   Быстрый внутренний цикл разработки по задаче `NN`:
   ```sh
   python3 scripts/judge.py dev-loop --task NN
   ```
3. **Политика Zero Trust:** каждый новый файл/модуль обязан иметь причину в `TZ.md`/`tasks/`, быть подключён в живой `./artifacts/tools/bloodmacs` и проверяться реальным оракулом (`./scripts/parity_report.sh`). Запрещены `compat/`-клоны и переписывание `.el` на Blood.
4. **Сборки на хосте строго последовательно и в минимальном приоритете:** `ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 blood ...`.
5. Замороженный оракул (`emacs/`, `emacs/test/`, `artifacts/oracle/`, внешние пакеты, Doom Emacs) не редактируется.
6. Глобальные правила и скиллы: `/home/veschin/.gemini/config/GEMINI.md`, `/home/veschin/.gemini/config/skills/rdd/SKILL.md`, `/home/veschin/.gemini/config/skills/blood-lang/SKILL.md`.
