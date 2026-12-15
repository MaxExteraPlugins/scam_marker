import base64
import time
import zlib
import threading

from java import jclass
from org.telegram.messenger import ApplicationLoader

from base_plugin import BasePlugin
from android_utils import log
from typing import Any, List

__id__ = "scam_marker"
__name__ = "Scam Marker"
__description__ = "Помечает распространителей вредоносных плагинов: красная метка в профиле, красный ник в списке чатов и в чате.\n\nБаза автоматически загружается из @exteragram_pidors."
__author__ = "@itNotMax - @MaxExteraPlugins"
__version__ = "2.4.0"
__icon__ = "MaxExteraPluginsStickers/18"
__min_version__ = "12.10.6"
__app_version__ = ">=12.1.1"
__sdk_version__ = ">=1.4.3.3"

ENTRY_CLASS = "com.exteraplugins.scam_marker.Main"
DEX_BEGIN = "__DEX_BEGIN__"
DEX_END = "__DEX_END__"


class L:
    _T = {
        "description": {
            "ru": "Помечает распространителей вредоносных плагинов: красная метка в профиле, красный ник в списке чатов и в чате.\n\nБаза автоматически загружается из @exteragram_pidors.",
            "en": "Marks malicious plugin distributors: red badge in profile, red name in chat list and chat.\n\nDatabase is automatically loaded from @exteragram_pidors.",
        },
        "scam_title": {
            "ru": "🚫 В SCAM СПИСКЕ ПЛАГИНОВ!",
            "en": "🚫 ON THE SCAM PLUGIN LIST!",
        },
        "scam_subtitle": {
            "ru": "Статус безопасности",
            "en": "Security status",
        },
        "warning_title": {
            "ru": "⚠️ Осторожно!",
            "en": "⚠️ Be careful!",
        },
        "warning_pm": {
            "ru": "Вы собираетесь начать общение с человеком из скам-базы плагинмейкеров ExteraGram.\n\nБудьте осторожны и не доверяйте ему.",
            "en": "You are about to start a conversation with a person from the ExteraGram plugin maker scam database.\n\nBe careful and do not trust them.",
        },
        "warning_group": {
            "ru": "В этом чате есть пользователи из скам-базы плагинмейкеров ExteraGram.\n\nБудьте осторожны и не доверяйте им.",
            "en": "There are users from the ExteraGram plugin maker scam database in this chat.\n\nBe careful and do not trust them.",
        },
        "btn_got_it": {
            "ru": "Понятно",
            "en": "Got it",
        },
        "btn_mute_here": {
            "ru": "Не показывать здесь",
            "en": "Don't show here",
        },
    }

    @classmethod
    def is_ru(cls) -> bool:
        try:
            from org.telegram.messenger import LocaleController
            cur = str(LocaleController.getInstance().getCurrentLocale().getLanguage() or "").lower()
            if cur.startswith("ru") or cur.startswith("uk") or cur.startswith("be") or cur.startswith("kk"):
                return True
            if cur:
                return False
        except Exception:
            pass

        try:
            from java.util import Locale
            code = str(Locale.getDefault().getLanguage() or "").lower()
            if code.startswith("ru") or code.startswith("uk") or code.startswith("be") or code.startswith("kk"):
                return True
        except Exception:
            pass

        return False

    @classmethod
    def get(cls, key: str, default: str = "") -> str:
        entry = cls._T.get(key)
        if not entry:
            return default or key
        lang = "ru" if cls.is_ru() else "en"
        return entry.get(lang) or entry.get("en") or default or key


