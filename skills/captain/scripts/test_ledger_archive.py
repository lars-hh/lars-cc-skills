#!/usr/bin/env python3
"""Tests for ledger_archive.py. Every test works in a temporary folder.

Run: python3 -m unittest skills/captain/scripts/test_ledger_archive.py -v
"""
import collections
import contextlib
import datetime
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import ledger_archive as la  # noqa: E402

NOW = datetime.datetime(2026, 12, 27, 19, 0)

LEDGER = """# Captain: demo

- Hauptzweig: `main`
- Captain-Thread: [x](t3-thread://v2/e/captain)
- Aktueller Lauf: 2026-12-27 19:00, einfangen
- Nächste Frage: F-6

## Braucht dich

### F-1 · Entscheidung · beantwortet

- Frage: old?
- Beantwortet: 2026-12-24 10:00

### F-2 · Entscheidung · offen

- Frage: still open?
- Gestellt: 2026-12-24 10:00

### F-3 · Freigabe · beantwortet

- Frage: old, but an open thread rests on it
- Beantwortet: 2026-12-24 11:00

### F-4 · Freigabe · beantwortet

- Frage: answered without a date

### F-5 · Freigabe · beantwortet

- Beantwortet: 2026-12-27 09:00

## Freigaben dieses Laufs

keine

## Plan

### PLAN-2026-12-24 · geschlossen

#### P-1 · gestartet · done

- Thread: `t-closed` · [a](t3-thread://v2/e/t-closed)

### PLAN-2026-12-25 · geschlossen

#### P-1 · gestartet · still going

- Thread: `t-open` · [b](t3-thread://v2/e/t-open)

### PLAN-2026-12-27 · offen

#### P-1 · wartet · today

## Threads

### closed long ago

- Thread: `t-closed` · [a](t3-thread://v2/e/t-closed)
- Letzte Aktion: 2026-12-24 12:00, geschlossen
- Ende: geschlossen

### closed in T3 with an open pull request

- Letzte Aktion: 2026-12-24 12:00
- Ende: in T3 geschlossen, PR offen

### open

- Thread: `t-open` · [b](t3-thread://v2/e/t-open)
- Beleg: Entscheidung F-3
- Letzte Aktion: 2026-12-24 12:00
- Ende: offen

## Nachtliste

keine

## Feste Entscheidungen

- 2026-12-01: never touch this (F-1)

## Laufprotokoll

- 2026-12-24 09:00 · einfangen 1 · A · Lauf gestartet
- 2026-12-24 09:10 · einfangen 3 · A · something
  that goes on in a second line
- 2026-12-24 09:20 · einfangen 3 · A · Dauerfreigabe gesetzt: „ja“
- 2026-12-24 09:30 · einfangen 3 · A · Dauerfreigabe gesetzt, mit Ausrollen: „ja, auch live“
- 2026-12-24 23:00 · feierabend 3 · A · Nachtliste geschrieben, 2 Einträge
- 2026-12-26 10:00 · einfangen 1 · A · Lauf gestartet
- 2026-12-27 19:00 · einfangen 1 · A · Lauf gestartet
"""


def lines(text):
    return collections.Counter(x for x in text.splitlines() if x.strip())


