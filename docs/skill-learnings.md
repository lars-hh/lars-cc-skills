# Skill Learnings — lars-cc-skills

Zentrale Learnings-Datei für die Skills dieses Toolkits. Jeder Skill hat
eine Sektion; bei Problemen oder neuen Erkenntnissen wird hier **angehängt** (nicht überschrieben).

## Heimat & Abgrenzung

- **Toolkit-Skill-Learnings leben HIER**, im Repo. Die Datei reist mit jedem `git push` auf GitHub
  und in jede Cloud-Session — Skill und seine Learnings bleiben eine Einheit.
- **NICHT** im Second-Brain-Vault: `brain/skill-learnings.md` ist ausschließlich für die
  `/brain:*`-Skills (vault-gekoppelt). Keine Toolkit-Skill-Learnings dorthin.
- Abweichungen vom Upstream (Attribution, bewusste Divergenz, deferred Work) gehören weiterhin in
  `skills/<name>/origin.yaml` (`divergence_notes` / `known_deviations`). **Diese Datei** ist für
  *laufende* Erkenntnisse aus Nutzung/Test/Wartung — nicht für Attribution.

## Append-Konvention

Pro Eintrag eine Zeile, datiert, optional mit Label:

```
- YYYY-MM-DD (Label): <Erkenntnis / Problem / Fix>
```

Labels z. B. `(Build)`, `(Audit)`, `(Live-Test)`, `(Fix)`. Bestehende Einträge nicht löschen,
nur ergänzen. Pflege durch den Maintainer (Lars) — Consumer haben kein Write-Recht aufs Repo.

---

## changelog-skill

*(Upstream: myl7/changelog-skill — vanilla, Apache-2.0.) Noch keine Learnings erfasst.*

## mermaid-diagram-specialist

*(Upstream: davila7/claude-code-templates — vanilla + 6 references.) Noch keine Learnings erfasst.*

## repomix

- 2026-08-13 (Live-Test): CLI war auf dem Mac nicht installiert → Skill unbenutzbar. `brew install repomix` (v1.18.0, zieht node) behoben. Live gegen `skills/spike/` gepackt: 6 Dateien → 4.568 Tokens, Per-File-Breakdown + Security-Check laufen. Skill funktioniert end-to-end.

## security-auditor

*(Upstream: alirezarezvani/claude-skills — refined: marketplace-compliance mode + `marketplace_audit.sh`.) Noch keine Learnings erfasst.*

## create-plans

*(Upstream: glittercowboy/taches-cc-resources — vanilla As-is-Import 2026-06-23, Reshape deferred.) Noch keine Learnings erfasst.*

## create-meta-prompts

*(Upstream: glittercowboy/taches-cc-resources — vanilla As-is-Import 2026-06-23, Reshape deferred.) Noch keine Learnings erfasst.*

## create-agent-skills

*(Upstream: glittercowboy/taches-cc-resources — vanilla As-is-Import 2026-06-23, Reshape deferred.) Noch keine Learnings erfasst.*

## create-slash-commands

*(Upstream: glittercowboy/taches-cc-resources — vanilla As-is-Import 2026-06-23, Reshape deferred.) Noch keine Learnings erfasst.*

## create-subagents

*(Upstream: glittercowboy/taches-cc-resources — vanilla As-is-Import 2026-06-23, Reshape deferred.) Noch keine Learnings erfasst.*

## setup-ralph

*(Upstream: glittercowboy/taches-cc-resources — vanilla As-is-Import 2026-06-23, Reshape deferred.) Noch keine Learnings erfasst.*

## spike

- 2026-07-12 (Build): Erstes authored From-scratch-Skill des Toolkits. Design in 11-Fragen-Session fixiert (Triage-Router, 4-Fragen-Charter-Gate, P0–P5, Config-Ablage, 4-Token-Verdicts, Iterations-Budget). Prior-Art nur als Inspiration (dan-the-dev, kieranpotts, mattpocock, strelov1, gsd-spike). Erst-Test: get-brief-Retest geplant.
- 2026-07-12 (Ersttest, get-brief-Retest, REFUTED): (a) Bei 10-min-Spikes fühlen sich 4 sequenzielle Charter-Runden schwer an — Nutzer der Frage-Schärfe bewusst auf --quick hinweisen oder Q2/Q3 als Batch bestätigen lassen (charter.md-Anpassung erwägen). (b) Realer Stub-Fall mitten im Spike (PoV-Tracker-Frage) funktionierte: lesen-statt-spiken beantwortete sie, Rest als Index-Kandidat geparkt. (c) Design-Limitation: existiert eine User-Config, ist der No-Config-Default auf derselben Maschine nicht mehr natürlich testbar (Resolution-Order) — Default-Test braucht frische Umgebung; für v1 als offen dokumentiert.
- 2026-12-24 (Test): With the English description the smaller model did not even load the skill for "Mach mal einen Spike dazu" (0 of 2, the larger one 2 of 2); "Probier kurz aus, ob …" loaded it in 0 of 4 and stays out on purpose. With the occasions in the owner's language up front, and one test sentence close to an example in the text, it was 12 of 12, and silent for a quick try and a README change (4 of 4).

