#!/usr/bin/env bash
# Checks look.mjs with two made-up pages, one full of defects and one without. Needs Playwright.
set -uo pipefail
look=$(cd "$(dirname "$0")" && pwd)/look.mjs
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; failed=0
head='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>body{margin:0;font:16px sans-serif;padding:16px 16px 90px}button,input{min-height:44px;min-width:44px;font-size:16px}'
cat >"$T/bad.html" <<HTML
$head body{padding-bottom:0}nav{position:fixed;left:0;right:0;bottom:0;height:80px;background:#ddd;display:flex}nav a{width:120px;flex:none}</style>
<div style="overflow:hidden;width:300px;white-space:nowrap"><span style="display:inline-block;width:400px">x</span><button>Unreachable</button></div>
<div style="overflow-x:auto;width:300px;white-space:nowrap"><span style="display:inline-block;width:400px">x</span><button>Sideways</button></div>
<p style="color:#aaa">Pale words</p><p>Role: undefined</p><p style="width:80px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">A title that is far too long</p>
<button style="min-height:20px;height:20px">Tiny</button><button style="outline:none" id="open" onclick="this.nextElementSibling.hidden=false">Open</button><div hidden>Opened text</div>
<button><svg width="10" height="10"></svg></button><input placeholder="Search" style="font-size:13px"><div style="height:700px"></div>
<button>Last one</button><nav><a href="#a">One</a><a href="#b">Two</a><a href="#c">Three</a><a href="#d">Fourth entry</a></nav>
HTML
cat >"$T/good.html" <<HTML
$head</style><h1>Good</h1><label>Name <input></label><button>Save</button><p>Some text to read.</p>
HTML
bad=$(node "$look" "$T/out" "file://$T/bad.html" --widths 390 2>&1); good=$(node "$look" "$T/out2" "file://$T/good.html" --dark 2>&1); open=$(node "$look" "$T/out3" "file://$T/bad.html" --widths 390 --fill 'input=needle' --click '#open' 2>&1)
has() { if grep -qE -- "$2" <<<"$3"; then echo "ok    $1"; else echo "WRONG $1"; failed=1; fi; }
has unreachable 'cannot be reached.*Unreachable' "$bad"; has sideways 'scrolling sideways.*Sideways' "$bad"; has covered 'covered.*Last one' "$bad"
has "beside the screen" 'outside the screen.*Fourth|off the screen.*Fourth' "$bad"; has contrast 'low contrast.*Pale' "$bad"; has "raw value" 'raw value.*undefined' "$bad"
has "cut text" 'text cut off.*far too' "$bad"; has "touch area" 'under 44 px.*Tiny' "$bad"; has "no name" 'without a name' "$bad"; has "no label" 'without a label.*Search' "$bad"; has zoom 'under 16 px' "$bad"
has "after a click" 'after input = needle, #open' "$open"
if grep -E '^- ' <<<"$good" | grep -qv 'words on\|same as'; then echo "WRONG the good page:"; grep -E '^- ' <<<"$good"; failed=1; else echo "ok    nothing on the good page"; fi
[ -s "$T/out2/side-by-side-390.png" ] && [ -s "$T/out2/side-by-side-1280.png" ] && [ -s "$T/out/controls.png" ] && echo "ok    pictures" || { echo "WRONG pictures"; failed=1; }
exit $failed