class Split(unittest.TestCase):
    def setUp(self):
        self.new, self.moved = la.split(LEDGER, NOW)
        self.old = "\n".join(t for part in self.moved.values() for t in part)

    def test_answered_question_moves(self):
        self.assertNotIn("### F-1 ·", self.new)
        self.assertIn("### F-1 ·", self.old)

    def test_questions_that_stay(self):
        for n in (2, 3, 4, 5):  # open, still used, no date, recent
            self.assertIn(f"### F-{n} ·", self.new)

    def test_closed_plan_moves_only_without_an_open_thread(self):
        self.assertIn("### PLAN-2026-12-24", self.old)
        self.assertIn("### PLAN-2026-12-25", self.new)
        self.assertIn("### PLAN-2026-12-27", self.new)

    def test_old_closed_plan_with_unresolved_launch_stays(self):
        original = "### PLAN-2026-12-24 · geschlossen"
        marker = "- Anfrage nach Planschluss: offen"
        updated = LEDGER.replace(original, f"{original}\n\n{marker}")
        kept, moved = la.split(updated, NOW)
        self.assertIn(original, kept)
        self.assertIn(marker, kept)
        self.assertFalse(any(original in plan for plan in moved.get("Plan", [])))

    def test_threads(self):
        self.assertIn("### closed long ago", self.old)
        self.assertIn("### closed in T3 with an open pull request", self.new)
        self.assertIn("### open\n", self.new)

    def test_log(self):
        self.assertIn("that goes on in a second line", self.old)
        self.assertIn("Dauerfreigabe gesetzt:", self.new)
        self.assertIn("Dauerfreigabe gesetzt, mit Ausrollen:", self.new)
        self.assertIn("Nachtliste geschrieben", self.new)
        self.assertIn("2026-12-26 10:00", self.new)
        self.assertNotIn("2026-12-24 09:00", self.new)

    def test_decisions_and_header_untouched(self):
        self.assertIn("never touch this", self.new)
        self.assertTrue(self.new.startswith(LEDGER[: LEDGER.index("## Braucht")]))

    def test_nothing_is_lost(self):
        self.assertEqual(lines(LEDGER), lines(self.new) + lines(self.old))

    def test_second_run_moves_nothing(self):
        again, moved = la.split(self.new, NOW)
        self.assertEqual(again, self.new)
        self.assertFalse(moved)

    def test_previous_run_long_ago_keeps_everything_since(self):
        text = LEDGER.replace(
            "- 2026-12-26 10:00 · einfangen 1 · A · Lauf gestartet\n", "")
        new, _ = la.split(text, NOW)
        self.assertIn("2026-12-24 09:10", new)

    def test_emptied_section_says_keine(self):
        text = ("# x\n\n## Threads\n\n### a\n\n- Letzte Aktion: 2026-12-01 10:00\n"
                "- Ende: geschlossen\n\n## Laufprotokoll\n\nkeine\n")
        new, _ = la.split(text, NOW)
        self.assertIn("## Threads\n\nkeine\n\n## Laufprotokoll", new)

    def stays(self, old, new, sign):
        self.assertEqual(LEDGER.count(old), 1)
        self.assertIn(sign, la.split(LEDGER.replace(old, new), NOW)[0])

    def test_other_runs_are_no_start(self):
        self.stays("- 2026-12-27 19:00 · einfangen 1 · A · Lauf gestartet\n",
                   "- 2026-12-26 18:00 · einfangen 3 · A · CI-Lauf gestartet für #14\n",
                   "2026-12-26 10:00")

    def test_run_without_a_clock(self):
        self.stays("Aktueller Lauf: 2026-12-27 19:00,", "Aktueller Lauf: 2026-12-27,",
                   "2026-12-26 10:00")

    def test_question_not_really_answered(self):
        for word in ("unbeantwortet", "teilweise beantwortet"):
            self.stays("### F-1 · Entscheidung · beantwortet",
                       f"### F-1 · Entscheidung · {word}", "### F-1 ·")

    def test_question_of_an_open_thread(self):
        self.stays("- Frage: old?", "- Quell-Thread: [b](t3-thread://v2/e/t-open)",
                   "### F-1 ·")

    def test_thread_not_really_closed(self):
        old = "geschlossen\n- Ende: geschlossen"
        for end in ("nicht geschlossen", "in T3 geschlossen, PR #7 wartet auf Merge",
                    "geschlossen, PR #7 wartet", "geschlossen\n- Ende: offen"):
            self.stays(old, f"x\n- Ende: {end}", "### closed long ago")

    def test_thread_closed_with_a_date(self):
        new, _ = la.split(LEDGER.replace("geschlossen\n- Ende: geschlossen",
                          "x\n- Ende: 2026-12-24 12:00, geschlossen"), NOW)
        self.assertNotIn("### closed long ago", new)

    def test_thread_closed_and_no_longer_open(self):
        new, _ = la.split(LEDGER.replace("geschlossen\n- Ende: geschlossen", "x\n- Ende: "
                          "geschlossen (2026-12-24 nachgetragen, in T3 nicht mehr offen)"), NOW)
        self.assertNotIn("### closed long ago", new)
        self.stays("geschlossen\n- Ende: geschlossen",
                   "x\n- Ende: geschlossen, in T3 nicht mehr offen, PR #7 wartet",
                   "### closed long ago")

    def test_impossible_date(self):
        self.stays("### PLAN-2026-12-24", "### PLAN-2026-02-30", "PLAN-2026-02-30")

    def test_unknown_sections_stay(self):
        text = LEDGER + "\n## Eigenes\n\n- 2026-01-01 10:00 · mine\n"
        new, _ = la.split(text, NOW)
        self.assertIn("2026-01-01 10:00 · mine", new)


class Main(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = os.path.join(tmp.name, "demo.md")
        self.archive = os.path.join(tmp.name, "archiv", "demo-2026-12.md")
        self.write(LEDGER)

    def write(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = la.main([self.path, *args], now=NOW)
        return code, out.getvalue()

    def test_dry_run_writes_nothing(self):
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("would move", out)
        self.assertEqual(self.read(self.path), LEDGER)
        self.assertFalse(os.path.exists(self.archive))

    def test_apply_keeps_every_line(self):
        code, _ = self.run_main("--apply")
        self.assertEqual(code, 0)
        both = lines(self.read(self.path)) + lines(self.read(self.archive))
        self.assertFalse(lines(LEDGER) - both)

    def test_archive_is_appended(self):
        self.run_main("--apply")
        first = self.read(self.archive)
        self.write(LEDGER)
        self.run_main("--apply")
        self.assertTrue(self.read(self.archive).startswith(first))
        self.assertGreater(len(self.read(self.archive)), len(first))

    def test_nothing_to_do(self):
        self.run_main("--apply")
        before = self.read(self.archive)
        code, out = self.run_main("--apply")
        self.assertEqual((code, self.read(self.archive)), (0, before))
        self.assertIn("nothing to move", out)

    def test_changed_while_running_writes_nothing(self):
        real = la.split

        def edit(text, now):
            self.write(LEDGER + "- 2026-12-27 19:01 · new line\n")
            return real(text, now)

        with mock.patch.object(la, "split", edit):
            code, _ = self.run_main("--apply")
        self.assertEqual(code, 1)
        self.assertIn("new line", self.read(self.path))
        self.assertIn("### F-1 ·", self.read(self.path))
        self.assertFalse(os.path.exists(self.archive))

    def test_a_lost_line_stops_it(self):
        with mock.patch.object(la, "split", lambda t, n: ("# x\n", {"Threads": ["a"]})):
            code, _ = self.run_main("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(self.read(self.path), LEDGER)

    def test_not_a_ledger(self):
        self.write("hello\n")
        self.assertEqual(self.run_main("--apply")[0], 2)
        self.assertEqual(la.main([self.path + ".missing"], now=NOW), 2)


if __name__ == "__main__":
    unittest.main()