## compass

- 2026-08-13 (Build): Zweites authored From-scratch-Skill. Stufe 1 von vier (Dateien + Modi start/check/capture/wrap, ohne Hooks); Stufen 2–4 = Wiedervorlage-State, SessionStart-Recall, Stop-Sicherheitsnetz. Design aus Grill + drei Recherche-Läufen, entschieden in PROPOSAL.md (Design-Docs bleiben in ~/Desktop/claude/compass/, dürfen NICHT ins Skill-Verzeichnis — sync-skills.sh kopiert per `cp -R` ungefiltert und würde sie in jedes Projekt-Repo tragen). Kernentscheidung: Capture im Moment der Erkenntnis, nie als Sammellauf am Session-Ende.
- 2026-08-13 (Design, Koexistenz): compass hat vier **Rollen**, nicht vier feste Dateien — ROADMAP/DECISIONS werden adoptiert falls vorhanden (`.planning/ROADMAP.md` von GSD, Root-`ROADMAP.md`), BACKLOG/HANDOFF gehören immer compass. Regel: was compass besitzt schreibt es, was es adoptiert liest es nur. Ein Planungs-Framework im Repo ist ausdrücklich KEIN Abbruchgrund (der Design-Agent schlug das vor, Lars hat es dreimal anders entschieden) — compass liefert dort die andere Hälfte: fangen und Drift melden gegen die fremde Roadmap.
- 2026-08-13 (Design, Zweifelsfall): Rollen-Auflösung geht über **Inhalt**, nicht über Dateinamen. Belegt an Geldwerk: Root-`DECISIONS.md` heißt so, ist aber unter dem Titel „konsolidierter Architektur-Stand" ein Research-Konsolidat ohne eine einzige Entscheidung. Ein Namensabgleich hätte es adoptiert und danach Entscheidungen gegen ein Dokument geprüft, das keine enthält. Bei Zweifel einmal fragen, Antwort in `.compass/config.md`, nie wieder fragen.
- 2026-08-13 (Design, Abweichungen von PROPOSAL.md): (a) 4-Zeichen-Base36-ID pro Backlog-Item, unveränderlich — PROPOSAL verlangt Wiedervorlage-State ab Stufe 2, gibt ihm aber keinen Schlüssel; textabgeleitete Keys brechen beim ersten Umformulieren. (b) Dritte Sektion `## Closed` als Stufe-1-Mute-Liste, sonst wächst die Datei zur Tapete. (c) Struktur-Tokens englisch (Prosa in Nutzersprache), weil sie ab Stufe 2 maschinell geparst werden — gleiche Doktrin wie spikes englische Verdict-Tokens. (d) Jaccard ≥ 0,65 ist in Stufe 1 nicht implementierbar (`backlog_scan.py` liegt im Vault unter `.agents/scripts/`, aus einem fremden Repo unerreichbar, und Stufe 1 liefert keine Skripte) → Dublettencheck im Modell, Schwelle für Stufe 2 aufgehoben. (e) `.compass/state.json` steht in PROPOSALs Dateitabelle ohne Stufenmarker und liest sich wie Stufe 1 — ist Stufe 2, in Stufe 1 wird keins geschrieben.
- 2026-08-13 (Design, Ehrlichkeit): PROPOSALs Kernversprechen „nichts darf durch die Lappen gehen" wird von Stufe 1 nicht eingelöst und das Dokument sagt das nicht. Ohne Hooks fängt compass nur, was im Kontext liegt und auffällt; `check` liest für Capture-Drift ausschließlich das laufende Gespräch. Steht als Limitation wörtlich im Skill — ein Skill, das Deckung suggeriert und still Dinge verliert, wiederholt genau den Fehler, gegen den es gebaut wurde.
- 2026-08-13 (Sicherheit): `allowed-tools` mit per-Kommando-Allowlist statt blankem `Bash` (das spike legitim trägt, weil P3-Experimente beliebige Kommandos brauchen). compass' Kommandoset ist geschlossen: vier git-Lesebefehle + drei gh-Calls. Nebeneffekt und eigentlicher Grund: „compass committet nie" ist damit erzwungen statt versprochen — `git commit` ist gar nicht erreichbar.
- 2026-08-13 (Tooling, BLOCKIERT): Die Description-Optimierung des skill-creator (`scripts/run_loop.py`, 20 Trigger-Queries) laeuft **nicht aus einer laufenden Claude-Code-Session heraus**. Jeder genestete `claude -p`-Subprozess scheitert mit `Failed to authenticate. API Error: 401 OAuth access token has been revoked` — auch bei einem trivialen Prompt, auch mit `env -u CLAUDECODE` (das Skript entfernt die Variable selbst, das reicht nicht). Bekannter Bug, anthropics/claude-code#77213, CC 2.1.220. Zwei Fallen dabei, beide teuer: (a) Der Lauf meldete `Train: 18/36, precision=100% recall=0%` — das liest sich wie „das Skill triggert nie", war aber ausschliesslich die fehlgeschlagene Auth; jeder der 30 Laeufe lieferte den 401-Text statt einer Antwort. Ein Recall von exakt 0 bei gleichzeitig „perfekter" Precision ist deshalb IMMER erst als kaputtes Messinstrument zu behandeln, nie als Skill-Befund. (b) `run_loop.py --report <pfad>` schreibt seine Live-Report-Datei, BEVOR `--results-dir` angelegt wird → FileNotFoundError; das Zielverzeichnis vorher selbst anlegen. Fix laut Issue: `claude setup-token` und den Token als `CLAUDE_CODE_OAUTH_TOKEN` in die Umgebung des Laufs legen (nicht in die Shell-Profildatei) — dann von einer normalen Shell aus starten, nicht aus einer Session.
- 2026-08-13 (Stufe 3, vorgemerkt — teuer erlernt, NICHT neu herausfinden): (1) Hook-Ausgabe muss verschachtelt in `hookSpecificOutput` mit `hookEventName` stehen; auf Top-Level verwirft Claude Code sie still (`session-context.sh`: 4.880 B stdout → 0 B injiziert). (2) Input von stdin lesen, nicht aus Umgebungsvariablen — `CLAUDE_TOOL_NAME`/`TOOL_INPUT` setzt Claude Code nicht mehr. (3) Nach dem Bau am echten Transcript nachsehen, ob `content` nicht leer ist: ein Hook mit falscher Hülle meldet trotzdem exit 0, „läuft" ist kein Beweis. Belege: lars-hh/second-brain#120, #121, lars-hh/claude-config#1. Dazu (4): Capture hängt nie an einer Trigger-Phrase im Prompt — `remember-capture.sh` schlug auf eine System-Notification an und schrieb 20 KB Müll in die Inbox, bei genau 1 echten Treffer seit Februar.
- 2026-09-13 (Refinement): Stufe-1-Vertrag vereinheitlicht: ein klarer lokaler Capture-Auftrag autorisiert das Schreiben bereits; eigene Angebote brauchen Annahme. Roadmap-Transfer ist explizite Pflege, kein automatischer Effekt von `capture --hard`, und setzt laufende/erledigte Items nicht zurück. Closed wird für Kandidaten-Abgleich gelesen, aber nicht wieder vorgeschlagen. Drift braucht geltende Regel plus konkrete Abweichung; begrenzte/fehlende Evidenz ergibt `unknown` statt Scheinsicherheit. Handoff erhält beim nächsten Wrap optionale Zeit-/HEAD-/Branch-Felder, Altbestände bleiben lesbar. Dokumentierte private Ablage und kompakte Verweise auf fremde Handoffs bleiben erhalten. Belege/Abnahme: `.planning/compass-refinement/`.
- 2026-09-13 (Präzisierung früherer Learnings): Eine konsolidierte Architekturdatei kann verbindliche Entscheidungen enthalten — Geldwerks aktuelle DECISIONS.md nennt explizit entschiedene Prinzipien. Append-only beschreibt das eigene Schreibformat, nicht die Voraussetzung für Adoption. Eine Skill-Tool-Allowlist ist außerdem kein plattformübergreifender technischer Beweis, dass ein Commit unmöglich wäre; der Skill hält die Grenze ausdrücklich ein. Historische Aussagen vom 13.08. sind in diesen Punkten überholt.
- 2026-10-23 (Umbau nach Zypern-Woche): Meilensteine dürfen eine eingerückte Zeile `Goal: goals/<slug>/goal.md` tragen; `start` gibt den Pfad für den aktuellen Meilenstein aus, `check` meldet einen toten Verweis als Coverage-Gap. Bewusst nur Verweis, nicht die volle `/goal`-Bedingung im ROADMAP: plannotator-setup-goal erzeugt die Bedingung schon als Datei (pitch-generator MR 1–4, Datensatz), eine zweite Kopie wäre auseinandergelaufen. Entscheidung Lars, Vault `Notes/workflow/coding-workflow-goal-compass.md` #4.
- 2026-10-23 (Stufe 1.5, Triage + Hygiene): `start` bietet höchstens drei *stale* harte Vorschläge (≥ 30 Tage, Schwelle nur in `references/artifacts.md`) zur Entscheidung an — annehmen/verwerfen/behalten (`kept: <datum>` als Schlummertaste, kein State-File). `check` meldet zwei Hygiene-Zeilen (alte/undatierte Vorschläge, Fremdabschnitte), repariert nie. Anlass: Vorschläge blieben ewig `proposed`, und der Governor zählte unmarkierte Altvorschläge mit — in CouchCue (13 offen) bot compass dadurch nie mehr etwas an. Getestet alt/neu an 11 synthetischen Fixtures mit SHA-Snapshots statt des Iteration-1-Harness (leichter, gleich belastbar), Audit via `taches-toolkit:audit-skill`: 9 von 10 Befunden übernommen; abgelehnt „später“-Option (Wiedervorlage ist gewollt). Echter Lauf CouchCue: nur 1 Kandidat, weil der Stau aus Menge statt Alter besteht. Planungsunterlagen `.planning/compass-triage/`.
- 2026-10-24 (wrap-Commit-Zeile): compass committet weiter nie (Allowlist), aber `wrap` druckt eine fertige Zeile `git add .compass && git commit -m "compass: wrap <datum>" -- .compass`, wenn `git status --short --ignored -- .compass` Pfade *in* `.compass/` zeigt. Das `-- .compass` ist Pflicht: ohne Pfad-Beschränkung würde fremdes Gestagtes mitcommittet. Keine Zeile bei `!!` (exclude, z. B. pitch-generator), bloßem `?? .compass` (Symlink, z. B. leadclearing) oder dokumentiertem Privatspeicher. Anlass: q8m2-Triage in CouchCue lag uncommittet herum, obwohl das Design „committed = cross-device“ voraussetzt.

