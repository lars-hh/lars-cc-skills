#!/usr/bin/env bash
# Tries measure.sh on made-up repositories. Prints one line for each case.
set -uo pipefail
m=$(cd "$(dirname "$0")" && pwd)/measure.sh
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; t=$(cd "$t" && pwd -P)
bad=0
has() { if grep -qF -- "$2" <<<"$out"; then echo "ok   $1"; else echo "BAD  $1: no '$2' in"; echo "$out"; bad=1; fi; }
hasnot() { if grep -qF -- "$2" <<<"$out"; then echo "BAD  $1: '$2' in"; echo "$out"; bad=1; else echo "ok   $1"; fi; }
export GIT_AUTHOR_NAME=a GIT_AUTHOR_EMAIL=a@example.com GIT_COMMITTER_NAME=a GIT_COMMITTER_EMAIL=a@example.com GIT_CONFIG_GLOBAL=/dev/null

git init -q --bare "$t/server.git"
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
git remote set-url origin "https://kim:geheim@example.com/x.git"
out=$("$m" state "$r"); has "address of the server" "https://example.com/x.git"; hasnot "no password from it" "geheim"

sha=$(git -C "$t/third" rev-parse HEAD)
out=$("$m" copy "$t/third" "$sha"); has "copy of a commit without a branch" "$sha"; f=$(sed -n 's/^Folder: //p' <<<"$out")
out=$(ls -A "$f/copy"; git -C "$f/copy" remote; git -C "$f/copy" status --short); has "its files" "q.py"; hasnot "no server in the copy" "origin"; hasnot "no settings in the copy" ".env"
"$m" clean "$f"; out=$(ls -d "$f" 2>&1); has "the copy is gone" "No such file"
out=$("$m" clean "$r" 2>&1); has "deletes only its own folders" "nothing deleted"
out=$("$m" copy "$r" nonsense 2>&1); has "unknown commit" "no such commit"

out=$("$m" code "$r"); has "spaces and umlauts" "web app/Größe.ts: 4, 4, 4"; has "changed together" "lib/core.py  +  web app/Größe.ts: 4"
hasnot "a test that changes with its code is no pair" "tests/test_core.py  +"; hasnot "data is no source" "data.json"
has "few commits: whole history" "whole history"
out=$("$m" code "$t" 2>&1); has "no repository" "no git repository"
out=$(git -C "$r" status --short; echo end); has "nothing changed" "end"; hasnot "no file touched" " M "
exit $bad
