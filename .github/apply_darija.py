"""Apply the Darija strings over the Arabic locale at build time.

Two kinds of keys are handled:

  bundled  the key already exists in values-ar/strings.xml, so the value is
           swapped in place. Its format placeholders must match the original
           exactly, because a mismatch crashes at runtime.
  added    the key exists only in values/strings.xml, meaning Telegram serves it
           from its language pack at runtime. The Darija line is appended as a
           new Arabic entry, so it is compiled into the app and wins over the
           pack (see the string-lookup change in LocaleController).

Either way a line that would render wrong or crash is never shipped: that key
simply stays in whatever language it had.

Values are escaped for Android resources first: apostrophes and double quotes
get a backslash, stray ampersands become entities (existing &#123; and &amp;
forms are left alone).
"""
import json, pathlib, re

cfg = json.loads(pathlib.Path('.github/darija.json').read_text(encoding='utf-8'))
ar_path = pathlib.Path('TMessagesProj/src/main/res/values-ar/strings.xml')
en_path = pathlib.Path('TMessagesProj/src/main/res/values/strings.xml')
s = ar_path.read_text(encoding='utf-8')
en = en_path.read_text(encoding='utf-8')

PH = re.compile(r'%(?:\d+\$)?[sd]')
ENTITY = re.compile(r'&(?!#\d+;|#x[0-9a-fA-F]+;|amp;|lt;|gt;|quot;|apos;)')

en_values = dict(re.findall(r'<string name="([^"]+)">(.*?)</string>', en, re.S))


def escape(v):
    v = ENTITY.sub('&amp;', v)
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
        if not same_placeholders(m.group(2), val):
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

ar_path.write_text(s, encoding='utf-8')
print('darija: patched %d bundled, added %d new, skipped %d (placeholder mismatch or unknown key)'
      % (patched, added, len(skipped)))
if skipped:
    print('darija: skipped keys:', skipped[:20], '...' if len(skipped) > 20 else '')