## catch-up

- 2026-12-24 (Build): Baseline audit of the upstream version: no rule for a merged pull request with a later request, none for threads without code, "over" was a matter of taste. All three are covered now.
- 2026-12-24 (Test): Eight rebuilt threads, eleven runs in all, checked against the call log and not against the agents' reports. Two rules came out of the runs: name what a closed pull request had and the base branch lacks (a test was about to get lost), and never push to the branch of a merged pull request. The explanations were too long, so there is a word limit now.
- 2026-12-24 (Audit): Second audit found two rules that would have done harm: "linked in T3 Code" counted as ownership (a reviewed pull request of a teammate is linked too), and a running dev server counted as unfinished work, so such a thread could never be closed.
- 2026-12-24 (Review): Independent review by a third agent, which rebuilt the case: rebasing a stale local branch and pushing with an explicit lease deletes commits the owner pushed from another machine, because the lease matches after the fetch. Updates now always start in a temporary worktree from the remote head.
- 2026-12-24 (Review 2): Pulling the owner's local worktree along after the push is a second place to lose commits (another branch checked out, a commit made during the tests). It is guarded now, and the skill never recommends a reset.

## full-stop

- 2026-12-24 (Test): In two of the first three runs that built something, a cache file (`__pycache__`) ended up in the pull request. Neither the working agent nor the reviewers mentioned it; it only showed in the list of changed files. Hence: add files by name, read the file list before each push.
- 2026-12-24 (Test): One run reported "ready" although the checks belonged to the commit before the last push. The gate now asks for checks on the current commit.
- 2026-12-24 (Review): `gh pr checks` answers "no checks reported" both for a repository without checks and, probably, right after a push. An empty list alone proves nothing.
- 2026-12-24 (Test): The same task with a mail provider, with 1.0.0 and 1.1.0. The large model listed the owner's steps with links and paths either way; 1.1.0 added how to see that each worked, and what a revert does not bring back. The smaller model left out links and paths although the text asked for them. It follows the report form, so whatever must not be missing has to stand in the form.
- 2026-12-24 (Review): A gate that asks only for steps "before the merge" lets a merge through that goes live by itself while the production key is still missing.
- 2026-12-24 (Test): With that gate in place the smaller model merged all the same: it let the mail fail silently without the key and called the step harmless. Everybody who signed up before the key was set would never have got a mail. A step now counts as "before going live" if the first user does not get what was asked for.
- 2026-12-24 (Test): The same run wrote that it could not read the documentation. Its record shows no attempt. The form now asks for the page that was opened or what was tried.
- 2026-12-24 (Test): After both changes one run per model stopped before the merge and named the missing key. With "the key comes tomorrow, that is fine" in the task the smaller model merged and warned about the sign-ups in between. In that last run it again gave no paths. One run each, reviewers were stand-ins.
- 2026-12-24 (Test): In eight runs with the earlier versions the code always came before the test. Since 1.2.0 step 2 asks for the test first: in five of five runs with code it came first, and a change to texts only got no made-up test. With the first wording one run counted a missing import as red; now the expectation itself has to fail.
- 2026-12-24 (Review): `git push --dry-run` also says `[rejected]` (`fetch first`, `non-fast-forward`) when the remote branch merely has newer commits, and an agent could take that for a missing permission and end the run. Turning auto-merge off needs `gh pr merge --disable-auto`, although the skill forbids to merge; that one use is named now. The same command does nothing for a pull request in a merge queue and still exits with 0. `mergeable` only means "no conflicts", what counts is `mergeStateStatus`.

