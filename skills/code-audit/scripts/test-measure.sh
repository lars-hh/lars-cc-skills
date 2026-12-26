#!/usr/bin/env bash
# Tries measure.sh on made-up repositories. Prints one line for each case.
set -uo pipefail
m=$(cd "$(dirname "$0")" && pwd)/measure.sh
t=$(mktemp -d) || exit 1; t=$(cd "$t" && pwd -P) || exit 1; trap 'rm -rf "$t"' EXIT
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
mkdir "$t/precious"; echo keep > "$t/precious/keep.txt"
out=$(cd "$t/precious" && TMPDIR=$t/missing "$m" copy "$t/part" HEAD 2>&1; ls -A "$t/precious"); has "no temporary folder: nothing lost" "keep.txt"; hasnot "and nothing written" ".code-audit"
git init -q -b main "$t/many"; (cd "$t/many" && for i in $(seq 2000); do echo "$i" > "f$i.py"; done; git add -A; git commit -qm many; git config uploadpack.allowFilter true)
git clone -q --filter=blob:none --no-checkout "file://$t/many" "$t/part2"; git -C "$t/part2" remote set-url origin "file://$t/gone.git"
out=$("$m" copy "$t/part2" HEAD 2>&1); has "nor from one with many files" "incomplete"
git clone -q "$t/server.git" "$t/set"; git -C "$t/set" remote set-url origin "$t/My Drive.git"; echo .env > "$t/set/.git/info/exclude"; echo x > "$t/set/.env"; echo x > "$t/set/new.py"
git -C "$t/set" config status.showUntrackedFiles no; git -C "$t/set" config grep.patternType fixed
git -C "$t/set" config status.branch true; git -C "$t/set" config color.ui always; git -C "$t/set" config color.grep always; git -C "$t/set" config clone.defaultRemoteName other
out=$("$m" state "$t/set"); has "a server with a space" "My Drive.git"; has "settings of the owner do not count" "1 files uncommitted"; has "nor hide what is ignored" ".env"
out=$("$m" code "$t/set"); hasnot "nor the sizes" "Source: 0"
echo '{"kennwort": "hammer-blau-77", "port": 1}' > set.json; printf 'API_KEY=abcdef123456\nPORT=1\n' > .env.example
echo 'token = os.environ["TOKEN"]; password: str = ""; # see task-7-migration-fix-report' > ok.py
printf 'x = "ghp_%s"\n' abcdefghijklmnop1234 > leak.py; echo 'url: postgres://app:hunter22@db/app' > c.yml; printf '++ DB = "x"\n++api_key = "zzzzzzzz"\n' > merge.txt
echo "app.config['SECRET_KEY'] = 'abcdefgh'" > flask.py; echo 'const password: string = "abcdefgh"' > typed.ts; echo 'export DB_PASS=abcdefgh' > run.sh
echo 'POSTGRES_PASSWORD: abcdefgh' > compose.yaml; echo 'password = abcdefgh' > my.ini; echo sk-abcdefghijklmnopqrst > key.txt; echo 'password: ${DB_PASSWORD}' > ok.yml
git add -A; git commit -qm settings; s1=$(git rev-parse --short HEAD); echo '{"kennwort": ""}' > set.json; rm leak.py; git add -A; git commit -qm cleaned
echo 'secret = "in-a-stash"' > lib/core.py; git stash -q
git config color.ui always; git config color.diff always; git config log.showRoot false
out=$("$m" secrets "$r")
for f in set.json .env.example leak.py c.yml merge.txt flask.py typed.ts run.sh compose.yaml my.ini key.txt lib/core.py; do has "a secret in $f" "  $f:"; done
has "with the commit" "$s1"; hasnot "code that fetches it is none" "ok."
for v in hammer abcdef ghp_ hunter zzzz in-a-stash; do hasnot "never a value ($v)" "$v"; done
git config --unset color.ui; git config --unset color.diff; git config --unset log.showRoot; git stash drop -q
out=$("$m" secrets "$t/part2" 2>&1); has "a partial clone is named, not filled" "the list is not complete"
git worktree add -q .claude/w1 -b w1; rm .claude/w1/.git; out=$("$m" state "$r"); has "a damaged checkout inside another one" "w1: not readable"; rm -r .claude
rm "$t/second/.git"; out=$("$m" state "$r"); has "a damaged checkout is named" "second: not readable"
git init -q "$t/empty"; out=$("$m" code "$t/empty" 2>&1); has "no commit" "no commit yet"
(cd "$t/empty" && echo x > a.md && git add -A && git commit -qm x); out=$("$m" code "$t/empty"); has "only prose" "Source: 0 files"; hasnot "nothing more then" "Largest"
out=$("$m" code "$t" 2>&1); has "no repository" "no git repository"
out=$(git -C "$r" status --short; echo end); has "nothing changed" "end"; hasnot "no file touched" " M "
exit $bad
