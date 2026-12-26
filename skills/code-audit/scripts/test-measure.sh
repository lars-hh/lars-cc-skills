#!/usr/bin/env bash
# Tries measure.sh on made-up repositories. Prints one line for each case.
set -uo pipefail
m=$(cd "$(dirname "$0")" && pwd)/measure.sh
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; t=$(cd "$t" && pwd -P)
bad=0
has() { if grep -qF -- "$2" <<<"$out"; then echo "ok   $1"; else echo "BAD  $1: no '$2' in"; echo "$out"; bad=1; fi; }
hasnot() { if grep -qF -- "$2" <<<"$out"; then echo "BAD  $1: '$2' in"; echo "$out"; bad=1; else echo "ok   $1"; fi; }
export GIT_AUTHOR_NAME=a GIT_AUTHOR_EMAIL=a@example.com GIT_COMMITTER_NAME=a GIT_COMMITTER_EMAIL=a@example.com GIT_CONFIG_GLOBAL=/dev/null

git init -q --bare -b main "$t/server.git"
r="$t/my repo"; git init -q -b main "$r"; cd "$r" || exit 1
out=$("$m" state "$r" 2>&1); has "a repository without a commit" "no commit"
printf 'node_modules/\n.env\nplan/\n' > .gitignore
mkdir -p "web app" lib tests node_modules plan; echo x > .env; echo x > node_modules/x.js; echo x > plan/a.md
for i in 1 2 3 4; do
  echo "a$i" >> "web app/Größe.ts"; echo "b$i" >> lib/core.py; echo "c$i" >> tests/test_core.py; echo '{}' >> data.json
  git add -A; git commit -qm "fix: step $i"
done
out=$("$m" state "$r"); has "no server at all" "none, everything here exists only on this machine"
git remote add origin "$t/server.git"; git push -q origin main; git fetch -q
out=$("$m" state "$r"); has "nothing missing" "  none"; has "time of the last fetch" "Last fetch: 20"
has "settings and notes that git ignores" ".env, plan/"; hasnot "no caches among them" "node_modules"
git worktree add -q "$t/second" -b next; (cd "$t/second" && echo z > z.py && git add -A && git commit -qm "only here" && echo y > y.py)
out=$("$m" state "$r"); has "work in another checkout" "next: 1, last"; has "its uncommitted file" "1 files uncommitted"
git worktree add -q --detach "$t/third"; (cd "$t/third" && echo z > q.py && git add -A && git commit -qm "no branch holds this")
out=$("$m" state "$r"); has "commits without a branch" "1 commits on no server"
git remote set-url origin "https://kim:ge@heim@example.com/x.git"
out=$("$m" state "$r"); has "address of the server" "https://example.com/x.git"; hasnot "no password from it" "heim"

sha=$(git -C "$t/third" rev-parse HEAD)
out=$("$m" copy "$t/third" "$sha"); has "copy of a commit without a branch" "$sha"; f=$(sed -n 's/^Folder: //p' <<<"$out")
out=$(ls -A "$f/copy"; git -C "$f/copy" remote; git -C "$f/copy" status --short); has "its files" "q.py"; hasnot "no server in the copy" "origin"; hasnot "no settings in the copy" ".env"
"$m" clean "$f"; out=$(ls -d "$f" 2>&1); has "the copy is gone" "No such file"
out=$("$m" clean "$r" 2>&1); has "deletes only its own folders" "nothing deleted"
out=$("$m" copy "$r" nonsense 2>&1); has "unknown commit" "no such commit"

out=$("$m" code "$r"); has "spaces and umlauts" "web app/Größe.ts: 4, 4, 4"; has "changed together" "lib/core.py  +  web app/Größe.ts: 4"
hasnot "a test that changes with its code is no pair" "tests/test_core.py  +"; hasnot "data is no source" "data.json"
has "few commits: whole history" "whole history"

printf '#!/bin/sh\necho\n' > run; git add run; git commit -qm run
out=$("$m" code "$r"); has "a script without an ending" "without ending: 1 files"
i=$(git -C "$r" ls-files --stage | wc -l); touch -t 202001010000 lib/core.py; before=$(cksum .git/index); "$m" state "$r" >/dev/null
out=$(cksum .git/index; echo "$i" >/dev/null); has "state leaves the index alone" "$before"
touch .code-audit; out=$("$m" clean "$r" 2>&1; ls -d "$r"); has "a marker alone is not enough" "nothing deleted"; has "the repository is still there" "$r"; rm .code-audit

git clone -q --bare "$t/server.git" "$t/proj/.bare"; git -C "$t/proj/.bare" worktree add -q "$t/proj/wt" -b here main; (cd "$t/proj/wt" && echo n > n.py && git add -A && git commit -qm new)
out=$("$m" state "$t/proj/wt"); has "a bare repository with worktrees" "proj/wt: here"
git clone -q --depth 1 --no-single-branch "file://$t/server.git" "$t/flat"
out=$("$m" code "$t/flat"); has "cut off history" "Shallow clone"
git -C "$t/server.git" config uploadpack.allowFilter true; git clone -q --filter=blob:none --no-checkout "file://$t/server.git" "$t/part"; git -C "$t/part" remote set-url origin "file://$t/gone.git"
out=$("$m" copy "$t/part" HEAD 2>&1); has "no broken copy from a partial clone" "incomplete"
git init -q "$t/empty"; out=$("$m" code "$t/empty" 2>&1); has "no commit" "no commit yet"
(cd "$t/empty" && echo x > a.md && git add -A && git commit -qm x); out=$("$m" code "$t/empty"); has "only prose" "Source: 0 files"; hasnot "nothing more then" "Largest"
out=$("$m" code "$t" 2>&1); has "no repository" "no git repository"
out=$(git -C "$r" status --short; echo end); has "nothing changed" "end"; hasnot "no file touched" " M "
exit $bad
