"""Build the Darija language pack from the stock Arabic one, at build time.

Darija is its own language entry ("الدارجة المغربية"), not a rewrite of Arabic.
So this script:

  1. reads the stock values-ar/strings.xml and leaves it untouched, so choosing
     "العربية" in settings still gives ordinary Arabic;
  2. writes values-ar-rMA/strings.xml: a full copy of the Arabic file with the
     Darija lines applied on top;
  3. for keys that only exist in values/strings.xml (Telegram serves those from
     its language pack), appends them, so they are compiled into the app.

A line is only applied when its format placeholders (%1$s, %2$d, ...) match the
original exactly, because a mismatch crashes at runtime. Anything else keeps the
Arabic text. Apostrophes and quotes are escaped for Android resources first.
"""
import json, pathlib, re, shutil

cfg = json.loads(pathlib.Path('.github/darija.json').read_text(encoding='utf-8'))
res = pathlib.Path('TMessagesProj/src/main/res')
ar_path = res / 'values-ar/strings.xml'
en_path = res / 'values/strings.xml'
out_dir = res / 'values-ar-rMA'
out_path = out_dir / 'strings.xml'

s = ar_path.read_text(encoding='utf-8')
en = en_path.read_text(encoding='utf-8')

PH = re.compile(r'%(?:\d+\$)?[sd]')
ENTITY = re.compile(r'&(?!#\d+;|#x[0-9a-fA-F]+;|amp;|lt;|gt;|quot;|apos;)')

en_values = dict(re.findall(r'<string name="([^"]+)">(.*?)</string>', en, re.S))


def escape(v):
    v = ENTITY.sub('&amp;', v)
    v = v.replace('<', '&lt;').replace('>', '&gt;')
    v = v.replace("'", "\\'")
    v = v.replace('"', '\\"')
    return v


def same_placeholders(a, b):
    return sorted(set(PH.findall(a))) == sorted(set(PH.findall(b)))


patched = 0
added = 0
skipped = []
appends = []

for key, val in cfg.items():
    pat = re.compile(r'(<string name="%s">)(.*?)(</string>)' % re.escape(key), re.S)
    m = pat.search(s)
    if m:
        # English is the real contract: Arabic singular forms sometimes drop a
        # numeric placeholder (e.g. "one star"), so accept a Darija line whose
        # placeholders match the English string too.
        en_val = en_values.get(key)
        if not same_placeholders(m.group(2), val) and not (en_val is not None and same_placeholders(en_val, val)):
            skipped.append(key)
            continue
        s = s[:m.start()] + m.group(1) + escape(val) + m.group(3) + s[m.end():]
        patched += 1
        continue
    original = en_values.get(key)
    if original is None:
        skipped.append(key)
        continue
    if not same_placeholders(original, val):
        skipped.append(key)
        continue
    appends.append('    <string name="%s">%s</string>' % (key, escape(val)))
    added += 1

if appends:
    i = s.rfind('</resources>')
    if i < 0:
        raise SystemExit('darija: no closing resources tag in values-ar/strings.xml')
    s = s[:i] + '\n'.join(appends) + '\n' + s[i:]

out_dir.mkdir(parents=True, exist_ok=True)
out_path.write_text(s, encoding='utf-8')
print('darija: values-ar-rMA written with %d Darija lines (%d replaced, %d added), %d skipped'
      % (patched + added, patched, added, len(skipped)))
if skipped:
    print('darija: skipped keys:', skipped[:20], '...' if len(skipped) > 20 else '')