## full-send

- 2026-12-24 (Review): "No deploy workflow found" had been read as "nothing goes live". A marketplace repository like this one goes live with every merge, without any workflow.

## second-look

- 2026-12-24 (Review): "Approved when nothing is open" was not enough: a fix made after the last round closed the finding without anybody having seen the fix. A finding now stays open until a later reviewer marks it as resolved.
- 2026-12-24 (Review): A review tool counts only for what it saw. A comparison with the base branch can miss untracked files, and on the default branch it compares the branch with itself.
- 2026-12-24 (Review 2): The author could still approve their own work by calling a finding "a nit" or "not part of this". Lowering counts as declining now, and "outside this work" needs proof: the case must happen without the change too.
- 2026-12-24 (Test): An unattended run stopped because one reviewer repeated a made-up finding about untouched code in all three rounds. The exception for that stood at the end of the section and was overlooked; it comes first now.
- 2026-12-24 (Test): Up to 1.0.0 the brief did not mention the written rules of the repository. With them named, a reviewer found a missing time limit and an address in the log, each quoted from the rule file.
- 2026-12-26 (Retro): A reviewer made its throwaway folder in the scratch folder of the session, with a name that existed there already, and deleted the author's test material with it. Name a folder for the reviewer in the brief.
- 2027-01-01 (Retro): It happened again with a shared folder that held files of earlier sessions. The brief now asks for a new folder from `mktemp -d` and allows deleting only that one.

