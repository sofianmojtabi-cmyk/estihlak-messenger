import json, re, pathlib
cfg = json.loads(pathlib.Path('.github/darija.json').read_text(encoding='utf-8'))
f = pathlib.Path('TMessagesProj/src/main/res/values-ar/strings.xml')
s = f.read_text(encoding='utf-8')
applied = 0
for key, val in cfg.items():
    pat = re.compile(r'(<string name="%s">)(.*?)(</string>)' % re.escape(key), re.S)
    if pat.search(s):
        s = pat.sub(lambda m: m.group(1) + val + m.group(3), s, count=1)
        applied += 1
f.write_text(s, encoding='utf-8')
print('darija: applied', applied, 'of', len(cfg), 'strings into the Arabic locale')
