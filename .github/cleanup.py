"""Hide the purchase surface and the official Telegram links behind flags.

Nothing is ripped out. Two switches in BuildVars, both defaulting to hidden:

  BLOCK_PURCHASES = true
    Layers on top of the checks Telegram already has. Hides the Premium row,
    the gift row, the Stars row and every buy button, and the Premium screen and
    the Stars window refuse to open. Features an existing Premium account
    already has keep working: the block only applies to accounts without
    Premium, exactly like the server-driven mode the terms describe.

  SHOW_OFFICIAL_TELEGRAM_LINKS = false
    Hides the Help section of Settings (Ask a question, Telegram FAQ, Telegram
    Features, Privacy Policy) and points the update prompts at this project's
    releases page instead of the official Telegram app in the Play Store or the
    Huawei store. The rows, their click handlers and the original addresses all
    stay in the code.

Kept visible on purpose: the one-line Telegram API disclosure, the sign-up
steps and their terms acceptance, and channel sponsored messages.

Every patch is idempotent and must match exactly once; a miss aborts the build
rather than shipping half a change.
"""
import pathlib, sys

ROOT = pathlib.Path('TMessagesProj/src/main/java/org/telegram')
MC = ROOT / 'messenger/MessagesController.java'
BV = ROOT / 'messenger/BuildVars.java'
SA = ROOT / 'ui/SettingsActivity.java'
SIA = ROOT / 'ui/Stars/StarsIntroActivity.java'

FLAGS_OLD = '    public static String BUILD_VERSION_STRING = BuildConfig.BUILD_VERSION_STRING;'
FLAGS_NEW = '''    public static String BUILD_VERSION_STRING = BuildConfig.BUILD_VERSION_STRING;

    // ECHANGETEC: true hides the whole purchase surface (Premium row and screen,
    // gift row, Stars window, every buy button) because this fork ships no store
    // billing. Existing Premium features keep working. Set to false to restore.
    public static boolean BLOCK_PURCHASES = true;

    // ECHANGETEC: false hides every link that would send a user to the official
    // Telegram app, its FAQ, its features page or its policy pages. The rows and
    // their handlers stay in the code; set this to true to bring them back.
    public static boolean SHOW_OFFICIAL_TELEGRAM_LINKS = false;'''

STORE_OLD = '    public static String PLAYSTORE_APP_URL = "https://play.google.com/store/apps/details?id=org.telegram.messenger";'
STORE_NEW = ('    public static String PLAYSTORE_APP_URL = SHOW_OFFICIAL_TELEGRAM_LINKS\n'
             '        ? "https://play.google.com/store/apps/details?id=org.telegram.messenger"\n'
             '        : "https://github.com/sofianmojtabi-cmyk/estihlak-messenger/releases";')

HUAWEI_OLD = '    public static String HUAWEI_STORE_URL = "https://appgallery.huawei.com/app/C101184875";'
HUAWEI_NEW = ('    public static String HUAWEI_STORE_URL = SHOW_OFFICIAL_TELEGRAM_LINKS\n'
              '        ? "https://appgallery.huawei.com/app/C101184875"\n'
              '        : "https://github.com/sofianmojtabi-cmyk/estihlak-messenger/releases";')

MC_OLD = '''    public boolean starsPurchaseAvailable() {
        return !config.starsLocked.get();
    }
    public boolean premiumFeaturesBlocked() {
        return config.premiumLocked.get() && !getUserConfig().isPremium();
    }
    public boolean premiumPurchaseBlocked() {
        return config.premiumLocked.get();
    }'''

MC_NEW = '''    public boolean starsPurchaseAvailable() {
        return !BuildVars.BLOCK_PURCHASES && !config.starsLocked.get();
    }
    public boolean premiumFeaturesBlocked() {
        return (BuildVars.BLOCK_PURCHASES || config.premiumLocked.get()) && !getUserConfig().isPremium();
    }
    public boolean premiumPurchaseBlocked() {
        return BuildVars.BLOCK_PURCHASES || config.premiumLocked.get();
    }'''

HELP_OLD = '''        items.add(UItem.asHeader(getString(R.string.SettingsHelp)));
        items.add(SettingCell.Factory.of(17, IconBackgroundColors.ORANGE.top, IconBackgroundColors.ORANGE.bottom, R.drawable.settings_ask, getString(R.string.AskAQuestion)));
        items.add(SettingCell.Factory.of(18, IconBackgroundColors.BLUE_LIGHT.top, IconBackgroundColors.BLUE_LIGHT.bottom, R.drawable.settings_faq, getString(R.string.TelegramFAQ)));
        items.add(SettingCell.Factory.of(23, IconBackgroundColors.PURPLE.top, IconBackgroundColors.PURPLE.bottom, R.drawable.settings_features, getString(R.string.TelegramFeatures)));
        items.add(SettingCell.Factory.of(19, IconBackgroundColors.GREEN.top, IconBackgroundColors.GREEN.bottom, R.drawable.settings_policy, getString(R.string.PrivacyPolicy)));
'''