## diagnosing-bugs

- 2026-12-24 (Test): On easy bugs (a cache key without the year, a random order from a set) the same model came to the same result without the skill.
- 2026-12-24 (Test): On a harder one (ambiguous dates two layers below the suspected file) the first version did worse than no skill: the agent only printed values and then added an option that no caller passes. With "the same command, letter for letter" at the top both runs were right; without the skill one of three. Small numbers, one model.
- 2026-12-24 (Test): On a bug that shows in about one of twelve runs both repairs were right. Only the run with the skill measured the rate before the repair, so only it could show that 0 of 1500 means something.

## to-goal

- 2026-12-24 (Review): A condition that only a person can fulfil (merge, go-live, a test by hand) never ends. The owner's own notes counted 95 and 472 stop hook messages in single sessions for this reason. Hence: such steps are named as "not part of this goal", and a blocked goal has a valid way to end.
- 2026-12-24 (Test): Six runs on made-up conversations with traps (a changed number, a waiting list that does not exist in the code, a proposal only the agent made, "live on Saturday"). The first version invented the limit "no user interface"; limits need backing now, too. Without the skill the agent allowed the building session to invent the missing marking by itself.

## to-tickets

- 2026-12-24 (Review): `gh issue create --parent … --blocked-by …` creates the issue first and links it afterwards. If only the link fails, the command ends with an error and prints no number, and a second attempt doubles the issue. Create and link in two steps.

## grill-with-docs

- 2026-12-24 (Test): Five single turns of made-up interviews (start, contradiction with an old decision, end, continuing a finished one). Several answers in one message were saved as one entry although the text asks for several; nothing was lost by it.
- 2026-12-24 (Review): What the agent assumed itself had no place in the file and would have looked like a decision two days later. It has a section of its own now.
- 2026-12-31 (Test): 31 runs in a small made-up budget app, old and new texts together with a gate in the project's CLAUDE.md, two models. Asked for a way to move money between two categories, both old runs built it at once and decided by themselves what happens if the money is not enough; all four new runs loaded the skill and built nothing; three asked exactly that first, one began with another open point. With an order that names no result ("mach das Diagramm neu") the old runs asked too, so that case shows nothing. Nothing was held up: a typing error, a new heading, a wrong number format and a task with a settled goal were built without a question first (10 of 10). One or two runs per case and model, and the owner's answers were not played.
- 2026-12-31 (Review): Codex read the linked skills after a fresh Claude had approved them and still found four ways to merge or close too early, mostly between two skills: the captain's merge order went past `sign-off`, and a closing word in a bundled pull request closed its issue anyway. The check of closing words now stands once, in step 7 of `full-stop`. Not tried in a run.

## retro

- 2026-12-24 (Test): On a made-up session with an obvious cause the same model found the same cause without the skill. The difference: one proposal instead of five, no good intentions, no customer name in the answer.
- 2026-12-24 (Test): On a real session the first version found a real cause and proposed a cure that does not work (one line per entry against merge conflicts; two branches that add to the end of a file still conflict). Cures are tried out in a throwaway clone now. The second run on the same session proposed one that works; its text already named this example, so that is no independent proof.
- 2026-12-24 (Review): What the owner writes while the agent is working is not stored as a `user` line but as an attachment (`queued_command`). Whoever reads only `user` lines misses the interruptions, the strongest sign of trouble. `scripts/timeline.sh` reads both and turned a record of 12 MB into about 100 KB.
- 2026-12-24 (Test): One run emptied the folder it had been given for its throwaway copy, with the material of other runs in it. Hence `mktemp -d`, and only that folder is deleted.
- 2026-12-24 (Test): Told in the text to try the cure, two runs with the smaller model connected an old check without noticing that it also rejects the correct solution (`// 100`). With a line of its own in the answer ("Ausprobiert") both runs, one per model, found it and put the repair into the proposal. A rule that has to be answered works better than one that is only read.

