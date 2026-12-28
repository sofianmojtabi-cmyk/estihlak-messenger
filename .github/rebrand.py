import json, pathlib, re, html

cfg = json.loads(pathlib.Path('rebrand.json').read_text(encoding='utf-8'))
name = cfg['app_name']
dev = cfg.get('developer', '')
about = cfg.get('about_suffix') or '%1$s'
line = f'{name} · {dev} · unofficial client using the Telegram API · %1$s' if dev else f'{name} · %1$s'

root = pathlib.Path('TMessagesProj/src/main/res')
patched = 0
for f in sorted(root.glob('values*/strings.xml')):
    s = f.read_text(encoding='utf-8')
    s2 = re.sub(r'(<string name="AppName">)[^<]*(</string>)', lambda m: m.group(1) + name + m.group(2), s)
    s2 = re.sub(r'(<string name="AppNameBeta">)[^<]*(</string>)', lambda m: m.group(1) + name + m.group(2), s2)
    s2 = re.sub(r'(<string name="TelegramVersion">)[^<]*(</string>)', lambda m: m.group(1) + line + m.group(2), s2)
    if s2 != s:
        f.write_text(s2, encoding='utf-8')
        patched += 1
print('rebrand: patched', patched, 'string files; app name =', name)
