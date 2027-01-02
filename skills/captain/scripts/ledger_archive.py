#!/usr/bin/env python3
"""Move finished parts of a captain ledger into an archive file next to it.

The ledger is read at every start, so it must stay small. This moves what no run
needs any more and loses nothing: every line is afterwards in one of the two files.

  ledger_archive.py <ledgers/project.md>            show what would move
  ledger_archive.py <ledgers/project.md> --apply    move it

Archive: <folder of the ledger>/archiv/<project>-<YYYY-MM>.md, only appended to.

Kept is everything of today and everything since the start of the previous run, and,
however old: open questions, threads that are not closed, plans with such a thread,
answered questions that came from such a thread or that it or an open plan names, the lines about the
standing approval, the last night list line, and all other sections.

Exit codes: 0 done or nothing to do, 1 stopped without a change, 2 wrong call.
"""
import argparse
import collections
import datetime
import os
import re
import sys
import tempfile

DATE = re.compile(r"(\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}))?")
LARGE = 150_000


CLOSED = re.compile(
    r"\s*(?:\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?\s*,\s*)?geschlossen\b(?!.*(?:offen|nicht|wartet))")


def dates(text, without_clock="23:59"):
    found = []
    for day, clock in DATE.findall(text):
        try:
            found.append(datetime.datetime.fromisoformat(f"{day} {clock or without_clock}"))
        except ValueError:
            pass
    return found


def cut(text, pattern):
    """Split before every line that matches; the first part is what stands before."""
    starts = [m.start() for m in re.finditer(pattern, text, re.M)]
    edges = [0, *starts, len(text)]
    return [text[a:b] for a, b in zip(edges, edges[1:])]


def title(section):
    return section.split("\n", 1)[0][3:].strip()


def keep_from(header, log, now):
    """Start of the previous run, but at the latest the start of today."""
    today = datetime.datetime.combine(now.date(), datetime.time())
    run = re.search(r"^- Aktueller Lauf:(.*)$", header, re.M)
    current = (dates(run.group(1), "00:00") if run else []) or [None]
    starts = [dates(e)[0] for e in log if re.search(r"·\s*Lauf gestartet", e) and dates(e)]
    earlier = [s for s in starts if current[0] is None or s < current[0]]
    return min(today, max(earlier, default=today))


def is_closed(thread):
    ends = re.findall(r"^- Ende:(.*)$", thread, re.M)
    # "geschlossen (..., in T3 nicht mehr offen)" confirms the end, it does not take it back.
    ends = [end.replace("nicht mehr offen", "") for end in ends]
    return bool(ends) and all(CLOSED.match(end) for end in ends)