class Dex:
    def __init__(self, ec):
        self.ec = ec
        self.clazz = None
        self.loaded = False
        self._m = {}

    def load(self):
        if self.loaded:
            return
        if self.clazz is None:
            ctx = ApplicationLoader.applicationContext
            if not ctx:
                raise RuntimeError("no ctx")
            self.clazz = jclass("dalvik.system.InMemoryDexClassLoader")(jclass("java.nio.ByteBuffer").wrap(self._rp()), ctx.getClassLoader()).loadClass(self.ec)
            for m in self.clazz.getDeclaredMethods():
                m.setAccessible(True)
                self._m[str(m.getName())] = m
        self._m["load"].invoke(None)
        self.loaded = True

    def unload(self):
        try:
            if self.loaded and "unload" in self._m:
                self._m["unload"].invoke(None)
        except Exception:
            pass
        self.loaded = False

    def call(self, name, *args):
        try:
            if self.loaded and name in self._m:
                return self._m[name].invoke(None, *args)
        except Exception as e:
            log(f"[ScamMarker] dex.{name}: {e}")
        return None

    def _rp(self):
        _dex_b64 = globals().get("_DEX_PAYLOAD")
        if _dex_b64:
            import base64, zlib
            return zlib.decompress(base64.b64decode(_dex_b64))
        with open(__file__, "r", encoding="utf-8") as f:
            t = f.read()
        b = t.split(f"# {DEX_BEGIN}", 1)[1].split(f"# {DEX_END}", 1)[0]
        p = "".join(l.strip()[1:].strip() for l in b.splitlines() if l.strip().startswith("#"))
        if not p:
            raise RuntimeError("dex empty")
        return zlib.decompress(base64.b64decode(p))