HELP_NEW = '''        if (BuildVars.SHOW_OFFICIAL_TELEGRAM_LINKS) {
            items.add(UItem.asHeader(getString(R.string.SettingsHelp)));
            items.add(SettingCell.Factory.of(17, IconBackgroundColors.ORANGE.top, IconBackgroundColors.ORANGE.bottom, R.drawable.settings_ask, getString(R.string.AskAQuestion)));
            items.add(SettingCell.Factory.of(18, IconBackgroundColors.BLUE_LIGHT.top, IconBackgroundColors.BLUE_LIGHT.bottom, R.drawable.settings_faq, getString(R.string.TelegramFAQ)));
            items.add(SettingCell.Factory.of(23, IconBackgroundColors.PURPLE.top, IconBackgroundColors.PURPLE.bottom, R.drawable.settings_features, getString(R.string.TelegramFeatures)));
            items.add(SettingCell.Factory.of(19, IconBackgroundColors.GREEN.top, IconBackgroundColors.GREEN.bottom, R.drawable.settings_policy, getString(R.string.PrivacyPolicy)));
        }
'''

SIA_OLD = '''    public boolean onFragmentCreate() {
        NotificationCenter.getInstance(currentAccount).addWeakObserver(this, NotificationCenter.starOptionsLoaded);'''

SIA_NEW = '''    public boolean onFragmentCreate() {
        // ECHANGETEC: no store billing here, so the Stars window never opens while
        // purchases are blocked. Same guard the Premium screen already has.
        if (!getMessagesController().starsPurchaseAvailable()) {
            return false;
        }
        NotificationCenter.getInstance(currentAccount).addWeakObserver(this, NotificationCenter.starOptionsLoaded);'''


def patch(path, old, new, label, sentinel=None):
    s = path.read_text(encoding='utf-8')
    if sentinel and sentinel in s:
        print('cleanup: %s already applied' % label)
        return
    n = s.count(old)
    if n != 1:
        print('cleanup: ERROR %s expected 1 match, found %d' % (label, n))
        sys.exit(1)
    path.write_text(s.replace(old, new), encoding='utf-8')
    print('cleanup: patched %s' % label)


patch(BV, FLAGS_OLD, FLAGS_NEW, 'build flags', sentinel='BLOCK_PURCHASES')
patch(BV, STORE_OLD, STORE_NEW, 'Play Store link', sentinel='SHOW_OFFICIAL_TELEGRAM_LINKS\n        ? "https://play.google.com')
patch(BV, HUAWEI_OLD, HUAWEI_NEW, 'Huawei store link', sentinel='SHOW_OFFICIAL_TELEGRAM_LINKS\n        ? "https://appgallery.huawei.com')
patch(MC, MC_OLD, MC_NEW, 'premium/stars gates', sentinel='BuildVars.BLOCK_PURCHASES')
patch(SIA, SIA_OLD, SIA_NEW, 'Stars window guard', sentinel='starsPurchaseAvailable()')
patch(SA, HELP_OLD, HELP_NEW, 'Settings help section', sentinel='BuildVars.SHOW_OFFICIAL_TELEGRAM_LINKS')

LA = ROOT / 'ui/LoginActivity.java'
STR_DEFAULT = pathlib.Path('TMessagesProj/src/main/res/values/strings.xml')
STR_AR = pathlib.Path('TMessagesProj/src/main/res/values-ar/strings.xml')

SETPAGE_OLD = '    public void setPage(@ViewNumber int page, boolean animated, Bundle params, boolean back) {'
SETPAGE_NEW = '''    public void setPage(@ViewNumber int page, boolean animated, Bundle params, boolean back) {
        if (page == VIEW_PAY && BuildVars.BLOCK_PURCHASES) {
            // ECHANGETEC: sign-in never shows a payment screen. Telegram answers a
            // code request with "payment required" for some numbers; when purchases
            // are blocked we drop the person back on the number field and say why.
            page = VIEW_PHONE_INPUT;
            animated = true;
            params = null;
            back = true;
            needShowAlert(getString(R.string.RestorePasswordNoEmailTitle), getString(R.string.EchangetecNoPaidCode));
        }'''

STR_EN = '    <string name="EchangetecNoPaidCode">This number needs a paid code. This app does not support paid codes. Try another number.</string>'
STR_DA = '    <string name="EchangetecNoPaidCode">This number needs a paid code. This app does not support paid codes. Try another number.</string>'


def add_string(path, line, label):
    s = path.read_text(encoding='utf-8')
    if 'EchangetecNoPaidCode' in s:
        print('cleanup: %s already applied' % label)
        return
    i = s.rfind('</resources>')
    if i < 0:
        print('cleanup: ERROR no closing resources tag in %s' % path)
        sys.exit(1)
    path.write_text(s[:i] + line + '\n' + s[i:], encoding='utf-8')
    print('cleanup: added string to %s' % label)


