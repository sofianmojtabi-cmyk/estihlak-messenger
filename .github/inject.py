import os, re, base64, pathlib

api_id = (os.environ.get('TELEGRAM_API_ID') or '').strip() or '4'
api_hash = (os.environ.get('TELEGRAM_API_HASH') or '').strip() or '014b35b6184100b085b0d0572f9b5103'

bv = pathlib.Path('TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java')
s = bv.read_text()
s2 = re.sub(r'public static int APP_ID = \d+;', 'public static int APP_ID = %s;' % api_id, s)
s2 = re.sub(r'public static String APP_HASH = "[0-9a-fA-F]*";', 'public static String APP_HASH = "%s";' % api_hash, s2)
bv.write_text(s2)

ks = (os.environ.get('KEYSTORE_B64') or '').strip()
if ks:
    p = pathlib.Path('TMessagesProj/config/release.keystore')
    p.write_bytes(base64.b64decode(ks))
    print('keystore written:', p, p.stat().st_size, 'bytes')

pw = (os.environ.get('KEYSTORE_PASSWORD') or '').strip()
alias = (os.environ.get('KEY_ALIAS') or '').strip() or 'istihlak'
gp = pathlib.Path('gradle.properties')
t = gp.read_text()
if pw:
    t = re.sub(r'(?m)^RELEASE_KEY_PASSWORD=.*$', 'RELEASE_KEY_PASSWORD=' + pw, t)
    t = re.sub(r'(?m)^RELEASE_STORE_PASSWORD=.*$', 'RELEASE_STORE_PASSWORD=' + pw, t)
t = re.sub(r'(?m)^RELEASE_KEY_ALIAS=.*$', 'RELEASE_KEY_ALIAS=' + alias, t)
gp.write_text(t)

print('api_id injected:', api_id)
print('api_hash injected:', 'yes' if api_hash else 'no')
print('app_id line ok:', 'APP_ID = %s;' % api_id in s2)
