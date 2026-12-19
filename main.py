import os
import threading
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup

import bot_core

Window.clearcolor = get_color_from_hex("#0F172A")


def styled_btn(text, bg="#2563EB", height=96):
    return Button(
        text=text,
        size_hint_y=None,
        height=height,
        background_normal="",
        background_color=get_color_from_hex(bg),
        color=(1, 1, 1, 1),
        bold=True,
    )


def show_toast(title, msg):
    box = BoxLayout(orientation="vertical", padding=16, spacing=12)
    lbl = Label(text=msg, halign="center", valign="middle")
    lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (inst.width, None)))
    btn = styled_btn("حسناً", "#16A34A", 84)
    box.add_widget(lbl)
    box.add_widget(btn)
    pop = Popup(title=title, content=box, size_hint=(0.88, 0.42), auto_dismiss=False)
    btn.bind(on_press=lambda *_: pop.dismiss())
    pop.open()


class BaseScreen(Screen):
    def header(self, title, back_to="home"):
        bar = BoxLayout(size_hint_y=None, height=96, spacing=10)
        btn_back = styled_btn("رجوع", "#334155", 96)
        btn_back.size_hint_x = 0.28
        btn_back.bind(on_press=lambda *_: self._go_back(back_to))
        lbl = Label(text=title, bold=True, font_size="20sp")
        bar.add_widget(btn_back)
        bar.add_widget(lbl)
        return bar

    def _go_back(self, back_to):
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = back_to


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(name="home", **kwargs)
        root = BoxLayout(orientation="vertical", padding=18, spacing=12)

        self.lbl_title = Label(
            text="بوت الشد الداخلي — تحكم كامل",
            font_size="22sp",
            bold=True,
            size_hint_y=None,
            height=70,
        )
        self.lbl_status = Label(
            text="الحالة: جاهز",
            color=get_color_from_hex("#38BDF8"),
            size_hint_y=None,
            height=72,
            halign="center",
        )
        self.lbl_status.bind(size=lambda inst, val: setattr(inst, "text_size", (inst.width, None)))
        root.add_widget(self.lbl_title)
        root.add_widget(self.lbl_status)

        grid = GridLayout(cols=2, spacing=10, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        items = [
            ("إضافة روابط", "links", "#2563EB"),
            ("نوع المخالفة", "violation", "#7C3AED"),
            ("الكليشات", "templates", "#0D9488"),
            ("العدد والتأخير", "settings", "#D97706"),
            ("الحسابات", "accounts", "#475569"),
            ("المعلومات", "info", "#1D4ED8"),
        ]
        for text, target, color in items:
            b = styled_btn(text, color, 105)
            b.bind(on_press=lambda _, t=target: self.go(t))
            grid.add_widget(b)

        root.add_widget(grid)

        btn_start = styled_btn("بدء البلاغات", "#16A34A", 115)
        btn_stop = styled_btn("إيقاف التشغيل", "#DC2626", 96)
        btn_start.bind(on_press=lambda *_: App.get_running_app().start_reports())
        btn_stop.bind(on_press=lambda *_: App.get_running_app().stop_all())

        root.add_widget(btn_start)
        root.add_widget(btn_stop)
        self.add_widget(root)

    def go(self, screen_name):
        self.manager.transition = SlideTransition(direction="left")
        self.manager.current = screen_name

    def on_pre_enter(self, *args):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        accs = len(bot_core.تحميل_حسابات_المستخدم(app.user_id))
        links = sum(len(v["معرفات"]) for v in st["المجموعات"].values())
        reason = " > ".join(st["مسار_المخالفة"]) or "غير محدد"
        running_txt = "يعمل" if st.get("جاري_الإرسال") else "جاهز"
        self.lbl_status.text = (
            f"الحالة: {running_txt} | حسابات: {accs} | روابط: {links} | "
            f"عدد: {st['عدد_البلاغات']} | تأخير: {st['سليب']}s\n"
            f"المخالفة: {reason}"
        )


class LinksScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name="links", **kwargs)
        root = BoxLayout(orientation="vertical", padding=16, spacing=12)
        root.add_widget(self.header("إدارة الروابط"))

        self.input_links = TextInput(
            hint_text="ضع رابط في كل سطر\nhttps://t.me/username/123\nhttps://t.me/c/1234567890/123",
            size_hint_y=0.55,
            background_color=get_color_from_hex("#1E293B"),
            foreground_color=(1, 1, 1, 1),
        )
        root.add_widget(self.input_links)

        row = BoxLayout(size_hint_y=None, height=96, spacing=10)
        btn_save = styled_btn("حفظ الروابط", "#16A34A", 96)
        btn_clear = styled_btn("حذف الكل", "#DC2626", 96)
        btn_save.bind(on_press=self.save_links)
        btn_clear.bind(on_press=self.clear_links)
        row.add_widget(btn_save)
        row.add_widget(btn_clear)
        root.add_widget(row)
        self.add_widget(root)

    def save_links(self, *_):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        added = 0
        invalid = 0
        with bot_core.قفل_حالة:
            for line in [s.strip() for s in self.input_links.text.splitlines() if s.strip()]:
                parsed = bot_core.تحليل_الرابط(line)
                if not parsed:
                    invalid += 1
                    continue
                chat, mid, priv = parsed
                grp = st["المجموعات"].setdefault(chat, {"خاص": priv, "معرفات": []})
                if mid not in grp["معرفات"]:
                    grp["معرفات"].append(mid)
                    added += 1
            bot_core.حفظ_إعدادات(app.user_id, st)
        self.input_links.text = ""
        msg = f"تم حفظ {added} رابط." + (f"\nتم تجاهل {invalid} سطر غير صالح." if invalid else "")
        show_toast("تم الحفظ", msg)

    def clear_links(self, *_):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        with bot_core.قفل_حالة:
            st["المجموعات"] = {}
            bot_core.حفظ_إعدادات(app.user_id, st)
        show_toast("تم", "تم حذف جميع الروابط.")


class ViolationScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name="violation", **kwargs)
        self.root_box = BoxLayout(orientation="vertical", padding=16, spacing=10)
        self.scroll = ScrollView()
        self.list_box = GridLayout(cols=1, spacing=8, size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        self.add_widget(self.root_box)

    def on_pre_enter(self, *args):
        self.rebuild()

    def rebuild(self):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        path = list(st["مسار_المخالفة"])

        node = bot_core.القائمة
        for step in path:
            if isinstance(node, dict) and step in node:
                node = node[step]

        self.root_box.clear_widgets()
        self.root_box.add_widget(self.header("نوع المخالفة"))

        lbl = Label(
            text="المسار الحالي: " + (" > ".join(path) if path else "الرئيسية"),
            size_hint_y=None,
            height=56,
            color=get_color_from_hex("#93C5FD"),
            halign="center",
        )
        lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (inst.width, None)))
        self.root_box.add_widget(lbl)

        self.list_box.clear_widgets()
        if isinstance(node, dict):
            for key in node.keys():
                b = styled_btn(key, "#334155", 88)
                b.bind(on_press=lambda _, k=key: self.choose(k))
                self.list_box.add_widget(b)
        else:
            btn_confirm = styled_btn("تأكيد وحفظ المخالفة", "#16A34A", 96)
            btn_confirm.bind(on_press=lambda *_: self._go_back("home"))
            self.list_box.add_widget(btn_confirm)

        row = BoxLayout(size_hint_y=None, height=88, spacing=10)
        btn_prev = styled_btn("السابق", "#475569", 88)
        btn_reset = styled_btn("إعادة ضبط", "#DC2626", 88)
        btn_prev.bind(on_press=self.go_prev)
        btn_reset.bind(on_press=self.reset_path)
        row.add_widget(btn_prev)
        row.add_widget(btn_reset)
        self.root_box.add_widget(self.scroll)
        self.root_box.add_widget(row)

    def choose(self, key):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        with bot_core.قفل_حالة:
            st["مسار_المخالفة"].append(key)
            bot_core.حفظ_إعدادات(app.user_id, st)
        self.rebuild()

    def go_prev(self, *_):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        with bot_core.قفل_حالة:
            if st["مسار_المخالفة"]:
                st["مسار_المخالفة"].pop()
                bot_core.حفظ_إعدادات(app.user_id, st)
        self.rebuild()

    def reset_path(self, *_):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        with bot_core.قفل_حالة:
            st["مسار_المخالفة"] = []
            bot_core.حفظ_إعدادات(app.user_id, st)
        self.rebuild()


class TemplatesScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name="templates", **kwargs)
        self.root_box = BoxLayout(orientation="vertical", padding=16, spacing=10)
        self.input_tpl = TextInput(
            hint_text="اكتب نص الكليشه هنا...",
            size_hint_y=None,
            height=180,
            background_color=get_color_from_hex("#1E293B"),
            foreground_color=(1, 1, 1, 1),
        )
        self.scroll = ScrollView()
        self.list_box = GridLayout(cols=1, spacing=8, size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        self.add_widget(self.root_box)

    def on_pre_enter(self, *args):
        self.rebuild()

    def rebuild(self):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        self.root_box.clear_widgets()
        self.root_box.add_widget(self.header("إدارة الكليشات"))
        self.root_box.add_widget(self.input_tpl)

        btn_add = styled_btn("إضافة كليشه", "#16A34A", 88)
        btn_add.bind(on_press=self.add_tpl)
        self.root_box.add_widget(btn_add)

        self.list_box.clear_widgets()
        for idx, text in enumerate(st["الكليشات"]):
            row = BoxLayout(size_hint_y=None, height=84, spacing=8)
            lbl = Label(text=f"{idx + 1}. {text[:45]}", halign="right")
            lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (inst.width, None)))
            btn_del = styled_btn("حذف", "#DC2626", 84)
            btn_del.size_hint_x = 0.25
            btn_del.bind(on_press=lambda _, i=idx: self.del_tpl(i))
            row.add_widget(lbl)
            row.add_widget(btn_del)
            self.list_box.add_widget(row)

        self.root_box.add_widget(self.scroll)

    def add_tpl(self, *_):
        txt = self.input_tpl.text.strip()
        if not txt:
            return
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        with bot_core.قفل_حالة:
            st["الكليشات"].append(txt[:900])
            bot_core.تحديث_نص_السبب(st)
            bot_core.حفظ_إعدادات(app.user_id, st)
        self.input_tpl.text = ""
        self.rebuild()

    def del_tpl(self, idx):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        with bot_core.قفل_حالة:
            if 0 <= idx < len(st["الكليشات"]):
                st["الكليشات"].pop(idx)
                bot_core.تحديث_نص_السبب(st)
                bot_core.حفظ_إعدادات(app.user_id, st)
        self.rebuild()


class SettingsScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name="settings", **kwargs)
        root = BoxLayout(orientation="vertical", padding=16, spacing=12)
        root.add_widget(self.header("العدد والتأخير"))

        self.inp_count = TextInput(
            hint_text="عدد البلاغات (مثال: 50)",
            input_filter="int",
            size_hint_y=None,
            height=88,
            background_color=get_color_from_hex("#1E293B"),
            foreground_color=(1, 1, 1, 1),
        )
        self.inp_sleep = TextInput(
            hint_text="التأخير بالثواني (مثال: 5 أو 0.5)",
            size_hint_y=None,
            height=88,
            background_color=get_color_from_hex("#1E293B"),
            foreground_color=(1, 1, 1, 1),
        )
        btn_save = styled_btn("حفظ الإعدادات", "#16A34A", 96)
        btn_save.bind(on_press=self.save_cfg)

        root.add_widget(self.inp_count)
        root.add_widget(self.inp_sleep)
        root.add_widget(btn_save)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        st = bot_core.get_state(App.get_running_app().user_id)
        self.inp_count.text = str(st["عدد_البلاغات"])
        self.inp_sleep.text = str(st["سليب"])

    def save_cfg(self, *_):
        app = App.get_running_app()
        st = bot_core.get_state(app.user_id)
        try:
            cnt = max(1, min(int(self.inp_count.text or 1), bot_core.اقصى_بلاغات))
            slp = max(0.1, min(float((self.inp_sleep.text or "5").replace(",", ".")), 3600.0))
        except ValueError:
            show_toast("خطأ", "أدخل أرقاماً صحيحة.")
            return
        with bot_core.قفل_حالة:
            st["عدد_البلاغات"] = cnt
            st["سليب"] = slp
            bot_core.حفظ_إعدادات(app.user_id, st)
        show_toast("تم الحفظ", f"العدد: {cnt} | التأخير: {slp}s")


class AccountsScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name="accounts", **kwargs)
        root = BoxLayout(orientation="vertical", padding=16, spacing=10)
        root.add_widget(self.header("إدارة الحسابات"))
        self.lbl_accs = Label(text="جاري التحميل...", size_hint_y=0.75, halign="center")
        self.lbl_accs.bind(size=lambda inst, val: setattr(inst, "text_size", (inst.width, None)))
        root.add_widget(self.lbl_accs)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        accs = bot_core.تحميل_حسابات_المستخدم(App.get_running_app().user_id)
        if not accs:
            self.lbl_accs.text = "لا توجد حسابات محفوظة في tg_accounts.json"
        else:
            self.lbl_accs.text = "\n".join(f"{i + 1}. {a.get('هاتف', 'حساب')}" for i, a in enumerate(accs))


class InfoScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name="info", **kwargs)
        root = BoxLayout(orientation="vertical", padding=16, spacing=10)
        root.add_widget(self.header("المعلومات"))
        self.lbl_info = Label(text="", halign="center")
        self.lbl_info.bind(size=lambda inst, val: setattr(inst, "text_size", (inst.width, None)))
        root.add_widget(self.lbl_info)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        st = bot_core.get_state(App.get_running_app().user_id)
        links_count = sum(len(v["معرفات"]) for v in st["المجموعات"].values())
        self.lbl_info.text = (
            f"المجموعات: {len(st['المجموعات'])}\n"
            f"الروابط: {links_count}\n"
            f"المخالفة: {' > '.join(st['مسار_المخالفة']) or 'غير محدد'}\n"
            f"الكليشات: {len(st['الكليشات'])}\n"
            f"العدد: {st['عدد_البلاغات']} | التأخير: {st['سليب']}s\n"
            f"الإجمالي: {st['اجمالي_الابلاغات']}"
        )


class BotApp(App):
    user_id = bot_core.OWNER_ID

    def build(self):
        data_dir = self.user_data_dir
        os.makedirs(data_dir, exist_ok=True)
        bot_core.ملف_الحسابات = os.path.join(data_dir, "tg_accounts.json")
        bot_core.ملف_المستخدمين = os.path.join(data_dir, "allowed_users.json")
        bot_core.ملف_الطلبات = os.path.join(data_dir, "pending_users.json")
        bot_core.ملف_الاحصائيات = os.path.join(data_dir, "user_stats.json")
        bot_core.ملف_الإعدادات = os.path.join(data_dir, "user_settings.json")
        bot_core.ملف_القفل = os.path.join(data_dir, ".bot_instance.lock")

        sm = ScreenManager()
        for scr in (
            HomeScreen(),
            LinksScreen(),
            ViolationScreen(),
            TemplatesScreen(),
            SettingsScreen(),
            AccountsScreen(),
            InfoScreen(),
        ):
            sm.add_widget(scr)
        return sm

    def start_reports(self):
        st = bot_core.get_state(self.user_id)
        accs = bot_core.تحميل_حسابات_المستخدم(self.user_id)
        if not accs:
            show_toast("تنبيه", "أضف حساباً واحداً على الأقل أولاً.")
            return
        if not st["المجموعات"]:
            show_toast("تنبيه", "أضف رابطاً واحداً على الأقل أولاً.")
            return
        if not st["مسار_المخالفة"]:
            show_toast("تنبيه", "اختر نوع المخالفة أولاً.")
            return
        with bot_core.قفل_حالة:
            if st.get("جاري_الإرسال"):
                show_toast("تنبيه", "الإرسال قيد التشغيل بالفعل.")
                return
            st["جاري_الإرسال"] = True
            st["إيقاف"] = False
            st["الخطوة"] = "RUNNING"
            accs_snap = [dict(h) for h in accs]
            groups_snap = {
                k: {"خاص": v["خاص"], "معرفات": list(v["معرفات"])}
                for k, v in st["المجموعات"].items()
            }
            path_snap = list(st["مسار_المخالفة"])
            reason_snap = st["نص_السبب"]
            count_snap = int(st["عدد_البلاغات"])

        def _worker():
            try:
                bot_core._تنفيذ_بلاغات(
                    self.user_id, accs_snap, groups_snap, path_snap, reason_snap, count_snap
                )
            finally:
                Clock.schedule_once(lambda dt: self._refresh_home(), 0)

        threading.Thread(target=_worker, daemon=True).start()
        show_toast("بدأ الإرسال", "تم بدء البلاغات في الخلفية.")

    def _refresh_home(self):
        if self.root and self.root.has_screen("home"):
            self.root.get_screen("home").on_pre_enter()

    def stop_all(self):
        st = bot_core.get_state(self.user_id)
        with bot_core.قفل_حالة:
            st["إيقاف"] = True
        show_toast("إيقاف", "تم إرسال أمر الإيقاف.")


if __name__ == "__main__":
    BotApp().run()