patch(LA, SETPAGE_OLD, SETPAGE_NEW, 'login payment guard', sentinel='EchangetecNoPaidCode')
add_string(STR_DEFAULT, STR_EN, 'default strings')
add_string(STR_AR, STR_DA, 'Arabic strings (English text; Darija comes from darija.json)')

LRS = ROOT / 'ui/Components/Premium/LimitReachedBottomSheet.java'
LRS_OLD = 'public class LimitReachedBottomSheet extends BottomSheetWithRecyclerListView implements NotificationCenter.NotificationCenterDelegate {'
LRS_NEW = '''public class LimitReachedBottomSheet extends BottomSheetWithRecyclerListView implements NotificationCenter.NotificationCenterDelegate {

    // ECHANGETEC: the limits themselves stay enforced, but the window that explains
    // them by selling Premium never opens. Nothing to buy here, so nothing to say.
    @Override
    public void show() {
        if (org.telegram.messenger.BuildVars.BLOCK_PURCHASES
                && MessagesController.getInstance(currentAccount).premiumFeaturesBlocked()) {
            return;
        }
        super.show();
    }'''

patch(LRS, LRS_OLD, LRS_NEW, 'limit sheet suppression', sentinel='ECHANGETEC: the limits themselves stay enforced')

LC = ROOT / 'messenger/LocaleController.java'
LC_OLD = '''        if (BuildVars.USE_CLOUD_STRINGS) {
            value = localizationExternal.getByResNameOrResId(context, key, stringRes);
            if (value != null) {
                return value;
            }

            value = localizationExternal.getByResName(fallback);
            if (value != null) {
                return value;
            }
        }

        checkLocalizationInternal();
        value = localizationInternal.getByResNameOrResId(context, key, stringRes);
        if (value != null) {
            return value;
        }

        return localizationInternal.getByResName(fallback);'''

LC_NEW = '''        // ECHANGETEC: the strings shipped inside the app win over anything Telegram
        // sends down as a language pack, so the Darija text cannot be replaced by
        // the standard Arabic pack at runtime. Keys we do not ship still fall back
        // to the pack below, so the rest of the interface stays translated.
        checkLocalizationInternal();
        value = localizationInternal.getByResNameOrResId(context, key, stringRes);
        if (value != null) {
            return value;
        }

        if (BuildVars.USE_CLOUD_STRINGS) {
            value = localizationExternal.getByResNameOrResId(context, key, stringRes);
            if (value != null) {
                return value;
            }

            value = localizationExternal.getByResName(fallback);
            if (value != null) {
                return value;
            }
        }

        return localizationInternal.getByResName(fallback);'''

patch(LC, LC_OLD, LC_NEW, 'shipped strings take priority', sentinel='the Darija text cannot be replaced')

# --- Darija as its own language entry -------------------------------------
# The Darija strings live in values-ar-rMA (written by apply_darija.py) and are
# listed as their own language, so choosing "العربية" still gives stock Arabic.
LC = ROOT / 'messenger/LocaleController.java'
AR_BLOCK_OLD = '''        localeInfo = new LocaleInfo();
        localeInfo.name = "العربية";
        localeInfo.nameEnglish = "Arabic";
        localeInfo.shortName = localeInfo.pluralLangCode = "ar";
        localeInfo.pathToFile = null;
        localeInfo.builtIn = true;
        localeInfo.isRtl = true;
        languages.add(localeInfo);
        languagesDict.put(localeInfo.shortName, localeInfo);'''
AR_BLOCK_NEW = AR_BLOCK_OLD + '''

        localeInfo = new LocaleInfo();
        localeInfo.name = "الدارجة المغربية";
        localeInfo.nameEnglish = "Moroccan Darija";
        localeInfo.shortName = "ar-MA";
        localeInfo.pluralLangCode = "ar_MA";
        localeInfo.pathToFile = null;
        localeInfo.builtIn = true;
        localeInfo.isRtl = true;
        languages.add(localeInfo);
        languagesDict.put(localeInfo.shortName, localeInfo);'''

DEFAULT_OLD = '''            if (lang == null) {
                lang = "ar";
            }'''
DEFAULT_NEW = '''            if (lang == null) {
                // ECHANGETEC: Darija is the default on first launch. Ordinary Arabic
                // stays available in the language list as its own entry.
                lang = "ar-MA";
            }'''

patch(LC, AR_BLOCK_OLD, AR_BLOCK_NEW, 'Darija language entry', sentinel='الدارجة المغربية')
patch(LC, DEFAULT_OLD, DEFAULT_NEW, 'Darija as default language', sentinel='lang = "ar-MA";')
