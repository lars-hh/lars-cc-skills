#!/usr/bin/env bash
# Facts about a repository, before anybody reads its documentation. Reads only.
#
#   measure.sh state <repo>                      checkouts, and work that lies on no server
#   measure.sh copy  <repo> <commit>             a clean copy of one commit in a new folder
#   measure.sh clean <folder>                    delete a folder that "copy" has made
#   measure.sh secrets <repo>                    files and commits in which a secret may stand, no contents
#   measure.sh code  <repo> [<months>]           size, what changes most, what changes together
#
# "code" counts the commit that is checked out in <repo>, over the last 6 months by default.
set -euo pipefail
export LC_ALL=C
export GIT_OPTIONAL_LOCKS=0   # looking must not get in the way of a commit next door
export GIT_LFS_SKIP_SMUDGE=1 # large files stay placeholders, nothing is downloaded
export GIT_NO_LAZY_FETCH=1   # nor are the missing parts of a partial clone

die() { echo "measure.sh: $*" >&2; exit 1; }
usage() { sed -n '4,8p' "$0" | sed 's/^# *//' >&2; exit 2; }

[ $# -ge 2 ] || usage
mode=$1
if [ "$mode" = clean ]; then
  case $(basename "$2") in code-audit.??????) ;; *) die "$2 was not made by this script, nothing deleted" ;; esac
  [ -f "$2/.code-audit" ] && [ ! -e "$2/.git" ] || die "$2 was not made by this script, nothing deleted"
  rm -rf "$2"
  exit 0
fi
root=$(git -C "$2" rev-parse --show-toplevel 2>/dev/null) || die "no git repository: $2"
g() { git -c core.quotepath=off -C "$root" "$@"; }
shallow() { [ "$(g rev-parse --is-shallow-repository)" != true ] || echo "Shallow clone: the history is cut off, numbers from it say little"; }
first() { awk -v n="$1" 'NR <= n { print } END { if (!NR) print "  none"; if (NR > n) print "  … " NR - n " more" }'; }