def split(text, now):
    """Return the new ledger and {section: [moved parts]}."""
    header, *sections = cut(text, r"^## ")
    by_title = {title(s): s for s in sections}
    log = cut(by_title.get("Laufprotokoll", ""), r"^- \d{4}-\d{2}-\d{2}")[1:]
    limit = keep_from(header, log, now)

    def old(part):
        return bool(dates(part)) and max(dates(part)) < limit

    live = [b for b in cut(by_title.get("Threads", ""), r"^### ")[1:] if not is_closed(b)]
    live += [b for b in cut(by_title.get("Plan", ""), r"^### ")[1:]
             if "geschlossen" not in b.split("\n", 1)[0]]
    live_text = "\n".join(live)
    live_ids = {i for line in re.findall(r"^- Thread:.*$", live_text, re.M)
                for i in re.findall(r"`([^`]+)`|t3-thread://v2/[^/)]+/([^)\s]+)", line)
                for i in i if i}

    def question_goes(block):
        head = block.split("\n", 1)[0]
        number = re.match(r"### (F-\d+)\b", head)
        done = re.match(r"\s*(beantwortet|zurückgezogen|ersetzt)\b", head.split("·")[-1])
        source = "\n".join(re.findall(r"^- Quell-Thread:.*$", block, re.M))
        return bool(number and done and old(block)
                    and not re.search(number.group(1) + r"(?!\d)", live_text)
                    and not any(i in source for i in live_ids))

    def plan_goes(block):
        head = block.split("\n", 1)[0]
        name = re.match(r"### (PLAN-\d{4}-\d{2}-\d{2})\b", head)
        if not name or "geschlossen" not in head or not old(head):
            return False
        if re.search(r"^- Anfrage nach Planschluss: offen$", block, re.M):
            return False
        ids = re.findall(r"^- (?:Thread|Fehlstart):.*$", block, re.M)
        ids = [i for line in ids for i in re.findall(r"`([^`]+)`", line)]
        return not any(x in live_text for x in [name.group(1), *ids])

    last_night = max((i for i, e in enumerate(log) if "Nachtliste geschrieben" in e),
                     default=-1)

    def entry_goes(entry):
        day = dates(entry)[0] if dates(entry) else None
        return (day is not None and day < limit
                and not re.search(r"Dauerfreigabe (gesetzt|zurückgenommen)", entry)
                and not (last_night >= 0 and entry is log[last_night]))

    moved, result = {}, [header]
    for section in sections:
        name = title(section)
        if name == "Laufprotokoll":
            head = cut(section, r"^- \d{4}-\d{2}-\d{2}")[0]
            parts, goes = log, entry_goes
        elif name in ("Braucht dich", "Plan", "Threads"):
            head, *parts = cut(section, r"^### ")
            goes = {"Braucht dich": question_goes, "Plan": plan_goes,
                    "Threads": lambda b: is_closed(b) and old(b)}[name]
        else:
            result.append(section)
            continue
        gone = [p for p in parts if goes(p)]
        stay = [p for p in parts if not goes(p)]
        if gone:
            moved[name] = gone
            if not stay and not head.split("\n", 1)[-1].strip():
                stay = ["keine\n\n"]
            elif section is not sections[-1] and not "".join([head, *stay]).endswith("\n\n"):
                stay.append("\n")
        result.append("".join([head, *stay]))
    return "".join(result), moved


def lines(text):
    return collections.Counter(x for x in text.splitlines() if x.strip())


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    """Replace the file in one step, so that a crash leaves the old one whole."""
    folder = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".archive-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def main(argv=None, now=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("ledger")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    now = now or datetime.datetime.now()
    path = os.path.realpath(args.ledger)

    try:
        text = read(path)
    except (OSError, UnicodeDecodeError) as error:
        print(f"cannot read the ledger: {error}", file=sys.stderr)
        return 2
    if not re.search(r"^## Laufprotokoll\s*$", text, re.M):
        print("this is no ledger: no section Laufprotokoll", file=sys.stderr)
        return 2

    new, moved = split(text, now)
    size = f"{len(text.encode()) // 1000} KB"
    if not moved:
        print(f"nothing to move, {size}")
    else:
        parts = "\n".join(p for part in moved.values() for p in part)
        lost = lines(text) - (lines(new) + lines(parts))
        if lost:
            print(f"stopped, {sum(lost.values())} lines would be lost", file=sys.stderr)
            return 1
        project = os.path.splitext(os.path.basename(path))[0]
        archive = os.path.join(os.path.dirname(path), "archiv",
                               f"{project}-{now:%Y-%m}.md")
        counts = ", ".join(f"{name} {len(part)}" for name, part in moved.items())
        print(f"{'moved' if args.apply else 'would move'}: {counts}; "
              f"{size} -> {len(new.encode()) // 1000} KB; archive {archive}")
        if args.apply:
            addition = "".join(
                f"# {name}, ausgelagert {now:%Y-%m-%d %H:%M}\n\n"
                + "".join(part).rstrip("\n") + "\n\n" for name, part in moved.items())
            if read(path) != text:
                print("stopped, the ledger has changed meanwhile", file=sys.stderr)
                return 1
            os.makedirs(os.path.dirname(archive), exist_ok=True)
            before = read(archive) if os.path.exists(archive) else ""
            write(archive, before + addition)
            write(path, new)
    if len(new.encode()) > LARGE:
        parts = sorted(((len(s.encode()) // 1000, title(s)) for s in cut(new, r"^## ")[1:]),
                       reverse=True)[:3]
        print("still large: " + ", ".join(f"{name} {kb} KB" for kb, name in parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
