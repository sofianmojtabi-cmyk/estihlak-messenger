import json, re, pathlib

cfg = json.loads(pathlib.Path('.github/darija.json').read_text(encoding='utf-8'))
f = pathlib.Path('TMessagesProj/src/main/res/values-ar/strings.xml')
s = f.read_text(encoding='utf-8')
PH = re.compile(r'%\d+\$[sd]')
applied = 0
skipped = []
for key, val in cfg.items():
    pat = re.compile(r'(<string name="%s">)(.*?)(</string>)' % re.escape(key), re.S)
    m = pat.search(s)
    if not m:
        continue
    current = m.group(2)
    if set(PH.findall(current)) != set(PH.findall(val)):
        skipped.append(key)
        continue
    s = s[:m.start()] + m.group(1) + val + m.group(3) + s[m.end():]
    applied += 1
f.write_text(s, encoding='utf-8')
print('darija: applied', applied, 'of', len(cfg), 'strings; skipped for placeholder mismatch:', skipped)
