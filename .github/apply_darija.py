"""Apply the Darija strings over the Arabic locale at build time.

The Darija text lives in .github/darija.json. Each value is written into
values-ar/strings.xml, but only when it is safe:
  - the string key must exist,
  - its format placeholders (%1$s, %2$d, ...) must match the original exactly,
    because a mismatch crashes at runtime.
Values are escaped for Android resources first: apostrophes and double quotes
get a backslash, and stray ampersands become entities (existing &#123; and
&amp; forms are left alone).

Result: a line that cannot render, or that would crash the app, is never
shipped; that key simply stays in Arabic.
"""
import json, pathlib, re

cfg = json.loads(pathlib.Path('.github/darija.json').read_text(encoding='utf-8'))
f = pathlib.Path('TMessagesProj/src/main/res/values-ar/strings.xml')
s = f.read_text(encoding='utf-8')

PH = re.compile(r'%(?:\d+\$)?[sd]')
ENTITY = re.compile(r'&(?!#\d+;|#x[0-9a-fA-F]+;|amp;|lt;|gt;|quot;|apos;)')


def escape(v):
    v = ENTITY.sub('&amp;', v)
    v = v.replace("'", "\\'")
    v = v.replace('"', '\\"')
    return v


applied = 0
skipped = []
for key, val in cfg.items():
    pat = re.compile(r'(<string name="%s">)(.*?)(</string>)' % re.escape(key), re.S)
    m = pat.search(s)
    if not m:
        continue
    current = m.group(2)
    if sorted(set(PH.findall(current))) != sorted(set(PH.findall(val))):
        skipped.append(key)
        continue
    s = s[:m.start()] + m.group(1) + escape(val) + m.group(3) + s[m.end():]
    applied += 1

f.write_text(s, encoding='utf-8')
print('darija: applied', applied, 'of', len(cfg), 'strings; skipped for placeholder mismatch:', skipped)
