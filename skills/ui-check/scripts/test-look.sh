#!/usr/bin/env bash
# Checks look.mjs with two made-up pages, one full of defects and one without. Needs Playwright.
set -uo pipefail
look=$(cd "$(dirname "$0")" && pwd)/look.mjs
T=$(mktemp -d); trap 'kill ${server:-} 2>/dev/null; rm -rf "$T"' EXIT; failed=0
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
# Things that look like defects and are none.
cat >"$T/tricky.html" <<HTML
$head .drawer{position:fixed;top:0;left:0;width:200px;transform:translateX(-100%)}</style><p>null Fehler gefunden</p><p>www.example.com</p>
<details><summary style="min-height:44px">More</summary><button>Inside</button></details><button><svg aria-label="Close" width="20" height="20"></svg></button><div class="drawer"><a href="#x">In the drawer</a></div>
<div style="position:relative;height:60px"><img alt="" style="position:absolute;width:300px;height:60px" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='60'%3E%3Crect width='300' height='60'/%3E%3C/svg%3E"><p style="position:relative;color:#fff;margin:0">On a dark picture</p></div><div style="height:1500px"></div><div style="position:relative;height:60px"><img alt="" style="position:absolute;width:300px;height:60px" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='60'%3E%3Crect width='300' height='60'/%3E%3C/svg%3E"><p style="position:relative;color:#fff;margin:0">Dark picture further down</p></div>
HTML
tricky=$(node "$look" "$T/out4" "file://$T/tricky.html" --widths 390 2>&1)
if grep -E '^- ' <<<"$tricky" | grep -qv 'words on'; then echo "WRONG the tricky page:"; grep -E '^- ' <<<"$tricky"; failed=1; else echo "ok    nothing on the tricky page"; fi
# A pale card on a picture, and a bottom bar with a transform: both are defects.
cat >"$T/more.html" <<HTML
$head nav{position:fixed;left:0;right:0;bottom:0;display:flex;transform:translateZ(0)}nav a{flex:none;width:130px}</style><div style="position:relative;height:80px"><img alt="" style="position:absolute;width:300px;height:80px" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='80'%3E%3Crect width='300' height='80'/%3E%3C/svg%3E"><p style="position:relative;background:#fff;color:#ccc">Pale on a card</p></div><nav><a href="#1">One</a><a href="#2">Two</a><a href="#3">Three</a><a href="#4">Four</a></nav>
HTML
more=$(node "$look" "$T/out8" "file://$T/more.html" --widths 390 2>&1); has "pale card on a picture" 'low contrast.*Pale on a card' "$more"; has "bar with a transform" 'outside the screen.*Four' "$more"
# A server that answers late and counts what is sent, an inner scroll area, a frame, faint text.
cat >"$T/server.mjs" <<'JS'
import http from 'node:http'; let posts = 0;
http.createServer((q, r) => { if (q.method === 'POST') { posts++; return setTimeout(() => r.end('Role: undefined'), 1200); }
  if (q.url === '/posts') return r.end(String(posts)); r.setHeader('content-type', 'text/html');
  r.end(`<html lang="en"><meta name="viewport" content="width=device-width"><style>body{margin:0}main{height:100vh;overflow:auto}button{min-height:44px;min-width:44px}</style><main><button id="go" onclick="out.textContent='Saving';fetch('/',{method:'POST'}).then(r=>r.text()).then(t=>out.textContent=t)">Go</button><p id="out"></p><p style="opacity:.3">Faint text</p><iframe src="about:blank"></iframe><div style="height:3000px"></div><p id="deep">Deep down</p></main>`); }).listen(0, '127.0.0.1', function () { console.log(this.address().port); });
JS
node "$T/server.mjs" >"$T/port" & server=$!; sleep 1; at=http://127.0.0.1:$(cat "$T/port")
late=$(node "$look" "$T/out5" "$at/" "$at/other" --click '#go' --dark --widths 390 2>&1)
has "answer that comes late" 'raw value.*Role: undefined' "$late"; has "steps only on the first page" 'ran 2 times' "$late"; has "and really so" '^2$' "$(curl -s "$at/posts")"
has "faint text" 'low contrast.*Faint' "$late"; has "a frame is named" 'NOT MEASURED.*1 iframes' "$late"; has "inner scroll area" 'scrolls by itself' "$late"
node "$look" "$T/out6" "$at/" --at '#deep' --widths 390 >/dev/null 2>&1; [ -s "$T/out6/start-390-at.png" ] && echo "ok    --at" || { echo "WRONG --at"; failed=1; }
has "folder forgotten" 'first argument' "$(cd "$T" && node "$look" "$at/a" "$at/b" 2>&1)"; has "= in the value" 'after input = a=b' "$(node "$look" "$T/out7" "file://$T/good.html" --widths 390 --fill 'input=a=b' 2>&1)"
[ -s "$T/out2/side-by-side-390.png" ] && [ -s "$T/out2/side-by-side-1280.png" ] && [ -s "$T/out/controls.png" ] && echo "ok    pictures" || { echo "WRONG pictures"; failed=1; }
exit $failed