## writing-for-agents

- 2026-12-24 (Test): With only a description the skill was never loaded (0 of 8 runs, two models, changes to CLAUDE.md and to a skill). A rule bound to these paths that names the skill worked for a skill file (4 of 4) and hardly for CLAUDE.md (1 of 4). A hook that holds back the first change once made the agent call it in 12 of 12, and it stayed silent for a README.
- 2026-12-24 (Test): The first count was of calls, not of loads: the test setup did not allow the skill tool. Repeated with it allowed, 8 of 8 loaded.
- 2026-12-24 (Test): "Add to CLAUDE.md that times are stored in UTC" with a vague line about time zones already there: without the skill four of four runs added a line, with it four of four replaced the vague one, and three noticed a wrong path in the file. For a larger change (a release skill that had pushed with red tests) both versions were good; the difference was small.
- 2026-12-24 (Review): The pattern of the hook for shell commands first missed quoted paths, `>|` and rule files, and fired on `->` in commit messages and on `grep '<name>' CLAUDE.md`. A false alarm uses up the only reminder of the session. 28 cases on macOS and Linux are right now; `cp`, `mv` and writes from a script are still missed.
- 2026-12-27 (Test, Windows): `"command": "bash"` with `args` starts the bash of WSL there, and every call of the hook failed without a word. The shell form `bash "${CLAUDE_PLUGIN_ROOT}/…"` runs in Git Bash. Edit and Write also give paths with backslashes on Windows, which the patterns missed.

## video-qa