case $mode in
state)
  echo "Repository: $root"
  shallow
  [ ! -f "$root/.gitmodules" ] || echo "Has submodules: run state in each, their commits are not counted here"
  # an address can carry a password
  remotes=$(g remote -v | awk -F'\t' '/ \(fetch\)/ { sub(/ \(fetch\).*/, "", $2); print "  " $1 " " $2 }' | sed 's#//[^/]*@#//#')
  echo "Servers:"; echo "${remotes:-  none, everything here exists only on this machine}"
  fetched=$(g rev-parse --git-path FETCH_HEAD); case $fetched in /*) ;; *) fetched=$root/$fetched ;; esac
  [ -f "$fetched" ] && echo "Last fetch: $(date -r "$fetched" '+%Y-%m-%d %H:%M')"

  # ignored, but none of the usual caches: settings, notes and data that git does not carry
  junk='(^|/| |")(node_modules|\.venv|venv|dist|build|target|out|coverage|\.next|\.turbo|\.gradle|\.build|DerivedData|Pods|__pycache__|\.pytest_cache|\.mypy_cache|\.ruff_cache|[^/]*\.egg-info)/"?$|(\.DS_Store|\.pyc|\.tsbuildinfo)"?$'
  echo "Checkouts:"
  g worktree list --porcelain | awk '/^worktree / { w = substr($0, 10); b = 0 } /^bare$/ { b = 1 } /^$/ { if (w != "" && !b) print w; w = "" } END { if (w != "" && !b) print w }' | while IFS= read -r w; do
    [ -d "$w" ] || { echo "  $w: folder is gone"; continue; }
    [ "$(git -C "$w" rev-parse --is-inside-work-tree --show-cdup 2>/dev/null)" = true ] || { echo "  $w: not readable as a checkout, look at it by hand"; continue; }
    git -C "$w" rev-parse -q --verify HEAD >/dev/null 2>&1 || { echo "  $w: no commit"; continue; }
    branch=$(git -C "$w" symbolic-ref -q --short HEAD || echo "no branch")
    echo "  $w: $branch, $(git -C "$w" log -1 --format='%h of %cs'), $(git -C "$w" status --porcelain --untracked-files=normal | wc -l | tr -d ' ') files uncommitted"
    n=$(git -C "$w" rev-list --count HEAD --not --remotes)
    [ "$branch" != "no branch" ] || [ "$n" = 0 ] || echo "    $n commits on no server"
    git -C "$w" -c core.quotepath=off status --porcelain --untracked-files=normal --ignored | sed -n 's/^!! //p' | { grep -Ev "$junk" || true; } |
      awk 'NR <= 12 { s = s (NR > 1 ? ", " : "") $0 } END { if (NR > 12) s = s " and " NR - 12 " more"; if (NR) print "    ignored by git: " s }'
  done

  echo "Branches with commits that are on no server:"
  g for-each-ref --sort=-committerdate --format='%(refname)' refs/heads | while IFS= read -r b; do
    n=$(g rev-list --count "$b" --not --remotes)
    [ "$n" = 0 ] || echo "  ${b#refs/heads/}: $n, $(g log -1 --format='last %cs, %s' "$b" --)"
  done | first 20
  echo "Stashes: $(g stash list | wc -l | tr -d ' ')"
  ;;

copy)
  [ $# -eq 3 ] || usage
  sha=$(g rev-parse -q --verify "$3^{commit}") || die "no such commit: $3"
  # two steps: if mktemp fails, the script has to end here and not go on in the project
  folder=$(mktemp -d "${TMPDIR:-/tmp}/code-audit.XXXXXX")
  folder=$(cd "$folder" && pwd -P)
  touch "$folder/.code-audit"
  copy=$folder/copy
  git clone -q -o origin --no-checkout "$root" "$copy"
  git -C "$copy" cat-file -e "$sha^{tree}" 2>/dev/null || git -C "$copy" fetch -q "$root" "$sha" || true
  if ! git -C "$copy" checkout -q --detach "$sha" ||
    [ -n "$(git -C "$copy" status --porcelain | sed -n '/^ \{0,1\}D/p')" ]; then
    rm -rf "$folder"
    die "the copy is incomplete, probably a shallow or partial clone: clone the project anew and copy from there"
  fi
  git -C "$copy" remote remove origin # nothing done in the copy can reach the original
  echo "Folder: $folder"
  echo "Copy:   $copy"
  echo "Commit: $sha"
  if [ -f "$copy/.gitmodules" ]; then echo "has submodules, they are empty in the copy"; fi
  if grep -qs 'filter=lfs' "$copy/.gitattributes"; then echo "uses LFS, large files may be placeholders"; fi
  ;;

secrets)
  g rev-parse -q --verify HEAD >/dev/null || die "no commit yet"
  shallow
  # git itself does the search and prints only names, so no value can slip through
  q="[\"'\`]" sp='[[:space:]]*'
  name='(passw|kennwort|secret|token|api_?-?key|private_?key|credential|_pass)[a-z0-9_-]*'
  search() { # <pattern> [<paths>]
    local pattern=$1; shift
    g -c log.showRoot=true log --all -i -G "$pattern" --no-ext-diff --no-textconv --no-show-signature --diff-merges=first-parent \
      --name-only --format='%x01%h' -- "${@:-.}" ':!*.lock' ':!*lock.yaml' ':!*package-lock.json' ':!*.svg' ':!*.map' ||
      echo "measure.sh: stopped early, the list is not complete (a partial clone?)" >&2
  }
  echo "Files in which a line looks like a secret, with commits that add, change or remove it:"
  { # one after the other, a single long pattern takes several times as long
    search "${name}${q}?]?${sp}(:[a-z ]+=|:=|=>|[:=,])${sp}${q}[^\"'\` ]{6}" # name: "value"
    search "${name}=[^][ \$\"'(){}]{6}"                                      # NAME=value
    search "${name}${sp}[:=]${sp}[^][ \$\"'(){}<]{6}" '*.yml' '*.yaml' '*.properties' '*.ini' '*.cfg' '*.conf' '*.toml' '*.env*'
    search "://[^/ :@]*:[^/ @]{3}[^/ @]*@|BEGIN [A-Z ]*PRIVATE KEY|(gh[opsur]_|github_pat_|glpat-|xox[abpr]-|[sr]k_live_|(^|[^a-z0-9])sk-|AKIA|AIza)[a-z0-9_-]{16}"
  } | awk '
    /^\001/ { commit = substr($0, 2); next }
    $0 == "" { next }
    seen[$0, commit]++ { next }
    { if (!($0 in n)) order[++files] = $0; if (++n[$0] <= 5) list[$0] = list[$0] " " commit }
    END { for (i = 1; i <= files; i++) { f = order[i]; print "  " f ":" list[f] (n[f] > 5 ? " and " n[f] - 5 " more" : "") } }' | first 40
  ;;

code)
  months=${3:-6}
  case $months in '' | *[!0-9]*) die "months must be a number" ;; esac
  g rev-parse -q --verify HEAD >/dev/null || die "no commit yet"
  shallow
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
  since="--since=$months months ago"
  [ "$(g rev-list --count "$since" HEAD)" -ge 10 ] || since=
  if [ -n "$since" ]; then span="last $months months"; else span="whole history"; fi
  echo "Commit $(g log -1 --format='%h of %cs'), $span"

  # source: what people write to make the thing run; not prose, data, locks or generated files
  code='\.(py|[cm]?[jt]sx?|vue|svelte|astro|swift|mm?|[ch]|cc|cpp|hpp|cs|java|kts?|go|rs|rb|php|pl|lua|r|jl|dart|exs?|erl|hs|scala|clj|sh|bash|zsh|fish|ps1|sql|s?css|less|html|tf|ya?ml|gradle)$|(^|/)(Dockerfile|Makefile|Caddyfile|Justfile|Rakefile)[^/]*$'
  skip='(^|/)(node_modules|vendor|third_party|dist|build|\.yarn|__snapshots__|fixtures?|testdata)/|\.min\.|(^|/)pnpm-lock|\.(generated|gen)\.|_pb2?\.'
  # one call for all files, a large project has tens of thousands
  g grep --no-color -G -Il '^#!' > "$tmp/scripts" || true
  g grep --no-color -Icz '' | tr '\0' '\t' | code=$code skip=$skip awk -F'\t' '
    FILENAME == ARGV[1] { script[$0]; next }
    { f = $1; name = f; sub(/.*\//, "", name) }
    f ~ ENVIRON["skip"] { next }
    f ~ ENVIRON["code"] || (name !~ /\./ && f in script) { print $2 "\t" f }' "$tmp/scripts" - > "$tmp/size" || true
  awk -F'\t' '{ n = split($2, p, "/"); f = p[n]; e = match(f, /\.[^.]+$/) ? substr(f, RSTART) : "without ending"; c[e]++; l[e] += $1; C++; L += $1 }
    END { printf "Source: %d files, %d lines\n", C, L; for (e in c) printf "  %s: %d files, %d lines\n", e, c[e], l[e] }' "$tmp/size" |
    { IFS= read -r head; echo "$head"; sort -t, -k2 -rn | first 12; }

  [ -s "$tmp/size" ] || exit 0

  # shortcut: names with a quote or a backslash are not matched here, they show no changes
  g log ${since:+"$since"} --no-merges --no-renames --name-only --format='%x01%s' HEAD > "$tmp/log"
  awk -F'\t' '
    FNR == NR { size[$2] = $1; next }
    /^\001/ { fix = tolower($0) ~ /fix|bug|repair|hotfix|revert|behebe|behoben|repariert|korrigiert/; next }
    ($0 in size) { all[$0]++; if (fix) bad[$0]++ }
    END { for (f in size) printf "%d\t%d\t%d\t%s\n", size[f], all[f], bad[f], f }' "$tmp/size" "$tmp/log" > "$tmp/files"
  echo "Most changed (lines, commits, of these repairs):"
  sort -t"$(printf '\t')" -k2,2rn -k1,1rn "$tmp/files" | awk -F'\t' '$2 && NR <= 15 { printf "  %s: %d, %d, %d\n", $4, $1, $2, $3 }'
  echo "Largest:"
  sort -t"$(printf '\t')" -k1,1rn "$tmp/files" | awk -F'\t' 'NR <= 10 { printf "  %s: %d, %d, %d\n", $4, $1, $2, $3 }'

  # commits with more than 15 files are clean-ups and say nothing about how the parts hang together
  awk -F'\t' '
    # a test that changes with its code is as it should be
    function test(f) { return tolower(f) ~ /(^|[\/_.-])(tests?|specs?|e2e|fixtures?)[\/_.-]|tests?\.[a-z]+$/ }
    function dir(f) { return match(f, /.*\//) ? substr(f, 1, RLENGTH) : "" }
    function flush(  i, j, a, b) {
      if (n > 1 && total <= 15) for (i = 1; i < n; i++) for (j = i + 1; j <= n; j++) {
        a = file[i]; b = file[j]; if (a > b) { a = file[j]; b = file[i] }
        if (dir(a) != dir(b)) pair[a "  +  " b]++
      }
      n = total = 0
    }
    FNR == NR { size[$2]; next }
    /^\001/ { flush(); next }
    $0 == "" { next }
    { total++; if ($0 in size && !test($0)) file[++n] = $0 }
    END { flush(); for (p in pair) if (pair[p] >= 3) printf "%d\t  %s: %d\n", pair[p], p, pair[p] }' "$tmp/size" "$tmp/log" |
    sort -rn | cut -f2- > "$tmp/pairs"
  echo "Changed together, from different folders, without tests:"
  if [ -s "$tmp/pairs" ]; then awk 'NR <= 12' "$tmp/pairs"; else echo "  none three times or more"; fi
  ;;
*) usage ;;
esac