# ============================================================
# MaxExteraPlugins Shared Author & Channel Subscription Module
# ============================================================
class AuthorChannelHelper:
    CONFIG_URL = "https://raw.githubusercontent.com/MaxExteraPlugins/config/main/links.json"

    DEFAULT_LINKS = {
        "channel_username": "MaxExteraPlugins",
        "channel_url": "https://t.me/MaxExteraPlugins",
        "header": {"ru": "MaxExteraPlugins", "en": "MaxExteraPlugins"},
        "buttons": [
            {"title": {"ru": "Канал автора", "en": "Author's Channel"}, "icon": "msg_channel", "url": "https://t.me/MaxExteraPlugins"},
            {"title": {"ru": "Поддержать автора", "en": "Support author"}, "icon": "msg_share", "url": "https://t.me/itNotMax"},
            {"title": {"ru": "Сообщить о баге", "en": "Report a bug"}, "icon": "msg_help", "url": "https://t.me/itNotMax"}
        ]
    }

    _TEXTS = {
        "install_card_title": {"ru": "Подпишитесь на канал", "en": "Subscribe to channel"},
        "install_card_msg": {
            "ru": (
                "Мы делаем плагины бесплатными и доступными для всех: пожалуйста, "
                "поддержите нас подпиской на официальный канал @MaxExteraPlugins.\n\n"
                "Там публикуются обновления, важные новости и анонсы новых плагинов."
            ),
            "en": (
                "We keep our plugins free and accessible for everyone: please "
                "support us by subscribing to our official channel @MaxExteraPlugins.\n\n"
                "Updates, news, and new plugin announcements are published there."
            )
        },
        "open_channel_btn": {"ru": "Перейти на канал", "en": "Open channel"},
        "remind_later_btn": {"ru": "Напомнить позже", "en": "Remind later"},
        "never_show_btn": {"ru": "Больше не показывать", "en": "Don't show again"},
        "sub_thank_you": {"ru": "Спасибо за подписку на наш канал!", "en": "Thank you for subscribing to our channel!"},
        "settings_channel": {"ru": "Канал автора", "en": "Author's Channel"},
        "settings_donate": {"ru": "Поддержать автора", "en": "Support author"},
        "settings_bug_report": {"ru": "Сообщить о баге", "en": "Report a bug"}
    }

    @classmethod
    def is_ru(cls) -> bool:
        try:
            from org.telegram.messenger import LocaleController
            lang = str(LocaleController.getInstance().getCurrentLocale().getLanguage() or "").lower()
            return lang in ("ru", "be", "uk", "kk")
        except Exception:
            return True

    @classmethod
    def tr(cls, key: str) -> str:
        entry = cls._TEXTS.get(key, {})
        return entry.get("ru" if cls.is_ru() else "en", entry.get("en", key))

    def __init__(self, plugin, icon_sticker=None):
        self.plugin = plugin
        self.icon_sticker = icon_sticker or getattr(plugin, "__icon__", "MaxExteraPluginsStickers/1")
        self._stopped = False
        self._active_dialog = None

    def on_load(self):
        self._stopped = False
        self._active_dialog = None
        self._load_remote_links_async()
        self._check_initial_subscription_flow()

    def on_event(self, event_type):
        try:
            if self._stopped or self.plugin.get_setting("was_subscribed", False):
                return
            name = str(event_type).upper()
            if name.endswith("START") or name.endswith("RESUME"):
                def _bg_check():
                    try:
                        if self._stopped or self.plugin.get_setting("was_subscribed", False):
                            return
                        if self.is_subscribed():
                            def _ui_done():
                                if self._stopped:
                                    return
                                self.plugin.set_setting("was_subscribed", True)
                                self._dismiss_active_dialog()
                                self._notify_subscribed()
                            from android_utils import run_on_ui_thread
                            run_on_ui_thread(_ui_done)
                    except Exception:
                        pass
                from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
                run_on_queue(_bg_check, EXTERNAL_NETWORK_QUEUE)
        except Exception:
            pass

    def on_unload(self):
        self._stopped = True
        self._dismiss_active_dialog()

    def is_allowed(self) -> bool:
        return True

    def _get_links(self) -> dict:
        raw = self.plugin.get_setting("remote_links_cache", None)
        if raw:
            try:
                import json
                data = json.loads(raw)
                if isinstance(data, dict): return data
            except Exception:
                pass
        return self.DEFAULT_LINKS

    def _load_remote_links_async(self):
        def worker():
            try:
                if self._stopped:
                    return
                import time, urllib.request, json
                now = int(time.time())
                last_ts = int(self.plugin.get_setting("remote_links_cache_ts", 0) or 0)
                if now - last_ts < 21600 and self.plugin.get_setting("remote_links_cache", None):
                    if not int(self.plugin.get_setting("resolved_channel_id", 0) or 0):
                        links = self._get_links()
                        self._resolve_channel_in_telegram(links.get("channel_username", "MaxExteraPlugins"))
                    return
                req = urllib.request.Request(self.CONFIG_URL, headers={"User-Agent": "MaxExteraPlugins"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    if resp.status == 200 and not self._stopped:
                        data = json.loads(resp.read().decode("utf-8"))
                        if isinstance(data, dict):
                            self.plugin.set_setting("remote_links_cache", json.dumps(data))
                            self.plugin.set_setting("remote_links_cache_ts", now)
                            self._resolve_channel_in_telegram(data.get("channel_username", "MaxExteraPlugins"))
            except Exception:
                pass
        from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
        run_on_queue(worker, EXTERNAL_NETWORK_QUEUE)

    def _open_url(self, url: str, view=None):
        try:
            from org.telegram.messenger.browser import Browser
            from org.telegram.messenger import ApplicationLoader
            from client_utils import get_last_fragment
            ctx = None
            if view is not None:
                ctx = view.getContext()
            if ctx is None:
                frag = get_last_fragment()
                if frag is not None:
                    ctx = frag.getParentActivity()
            if ctx is None:
                ctx = ApplicationLoader.applicationContext
            Browser.openUrl(ctx, url)
        except Exception:
            pass

    def _resolve_channel_in_telegram(self, username: str):
        try:
            from org.telegram.messenger import UserConfig, MessagesController
            from org.telegram.tgnet import TLRPC, ConnectionsManager
            from client_utils import RequestCallback
            clean_user = str(username or "").lstrip("@")
            if not clean_user:
                return
            acc = int(UserConfig.selectedAccount)
            mc = MessagesController.getInstance(acc)
            if not mc: return
            req = TLRPC.TL_contacts_resolveUsername()
            req.username = clean_user
            helper_ref = self
            def _on_resolved(response, error):
                try:
                    if helper_ref._stopped or error is not None or response is None:
                        return
                    chats = getattr(response, "chats", None)
                    if chats is not None and chats.size() > 0:
                        try:
                            MessagesController.getInstance(acc).putChats(chats, False)
                        except Exception:
                            pass
                        c = chats.get(0)
                        cid = getattr(c, "id", 0)
                        if cid > 0:
                            helper_ref.plugin.set_setting("resolved_channel_id", int(cid))
                except Exception:
                    pass
            ConnectionsManager.getInstance(acc).sendRequest(req, RequestCallback(_on_resolved, acc))
        except Exception:
            pass

    def is_subscribed(self) -> bool:
        try:
            from org.telegram.messenger import UserConfig, MessagesController, MessagesStorage
            from java.lang import Long as JLong
            links = self._get_links()
            target = str(links.get("channel_username", "MaxExteraPlugins") or "MaxExteraPlugins").lower().lstrip("@")
            saved_cid = int(self.plugin.get_setting("resolved_channel_id", 0) or 0)

            for acc in range(UserConfig.MAX_ACCOUNT_COUNT):
                try:
                    uconf = UserConfig.getInstance(acc)
                    if not uconf.isClientActivated():
                        continue

                    mc = MessagesController.getInstance(acc)
                    storage = MessagesStorage.getInstance(acc)

                    # 1. In-memory check by resolved_channel_id
                    if saved_cid and mc is not None:
                        try:
                            c = mc.getChat(JLong(saved_cid))
                            if c is not None:
                                left = bool(getattr(c, "left", True))
                                kicked = bool(getattr(c, "kicked", False))
                                if not left and not kicked:
                                    return True
                        except Exception:
                            pass

                    # 2. In-memory check by username
                    if mc is not None:
                        try:
                            chat = mc.getUserOrChat(target)
                            if chat is not None:
                                cid = int(getattr(chat, "id", 0) or 0)
                                if cid and not saved_cid:
                                    saved_cid = cid
                                    self.plugin.set_setting("resolved_channel_id", cid)
                                left = bool(getattr(chat, "left", True))
                                kicked = bool(getattr(chat, "kicked", False))
                                if not left and not kicked:
                                    return True
                        except Exception:
                            pass

                    # 3. In-memory dialogs check
                    if mc is not None:
                        try:
                            dialog_lists = []
                            d_chan = getattr(mc, "dialogsChannelsOnly", None)
                            if d_chan is not None and d_chan.size() > 0:
                                dialog_lists.append(d_chan)
                            d_all = mc.getAllDialogs() if hasattr(mc, "getAllDialogs") else getattr(mc, "allDialogs", None)
                            if d_all is not None and d_all.size() > 0:
                                dialog_lists.append(d_all)

                            for d_list in dialog_lists:
                                limit = min(d_list.size(), 300)
                                for i in range(limit):
                                    d = d_list.get(i)
                                    did = getattr(d, "id", 0)
                                    if did < 0:
                                        cid = -did
                                        if saved_cid and cid == saved_cid:
                                            c = mc.getChat(JLong(cid))
                                            if c is not None:
                                                left = bool(getattr(c, "left", True))
                                                kicked = bool(getattr(c, "kicked", False))
                                                if not left and not kicked:
                                                    return True
                                        else:
                                            c = mc.getChat(JLong(cid))
                                            if c is not None:
                                                uname = str(getattr(c, "username", "") or "").lower()
                                                if uname == target:
                                                    if not saved_cid:
                                                        saved_cid = cid
                                                        self.plugin.set_setting("resolved_channel_id", cid)
                                                    left = bool(getattr(c, "left", True))
                                                    kicked = bool(getattr(c, "kicked", False))
                                                    if not left and not kicked:
                                                        return True
                        except Exception:
                            pass

                    # 4. Storage check (SQLite on disk)
                    if storage is not None:
                        if saved_cid:
                            try:
                                if storage.containsLocalDialog(JLong(-saved_cid)):
                                    c_sync = storage.getChatSync(JLong(saved_cid))
                                    if c_sync is not None:
                                        left = bool(getattr(c_sync, "left", True))
                                        kicked = bool(getattr(c_sync, "kicked", False))
                                        if not left and not kicked:
                                            return True
                                    else:
                                        return True
                            except Exception:
                                pass

                        try:
                            db = storage.getDatabase()
                            if db is not None:
                                if saved_cid:
                                    try:
                                        cur = db.queryFinalized("SELECT did FROM dialogs WHERE did = ?", [JLong(-saved_cid)])
                                        if cur is not None:
                                            has_row = bool(cur.next())
                                            cur.dispose()
                                            if has_row:
                                                return True
                                    except Exception:
                                        pass

                                pass
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass
        return False

    def prepend_settings(self, original_items=None) -> list:
        from ui.settings import Header, Text, Divider

        if original_items and any(getattr(x, "text", "") == "MaxExteraPlugins" for x in original_items if type(x).__name__ == "Header"):
            return original_items

        links = self._get_links()
        buttons_config = links.get("buttons")

        author_items = []
        if isinstance(buttons_config, list):
            for btn in buttons_config:
                if not isinstance(btn, dict): continue
                raw_url = btn.get("url")
                if isinstance(raw_url, dict):
                    keys = [
                        getattr(self.plugin, "id", None),
                        globals().get("__id__", None),
                        globals().get("__name__", None),
                        self.plugin.__class__.__name__
                    ]
                    keys += [k.lower() for k in keys if isinstance(k, str)]
                    resolved_url = ""
                    for k in keys:
                        if k and k in raw_url:
                            resolved_url = str(raw_url[k] or "").strip()
                            if resolved_url:
                                break
                    url = resolved_url
                elif isinstance(raw_url, str):
                    url = raw_url.strip()
                else:
                    url = ""

                if not url: continue

                title_data = btn.get("title")
                if isinstance(title_data, dict):
                    title = title_data.get("ru" if self.is_ru() else "en") or title_data.get("en") or title_data.get("ru") or ""
                elif isinstance(title_data, str) and title_data:
                    title = title_data
                else:
                    title = btn.get("title_ru" if self.is_ru() else "title_en") or btn.get("title_ru") or btn.get("title_en") or ""

                if not title: continue
                icon = str(btn.get("icon") or "msg_channel").strip()

                def make_click(u):
                    return lambda v=None: self._open_url(u, v)

                author_items.append(Text(text=title, icon=icon, on_click=make_click(url)))
        else:
            for k, text_key, icon_name in [
                ("channel_url", "settings_channel", "msg_channel"),
                ("donate_url", "settings_donate", "msg_share"),
                ("bug_report_url", "settings_bug_report", "msg_help")
            ]:
                u = str(links.get(k) or "").strip()
                if u:
                    author_items.append(Text(text=self.tr(text_key), icon=icon_name, on_click=lambda v=None, target_u=u: self._open_url(target_u, v)))

        res = []
        if author_items:
            hdr = links.get("header") or "MaxExteraPlugins"
            if isinstance(hdr, dict):
                hdr_text = hdr.get("ru" if self.is_ru() else "en") or hdr.get("ru") or hdr.get("en") or "MaxExteraPlugins"
            else:
                hdr_text = str(hdr)
            res.append(Header(text=hdr_text))
            res.extend(author_items)
            res.append(Divider())

        if original_items:
            res.extend(original_items)
        return res

    def _dismiss_active_dialog(self):
        try:
            if self._active_dialog is not None:
                self._active_dialog.dismiss()
        except Exception:
            pass
        self._active_dialog = None

    def _is_dialog_active(self) -> bool:
        try:
            if self._active_dialog is not None:
                dlg = self._active_dialog.get_dialog() if hasattr(self._active_dialog, "get_dialog") else self._active_dialog
                return bool(dlg is not None and dlg.isShowing())
        except Exception:
            pass
        return False

    def _notify_subscribed(self):
        try:
            from ui.bulletin import BulletinHelper
            BulletinHelper.show_success(self.tr("sub_thank_you"))
        except Exception:
            pass

    def _check_initial_subscription_flow(self):
        def flow():
            try:
                if self._stopped or self.plugin.get_setting("never_show_sub_prompt", False):
                    return

                current_ver = str(getattr(self.plugin, "__version__", globals().get("__version__", "1.0.0")) or "1.0.0")
                last_prompted_ver = self.plugin.get_setting("last_prompted_version", None)

                # Only show on install (last_prompted_ver is None) or update (last_prompted_ver != current_ver)
                if last_prompted_ver is not None and str(last_prompted_ver) == current_ver:
                    return

                if self.is_subscribed():
                    self.plugin.set_setting("last_prompted_version", current_ver)
                    self.plugin.set_setting("was_subscribed", True)
                    return

                if not self._stopped:
                    self._show_subscription_prompt(current_ver)
            except Exception:
                pass
        from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
        run_on_queue(flow, EXTERNAL_NETWORK_QUEUE, 1500)

    def _m3_jint(self, argb: int) -> int:
        argb &= 0xFFFFFFFF
        return argb - 0x100000000 if argb >= 0x80000000 else argb

    def _m3_blend(self, c1: int, c2: int, ratio: float) -> int:
        c1 &= 0xFFFFFFFF
        c2 &= 0xFFFFFFFF
        inv = 1.0 - ratio
        r = int(((c1 >> 16) & 0xFF) * inv + ((c2 >> 16) & 0xFF) * ratio)
        g = int(((c1 >> 8) & 0xFF) * inv + ((c2 >> 8) & 0xFF) * ratio)
        b = int((c1 & 0xFF) * inv + (c2 & 0xFF) * ratio)
        r = 0 if r < 0 else (255 if r > 255 else r)
        g = 0 if g < 0 else (255 if g > 255 else g)
        b = 0 if b < 0 else (255 if b > 255 else b)
        return self._m3_jint(0xFF000000 | (r << 16) | (g << 8) | b)

    def _m3_sys_color(self, ctx, name: str, fallback: int) -> int:
        try:
            from android.os import Build
            if ctx is not None and Build.VERSION.SDK_INT >= 31:
                cid = ctx.getResources().getIdentifier(name, "color", "android")
                if cid != 0:
                    return int(ctx.getColor(cid))
        except Exception:
            pass
        return self._m3_jint(fallback)

    def _m3_palette(self, ctx) -> dict:
        from org.telegram.ui.ActionBar import Theme
        is_dark = bool(Theme.isCurrentThemeDark())
        if is_dark:
            n900 = self._m3_sys_color(ctx, "system_neutral1_900", 0xFF191C20)
            n800 = self._m3_sys_color(ctx, "system_neutral1_800", 0xFF2E3135)
            n1000 = self._m3_sys_color(ctx, "system_neutral1_1000", 0xFF0C0E12)
            n100 = self._m3_sys_color(ctx, "system_neutral1_100", 0xFFE2E2E9)
            nv200 = self._m3_sys_color(ctx, "system_neutral2_200", 0xFFC4C6D0)
            nv700 = self._m3_sys_color(ctx, "system_neutral2_700", 0xFF44474F)
            return {
                "dark": True,
                "surface": self._m3_blend(n900, n1000, 0.55),
                "surfaceContainer": n900,
                "surfaceContainerHigh": self._m3_blend(n900, n800, 0.45),
                "surfaceContainerHighest": self._m3_blend(n900, n800, 0.85),
                "primary": self._m3_sys_color(ctx, "system_accent1_200", 0xFFB0C6FF),
                "onPrimary": self._m3_sys_color(ctx, "system_accent1_800", 0xFF002D6E),
                "secondaryContainer": self._m3_sys_color(ctx, "system_accent2_700", 0xFF3E4759),
                "onSecondaryContainer": self._m3_sys_color(ctx, "system_accent2_100", 0xFFDAE2F9),
                "onSurface": n100,
                "onSurfaceVariant": nv200,
                "outlineVariant": nv700,
            }
        else:
            n10 = self._m3_sys_color(ctx, "system_neutral1_10", 0xFFFBFBFF)
            n50 = self._m3_sys_color(ctx, "system_neutral1_50", 0xFFF0F1F8)
            n100 = self._m3_sys_color(ctx, "system_neutral1_100", 0xFFE3E5EE)
            n900 = self._m3_sys_color(ctx, "system_neutral1_900", 0xFF1A1B20)
            nv700 = self._m3_sys_color(ctx, "system_neutral2_700", 0xFF45464F)
            nv200 = self._m3_sys_color(ctx, "system_neutral2_200", 0xFFC5C6D0)
            return {
                "dark": False,
                "surface": self._m3_blend(n10, n50, 0.25),
                "surfaceContainer": n50,
                "surfaceContainerHigh": self._m3_blend(n50, n100, 0.50),
                "surfaceContainerHighest": n100,
                "primary": self._m3_sys_color(ctx, "system_accent1_600", 0xFF3E5AA9),
                "onPrimary": self._m3_jint(0xFFFDFDFF),
                "secondaryContainer": self._m3_sys_color(ctx, "system_accent2_100", 0xFFDAE2F9),
                "onSecondaryContainer": self._m3_sys_color(ctx, "system_accent2_900", 0xFF131C2B),
                "onSurface": n900,
                "onSurfaceVariant": nv700,
                "outlineVariant": nv200,
            }

    def _m3_shape(self, bg: int, radius_dp: float, stroke: int = 0):
        from android.graphics.drawable import GradientDrawable
        from org.telegram.messenger import AndroidUtilities
        gd = GradientDrawable()
        gd.setColor(self._m3_jint(bg))
        gd.setCornerRadius(float(AndroidUtilities.dp(radius_dp)))
        if stroke:
            gd.setStroke(AndroidUtilities.dp(1), self._m3_jint(stroke))
        return gd

    def _m3_ripple(self, bg: int, fg: int, radius_dp: float, stroke: int = 0):
        from android.content.res import ColorStateList
        from android.graphics.drawable import RippleDrawable
        content = self._m3_shape(bg, radius_dp, stroke)
        mask = self._m3_shape(0xFFFFFFFF, radius_dp, 0)
        ripple = self._m3_jint(((fg & 0x00FFFFFF) | 0x2A000000))
        return RippleDrawable(ColorStateList.valueOf(ripple), content, mask)

    def _create_card_content(self, act, title_text, message_text, pal=None):
        try:
            from android.widget import LinearLayout, TextView, ImageView
            from android.view import Gravity
            from org.telegram.messenger import AndroidUtilities

            dp = AndroidUtilities.dp
            if pal is None:
                pal = self._m3_palette(act)

            layout = LinearLayout(act)
            layout.setOrientation(LinearLayout.VERTICAL)
            layout.setGravity(Gravity.CENTER_HORIZONTAL)

            sticker_drawable = None
            if self.icon_sticker:
                try:
                    import client_utils as _cu
                    _csd_fn = getattr(_cu, "create_sticker_drawable", None)
                    if callable(_csd_fn):
                        sticker_drawable = _csd_fn(self.icon_sticker, dp(104), dp(104))
                except Exception:
                    pass

            if sticker_drawable is not None:
                iv = ImageView(act)
                iv.setImageDrawable(sticker_drawable)
                lp_iv = LinearLayout.LayoutParams(dp(104), dp(104))
                lp_iv.gravity = Gravity.CENTER_HORIZONTAL
                lp_iv.bottomMargin = dp(14)
                layout.addView(iv, lp_iv)

            if title_text:
                tt = TextView(act)
                tt.setText(title_text)
                tt.setTextSize(20.0)
                tt.setTypeface(AndroidUtilities.bold())
                tt.setTextColor(pal["onSurface"])
                tt.setGravity(Gravity.CENTER_HORIZONTAL)
                lp_t = LinearLayout.LayoutParams(-1, -2)
                lp_t.bottomMargin = dp(10)
                layout.addView(tt, lp_t)

            if message_text:
                msg_card = LinearLayout(act)
                msg_card.setOrientation(LinearLayout.VERTICAL)
                msg_card.setBackground(self._m3_shape(pal["surfaceContainer"], 20))
                msg_card.setPadding(dp(16), dp(14), dp(16), dp(14))

                mt = TextView(act)
                mt.setText(message_text)
                mt.setTextSize(14.0)
                mt.setTextColor(pal["onSurfaceVariant"])
                mt.setLineSpacing(float(dp(3)), 1.0)
                mt.setGravity(Gravity.CENTER_HORIZONTAL)
                msg_card.addView(mt, LinearLayout.LayoutParams(-1, -2))

                lp_m = LinearLayout.LayoutParams(-1, -2)
                lp_m.bottomMargin = dp(18)
                layout.addView(msg_card, lp_m)

            return layout
        except Exception:
            return None

    def _show_subscription_prompt(self, current_ver: str):
        def show():
            try:
                if self._stopped or self._is_dialog_active(): return
                from client_utils import get_last_fragment
                frag = get_last_fragment()
                if not frag: return
                act = frag.getParentActivity()
                if not act: return

                links = self._get_links()
                url = links.get("channel_url", "https://t.me/MaxExteraPlugins")

                from android.app import Dialog
                from android.content import DialogInterface
                from android.graphics.drawable import ColorDrawable
                from android.os import Build
                from android.view import Gravity, HapticFeedbackConstants, View, ViewGroup, Window
                from android.widget import FrameLayout, LinearLayout, TextView
                from java import dynamic_proxy
                from org.telegram.messenger import AndroidUtilities

                dp = AndroidUtilities.dp
                pal = self._m3_palette(act)

                card = LinearLayout(act)
                card.setOrientation(LinearLayout.VERTICAL)
                card.setBackground(self._m3_shape(pal["surfaceContainerHigh"], 28, pal["outlineVariant"] if pal["dark"] else 0))
                card.setPadding(dp(24), dp(24), dp(24), dp(22))
                if Build.VERSION.SDK_INT >= 21:
                    card.setElevation(0.0)

                content = self._create_card_content(act, self.tr("install_card_title"), self.tr("install_card_msg"), pal)
                if content is not None:
                    card.addView(content, LinearLayout.LayoutParams(-1, -2))

                class _ClickProxy(dynamic_proxy(View.OnClickListener)):
                    def __init__(self, cb):
                        super().__init__()
                        self._cb = cb
                    def onClick(self, v):
                        try:
                            v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP)
                        except Exception:
                            pass
                        self._cb()

                def _make_pill(label, bg, fg, on_tap, bottom_margin_dp=8):
                    btn = TextView(act)
                    btn.setText(label)
                    btn.setAllCaps(False)
                    btn.setTextSize(14.0)
                    btn.setTypeface(AndroidUtilities.bold())
                    btn.setTextColor(fg)
                    btn.setGravity(Gravity.CENTER)
                    btn.setBackground(self._m3_ripple(bg, fg, 999))
                    btn.setPadding(dp(20), dp(12), dp(20), dp(12))
                    btn.setClickable(True)
                    btn.setFocusable(True)
                    if Build.VERSION.SDK_INT >= 21:
                        btn.setElevation(0.0)
                        btn.setStateListAnimator(None)
                    btn.setOnClickListener(_ClickProxy(on_tap))
                    lp = LinearLayout.LayoutParams(-1, -2)
                    if bottom_margin_dp:
                        lp.bottomMargin = dp(bottom_margin_dp)
                    card.addView(btn, lp)

                def on_open_channel():
                    self._dismiss_active_dialog()
                    self.plugin.set_setting("last_prompted_version", current_ver)
                    self._open_url(url)

                def on_remind_later():
                    self._dismiss_active_dialog()
                    self.plugin.set_setting("last_prompted_version", current_ver)

                def on_never_show():
                    self._dismiss_active_dialog()
                    self.plugin.set_setting("never_show_sub_prompt", True)
                    self.plugin.set_setting("last_prompted_version", current_ver)

                _make_pill(self.tr("open_channel_btn"), pal["primary"], pal["onPrimary"], on_open_channel, 8)
                _make_pill(self.tr("remind_later_btn"), pal["secondaryContainer"], pal["onSecondaryContainer"], on_remind_later, 8)
                _make_pill(self.tr("never_show_btn"), pal["surfaceContainerHighest"], pal["onSurfaceVariant"], on_never_show, 0)

                dlg = Dialog(act)
                dlg.requestWindowFeature(Window.FEATURE_NO_TITLE)
                dlg.setCanceledOnTouchOutside(True)

                outer = FrameLayout(act)
                outer.setPadding(dp(20), dp(16), dp(20), dp(16))
                lp_card = FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
                lp_card.gravity = Gravity.CENTER
                outer.addView(card, lp_card)
                dlg.setContentView(outer)

                w = dlg.getWindow()
                if w is not None:
                    w.setBackgroundDrawable(ColorDrawable(0))
                    screen_w = act.getResources().getDisplayMetrics().widthPixels
                    target_w = min(screen_w, dp(380))
                    w.setLayout(target_w, ViewGroup.LayoutParams.WRAP_CONTENT)
                    w.setDimAmount(0.55)

                class _DismissProxy(dynamic_proxy(DialogInterface.OnDismissListener)):
                    def __init__(self, cb):
                        super().__init__()
                        self._cb = cb
                    def onDismiss(self, d):
                        self._cb()

                try:
                    dlg.setOnDismissListener(_DismissProxy(lambda: self.plugin.set_setting("last_prompted_version", current_ver)))
                except Exception:
                    pass

                dlg.show()
                self._active_dialog = dlg
                self.plugin.set_setting("last_prompted_version", current_ver)
            except Exception:
                pass
        from android_utils import run_on_ui_thread
        run_on_ui_thread(show)

class ScamMarker(BasePlugin):
    def __init__(self):
        super().__init__()
        self.dex = Dex(ENTRY_CLASS)

    def on_plugin_load(self):
        self._author_helper = AuthorChannelHelper(self, icon_sticker=globals().get("__icon__", "MaxExteraPluginsStickers/18"))
        self._author_helper.on_load()
        def load_dex():
            try:
                self.dex.load()
            except Exception as e:
                log(f"[ScamMarker] dex load: {e}")
        threading.Thread(target=load_dex, daemon=True, name="ScamMarker-init").start()

    def on_plugin_unload(self):
        if hasattr(self, "_author_helper"):
            self._author_helper.on_unload()
        try:
            self.dex.unload()
        except Exception:
            pass

    def on_app_event(self, event_type):
        if hasattr(self, '_author_helper'):
            self._author_helper.on_event(event_type)

    def create_settings(self):
        if hasattr(self, '_author_helper'):
            return self._author_helper.prepend_settings([])
        return []


__plugin__ = ScamMarker


# __DEX_BEGIN__
# PLACEHOLDER
# __DEX_END__