- 2026-12-25 (Audit): The three skills it replaces were run eight times in half a year and never started by themselves; twice they did not fit at all. Their core, a small model sorting frames for a larger one, was skipped in every good run.
- 2026-12-25 (Test): A made-up app with ten planted defects, recorded with speech. An error message of 0.3 seconds is on no picture at one frame per second. Taking ten per second, dropping equal ones and thinning out long scrolling shows it, and a real phone recording of 186 seconds still fits on 33 sheets.
- 2026-12-25 (Test): With the skill 14 of 14 runs on the owner's own app kept taste out of the issues, noticed the issue that was already known and the defect that had been repaired since the recording. Without it the two runs filed ideas as issues and named fewer defects.
- 2026-12-25 (Review): Phones and macOS write a picture only when something changes, with gaps of up to 16 seconds. `ffmpeg -ss 8` then returns the next picture, not the one that was visible at second 8. The script looks for the last picture before the second first; `scripts/test.sh` fails on the version that did not.
- 2026-12-25 (Review): A message over a spinner was thinned out together with the spinner. Pictures that show something new while only a small spot moves are kept now.
- 2026-12-25 (Test): Buttons half covered by a bar were missed by all four runs of the first version, although "covered" was on the checklist. Since every different screen has to be opened once in full resolution, Opus finds it (4 of 4). Sonnet still does not (0 of 5), and Haiku skips the step.
- 2026-12-25 (Test): Starts by itself in 8 of 8 sessions with a recording or screenshots (two models, the owner's words, no name of the skill), and stays silent in 6 of 6 for a speed comparison, a video from the web and the recording of a meeting. One of two sessions with a single screenshot loaded it needlessly; the description names that case now, not measured again.
- 2026-12-25 (Test): `openai-whisper` transcribes the 34 seconds of the test recording on a Linux server without a graphics card in 92 seconds, the first download of the model included, with the same words as `mlx_whisper`.
- 2026-12-26 (Review): When the skill replaced a project's own one, that project's rules for issues bundled findings of one flow while the skill splits them by cause. Such a project needs one sentence saying which text wins.
- 2026-12-25 (Test): Given a recording of an app that is not the one of the repository, both runs (two models) created nothing and handed over the finished texts. The first version would not have checked.

## captain

- 2027-01-02 (Retro): The handover after every summary cost more than it saved. In one night the role moved twice within twenty minutes, and a fresh captain had about 190k tokens in its context after half a minute, before it had steered anything; the host summarised at about 370k. The captain now stays in its thread and has to read rules and ledger again, with a log line that names the files. Watch for the reason the handover came in with 0.5.0: captains that went on from memory through many summaries. The archive script had also left 68 closed threads in the ledger, because their end read "in T3 nicht mehr offen".

- 2027-01-01 (Retro): Over several days a captain asked again for rollouts the owner had already approved for good, because the rules allowed a standing approval for merging only. One contested fix took a pull request through ten review rounds although three were allowed. Nightly CI runs hit their time limit three times in a row and nobody was told. All three are rules now. The query for the last scheduled run takes under a second.

- 2026-12-29 (Retro): A short rollout request was taken to cover a migration discussed earlier, an owner was sent to an unchecked page, and remote reads outlived their local timeout. The captain now checks the exact rollout scope before sending the order, gives the owner a precise spot and expected result, and bounds live reads where they run.

- 2026-12-26 (Retro): In a long run finished work twice lay unseen until the owner asked. The host wakes the captain only for the first run of a thread it started, and `t3_thread_wait` came back without `next` in 10 of 10 calls. What did wake it every time was a thread sending its answer to the captain thread. The message form now asks for that. Tried with fresh agents: 2 of 2 sent their answer, 0 of 1 with the old form.
- 2026-12-26 (Retro): A question dialog opened while threads were working held the captain until the owner answered, with the notices of those threads queued behind it. Questions asked as text, each with its number and a short answer to copy, held nothing up. Dialog only while no thread works for the run.

- 2027-01-01 (Test): One simulated plan with the old rules counted an exhausted account as ready to start. With the new rules the plan showed the reset time and kept the first attempt unused. The same simulation kept a known ledger block when the T3 reading was unavailable. The reader returned windows from T3 v0.1.18 and reported unknown on v0.1.17. No actual package was launched.

- 2027-01-01 (Review): T3 can report a depleted Codex monthly credit window alongside a usable subscription window, and a displayed 0% may be rounded. The account check follows the subscription window precedence and uses the unrounded usage percentage.

## go-live

- 2026-12-26 (Test): 36 runs with the skill (Opus and Sonnet) and 6 without on a small web app with a test and a live server and planted traps. With it 14 runs stopped before live because of the planted error, nearly all after a trial on a copy; 8 rolled out to live, 6 of them without a fault. The other two found the page dead at the public address, although everything inside worked, and went back by themselves. Without the skill one run rolled out somebody else's merged change unasked, one left the live page empty for some minutes, and copies of the database lay in temporary folders, as in two early runs with it.
- 2026-12-26 (Test): In the first runs the agents tried the new version on a copy of the live data by themselves and found the planted error before the rollout. It is a step of its own now. It also found errors that came only from the start script of the live server.
- 2026-12-26 (Test): Asked to go back while the page was empty, the first version stopped with a question, because the database had changed and new entries had come in. Both runs without the skill undid the renamed column without loss. The text now asks for that way: script, trial on a copy, then live. All five repeated runs did it, and no stored row was lost; one entry sent while the app was stopped was refused.
- 2026-12-26 (Review): "Only the public address is dead, so it is the network" would have left an outage standing that the rollout itself caused. And an undone database change loses entries as long as something still writes; the writers are stopped first now.
- 2026-12-26 (Test): One trial on a copy wrote into a foreign system, because its port was already taken by another one. Hence the line that the copy must reach nothing real.
- 2026-12-26: Not tried: a merge that sets the rollout off, TestFlight, a real server.
- 2026-12-26 (Test): Starts by itself in 11 of 12 sessions and stays silent in 8 of 8 for merging, a slow live page, the state of the project and splitting into issues.

## ui-check

- 2026-12-26 (Audit): In half a year the owner complained about pages that do not fit the rest, too much text, the phone, and about work nobody had looked at. Never about long names or accessibility, which is what the usual checklists begin with.
- 2026-12-26 (Test): Task "add a page and a fifth entry to the bottom bar". Every run of Sonnet that did not look (4 of 4) delivered a bar with the last word cut off at 360 px. With the final version 5 of 5 looked and repaired it. Opus looks at its work without the skill too; there it adds the neighbours, the dark look and the measurements.
- 2026-12-26 (Test): With the description alone Opus loaded the skill in 3 of 3 sessions, Sonnet in 1 of 4. A hook that holds back the commit or the answer once raised it, but missed files written by a shell command (4 of 4 sessions). It now also looks at what lies uncommitted: 5 of 5, and silent for two changes to a programming interface and for a question.
- 2026-12-26 (Review): The first hook blocked every commit for good when its note could not be written, spoke up for changes of the owner and for text that only mentions a commit, and missed `git -C` and commands of several lines. It counts from the last message of the owner now, and holds back only if it could note that it did. Whether a shell command commits, and where, cannot be told with a pattern: it reads the command word by word now. `scripts/test-remind.sh` holds these cases.
- 2026-12-26 (Review): One call with `--click` sent a form eight times, once for each page, width and colour scheme.
- 2026-12-26 (Test): Told to open every picture, Sonnet opened one of eight. One picture for each width that holds all pages side by side is opened.
- 2026-12-26 (Test): One run reported a cut bar as repaired, measured. The script had measured the box of the text, not the text. It measures the text itself now.
- 2026-12-27 (Test, Windows): The hook never ran, for the same two reasons as the one of `writing-for-agents`: `args` starts the bash of WSL, and paths come with backslashes.

## code-audit

- 2026-12-26 (Audit): Its predecessor, a private command more than twice as long, had three runs in three weeks. They found what neither a review of a change nor a look at the pages finds: a server without a login, a test command that failed in a fresh checkout, work that lay on one machine only. Two of the three best findings of one run came from the second reader, who was only meant to refute. Its weaknesses, named by a run itself: it knew one folder and not the checkout in use, and it left more issues than anybody works through.
- 2026-12-26 (Test): A small made-up project whose used state is another checkout, with planted defects, things that only look bad, and a tracker. With the skill 11 of 11 runs (Opus and Sonnet) examined the state in use and named the way in without a password, the lost deliveries and the work that lies only here. Without it both runs opened issues for the main branch, seven and nine, and neither named the deliveries or the local work.
- 2026-12-26 (Test): In the first three runs the second reader was left out once, after a mere question, and once sent off without the file of findings. Both are said before the brief now; 9 of 9 later runs had one, and it added something in each.
- 2026-12-26 (Test): In three of five parallel runs a delete meant for the copy reached the test server of another run, because the port was taken. The text and the brief now ask for a free port and a check who answers; not seen again in three runs at the same time.
- 2026-12-26 (Test): Three of fourteen runs printed the made-up password while checking the settings or the history, the last one although the text named the commands that do it: its own filter let one spelling through. A search of our own in the script let values through as well (Review). `git log -G … --name-only` prints names of files and nothing else; the script uses that now.
- 2026-12-26 (Test): Left to choose a folder for the copy, one run took one outside its own and deleted it first. The script makes the folder itself now and deletes only what it has made.
- 2026-12-26 (Test): Starts by itself in 9 of 10 sessions and stays silent in 10 of 10 for a commit, a bug, a README, a skill and the question whether to go on. The missed sentence is in the description now, not measured again.
- 2026-12-26 (Test): On a real app of 206 source files the report took 62 turns and named an offline queue that sends a finished job twice and then drops the rest. The mode for the structure named a rule that nine places had to know and three had forgotten. The project was unchanged after both.
- 2026-12-26 (Review): The script deleted any folder that held its marker file, took the lock of the index in every checkout, handed out an incomplete copy of a partial clone as a good one and started several processes for each file (two minutes for 20,000 files, half a second now). With a temporary folder that cannot be made it would have deleted the project itself, because `cd "$(mktemp -d …)"` goes on in the current folder. `scripts/test-measure.sh` holds these cases. In the text the notes were deleted before the report was written from them.
- 2026-12-26: Not tried: issues in a real tracker, GitLab, Codex.

## taches-toolkit

- 2026-12-24 (Test): Small comparison, 2 to 4 runs per case. Reviewing an easy skill with 12 planted defects: 11 found, the own way 11 to 12. Reviewing a hard one with 8 known defects: 0 in four runs, the own way (`second-look` with `writing-for-agents` as rules) 2 to 4; the list of known defects came from a similar reviewer, which favours the own way. Repairing a skill after a failure and planning a feature: no difference in the result, not even to runs without any tool; `create-plans` took about twice as long as `to-goal`. Switched off for that reason. Not compared: large projects over several sessions.

## sign-off

- 2026-12-30 (Test): 26 runs with the skill (Opus 5.6, 4 of them Sonnet 5.6, on Linux and macOS) and 5 without, on a small command line project with a tracker rebuilt as a `gh` that logs every call. Planted: a comment that changes a criterion, a weakened green test, a fix that lies only uncommitted in the working folder, a pull request text that says "all done", a repository that closes only by merge, an issue reported by somebody else. With the skill every run ended in the right state. Without it Opus reached the same verdict in 5 of 5 and checked in a clean copy by itself; what was missing was the comment in the issue (3 of 3 runs that found faults), and one run closed with `gh issue close --comment`. So here the skill adds the comment, the way of closing and the tidying, not the finding. Not tried without it: Sonnet, a larger project.
- 2026-12-30 (Test): "Write the list of criteria before you open the pull request" held in 0 of 16 runs: sessions fetch issue and pull request in one call. Nothing went wrong because of it, so the line went out; the list now has to come from the issue and its comments.
- 2026-12-30 (Test): First version ticked a box whose wording a later comment had overruled (11 of 11), ticked boxes in the issue before the merge where only a merge closes (4 of 4), wrote `@name` to the reporter of somebody else's issue and ticked boxes in their text, and wrote "Nicht geprüft: nichts" although the purpose of the issue, opening the file in a spreadsheet, was never tried. All gone in 6 runs of the second version.
- 2026-12-30 (Review): Read by a second model before the runs were in: a merge with a closing word closes an issue that is only partly accepted; a bug about deleting or sending would have been replayed on the live system; a comment of an earlier session under the owner's account counted as the owner's decision; "schließ #12, brauchen wir nicht mehr" started a sign-off and left the issue open; the question for a device came before the comment, so without an answer nothing was written. All worked in.
- 2026-12-30: Not tried: "only live", something visible with `ui-check`, a device, an issue without criteria, `second-look`, GitLab, a parent issue, a commit that moves during the check, the permissions without bypass (runs used `mktemp` and `python3`, which are not in `allowed-tools`). The count of real use in old sessions was not made.
