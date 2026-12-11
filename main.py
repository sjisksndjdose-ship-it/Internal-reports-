# pip install -U telethon kivy
# عدة حسابات عبر تدفق تسجيل الدخول الأصلي، إرسال متزامن، روابط رسائل متعددة، قائمة مخالفات عربية.

import asyncio
import difflib
import json
import os
import re
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from telethon import TelegramClient, functions, types, errors
from telethon.sessions import StringSession

اخضر = "\033[92m"
احمر = "\033[91m"
سماوي = "\033[96m"
اصفر = "\033[93m"
ارجواني = "\033[95m"
عريض = "\033[1m"
اعادة = "\033[0m"

ملف_الحسابات = "tg_accounts.json"  # يخزن معرف API ومفتاح API ورقم الهاتف والجلسة لكل حساب
ملاحظة_افتراضية = "مخالفة لشروط استخدام تيليجرام"
اقصى_بلاغات = 10000   # لكل دفعة روابط؛ التكرار من نفس الحساب لا يضيف جديداً
فاصل_زمني = 5          # ثوانٍ بين البلاغات

قفل_الإدخال_والإخراج = asyncio.Lock()
حدث_الإيقاف = threading.Event()
_خيط_الإيقاف_بدأ = False


def طباعة_الترحيب():
    print(f"""{ارجواني}{عريض}
╔══════════════════════════════════════════════════════════════╗
║            🕷️  محرك MO.DARK تيليثون v2.0  🕷️              ║
║       إرسال متزامن متعدد الحسابات • قائمة عربية كاملة      ║
╚══════════════════════════════════════════════════════════════╝{اعادة}
{سماوي}• وضع الإرسال المتزامن لجميع الحسابات مفعّل.{اعادة}
{اصفر}• اكتب (ss) ثم اضغط Enter أثناء الإرسال لإيقافه فوراً.{اعادة}
""")


def تشغيل_مراقب_الإيقاف():
    global _خيط_الإيقاف_بدأ
    if not _خيط_الإيقاف_بدأ:
        _خيط_الإيقاف_بدأ = True


def تطبيع_حساب(عنصر):
    if not isinstance(عنصر, dict):
        return None
    معرف = عنصر.get("معرف_api", عنصر.get("api_id"))
    مفتاح = عنصر.get("مفتاح_api", عنصر.get("api_hash", ""))
    هاتف = عنصر.get("هاتف", عنصر.get("phone", ""))
    جلسة = عنصر.get("جلسة", عنصر.get("session", ""))
    try:
        معرف_رقم = int(معرف) if معرف is not None and str(معرف).strip().isdigit() else None
    except Exception:
        معرف_رقم = None
    return {
        "معرف_api": معرف_رقم,
        "مفتاح_api": str(مفتاح or "").strip(),
        "هاتف": str(هاتف or "").strip(),
        "جلسة": str(جلسة or "").strip(),
    }


# ---------- شجرة قائمة المخالفات العربية ----------
سبب = "reason"      # عقدة نهائية: تطلب سبباً أو نصاً اختيارياً
مباشر = "direct"    # عقدة نهائية: ترسل البلاغ مباشرة

اطفال = {
    "إساءة جنسية للأطفال": سبب,
    "اعتداء جنسي على الأطفال": سبب,
}

القائمة = {
    "لم يعجبني": مباشر,
    "إساءة للأطفال": اطفال,
    "عنف": {
        "إهانات أو معلومات مضللة": سبب,
        "رسومات أو محتوى مشبوه": سبب,
        "عنف شديد، تشريح": سبب,
        "خطاب أو رموز كراهية": سبب,
        "دعوة للعنف": سبب,
        "جريمة منظمة": سبب,
        "إرهاب": سبب,
        "إساءة لحيوان": سبب,
    },
    "سلع وخدمات غير قانونية": {
        "أسلحة": سبب,
        "مخدرات": سبب,
        "وثائق مزيفة": سبب,
        "مال مزيف": سبب,
        "أدوات وبرامج اختراق": سبب,
        "بضائع مزيفة": سبب,
        "سلع وخدمات أخرى": سبب,
    },
    "محتوى للكبار غير قانوني": {
        "إساءة للأطفال": اطفال,
        "خدمات جنسية غير مصرّح بها": سبب,
        "إساءة لحيوان": سبب,
        "صور جنسية دون موافقة": سبب,
        "إباحية": سبب,
        "محتوى جنسي غير قانوني آخر": سبب,
    },
    "معلومات خاصة": {
        "صور خاصة": سبب,
        "رقم الهاتف": سبب,
        "العنوان": سبب,
        "وثائق أو بيانات مسروقة": سبب,
        "معلومات شخصية أخرى": سبب,
    },
    "نصب أو احتيال": {
        "انتحال شخصية": سبب,
        "مطالبات مالية خادعة أو غير واقعية": سبب,
        "برامج ضارة أو تصيّد": سبب,
        "بائع أو منتج أو خدمة احتيالية": سبب,
    },
    "حقوق النشر": سبب,
    "إزعاج": {
        "إهانات أو معلومات مضللة": سبب,
        "ترويج لمحتوى غير قانوني": سبب,
        "الترويج لمحتوى آخر": سبب,
    },
    "أخرى": {
        "لم يعجبني": سبب,
        "معلومات مزيفة أو تشهير": سبب,
        "محتوى للكبار غير قانوني": سبب,
        "سلع وخدمات غير قانونية": سبب,
        "شيء آخر": مباشر,
    },
    "ليس مخالفاً، ولكن يجب إزالته": مباشر,
}

نمط_خاص = re.compile(r"t\.me/c/(\d+)/(\d+)")
نمط_عام = re.compile(r"t\.me/([A-Za-z0-9_]{4,})/(\d+)")


def تحليل_الرابط(رابط):
    مطابقة = نمط_خاص.search(رابط)
    if مطابقة:
        return int("-100" + مطابقة.group(1)), int(مطابقة.group(2)), True
    مطابقة = نمط_عام.search(رابط)
    if مطابقة:
        return مطابقة.group(1), int(مطابقة.group(2)), False
    return None


def تطبيع_النص(نص):
    نص = re.sub(r"[\u064B-\u0652\u0640]", "", نص)
    نص = re.sub("[أإآ]", "ا", نص)
    نص = نص.replace("ة", "ه").replace("ى", "ي")
    نص = re.sub(r"[^\w\s]", "", نص)
    return " ".join(نص.split())


def مطابقة_الخيار(خيارات, تسمية):
    الهدف = تطبيع_النص(تسمية)
    الاسماء = {تطبيع_النص(خ.text): خ for خ in خيارات}
    if الهدف in الاسماء:
        return الاسماء[الهدف]
    الاقرب = difflib.get_close_matches(الهدف, list(الاسماء), n=1, cutoff=0.7)
    return الاسماء[الاقرب[0]] if الاقرب else None


def حفظ_الحسابات_مباشر(الحسابات):
    try:
        مسار_ملف = مسار_بيانات_التطبيق(ملف_الحسابات)
        with open(مسار_ملف, "w", encoding="utf-8") as ملف:
            json.dump(الحسابات, ملف, ensure_ascii=False, indent=2)
    except Exception as خطأ:
        print(f"{احمر}تعذر حفظ ملف الحسابات: {خطأ}{اعادة}")


async def حفظ_الحسابات(الحسابات):
    async with قفل_الإدخال_والإخراج:
        حفظ_الحسابات_مباشر(الحسابات)


def مسار_بيانات_التطبيق(اسم_الملف):
    التطبيق = App.get_running_app()
    if التطبيق and getattr(التطبيق, "user_data_dir", None):
        os.makedirs(التطبيق.user_data_dir, exist_ok=True)
        return os.path.join(التطبيق.user_data_dir, اسم_الملف)
    return اسم_الملف


def تحميل_الحسابات_من_ملف():
    الحسابات = []
    مسار_ملف = مسار_بيانات_التطبيق(ملف_الحسابات)
    if os.path.exists(مسار_ملف):
        try:
            with open(مسار_ملف, encoding="utf-8") as ملف:
                البيانات = json.load(ملف)
                if isinstance(البيانات, list):
                    for عنصر in البيانات:
                        مطبّع = تطبيع_حساب(عنصر)
                        if مطبّع is not None:
                            الحسابات.append(مطبّع)
        except Exception:
            الحسابات = []
    return الحسابات


def قراءة_الروابط_من_نص(نص_الروابط):
    المجموعات = {}   # محادثة -> {"خاص": bool, "معرفات": [..]}
    الإجمالي = 0
    تم_التحذير_الخاص = False
    for سطر_خام in نص_الروابط.splitlines():
        سطر = سطر_خام.strip()
        if not سطر:
            continue
        النتيجة = تحليل_الرابط(سطر)
        if not النتيجة:
            print(f"  {احمر}رابط غير صالح، تم تجاوزه: {سطر}{اعادة}")
            continue
        المحادثة, معرف_الرسالة, هل_هو_خاص = النتيجة
        if هل_هو_خاص and not تم_التحذير_الخاص:
            print(f"\n{احمر}{عريض}تحذير: تم إدخال رابط قناة أو مجموعة خاصة ({المحادثة}). تأكد من أن الحسابات عضو فيها ولها صلاحية الوصول للرسالة.{اعادة}\n")
            تم_التحذير_الخاص = True
        مجموعة = المجموعات.setdefault(المحادثة, {"خاص": هل_هو_خاص, "معرفات": []})
        if معرف_الرسالة not in مجموعة["معرفات"]:
            مجموعة["معرفات"].append(معرف_الرسالة)
            الإجمالي += 1
            print(f"  {اخضر}تم الحفظ ({الإجمالي}): {سطر}{اعادة}")
        else:
            print(f"  {اصفر}الرابط موجود مسبقاً في القائمة: {سطر}{اعادة}")
    return المجموعات


class واجهة_تفاعلية(ModalView):
    def __init__(self, العنوان, الخيارات=None, يسمح_بالإدخال=False, تلميح="", **kwargs):
        super().__init__(auto_dismiss=False, size_hint=(0.9, 0.75), **kwargs)
        صندوق = BoxLayout(orientation="vertical", padding=12, spacing=10)
        صندوق.add_widget(Label(text=العنوان, size_hint_y=None, height=48))

        النتيجة_المستقبلية = asyncio.get_event_loop().create_future()
        self._future = النتيجة_المستقبلية

        if الخيارات:
            تمرير = ScrollView(size_hint=(1, 1))
            قائمة_أزرار = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
            قائمة_أزرار.bind(minimum_height=قائمة_أزرار.setter("height"))
            for فهرس, خيار in enumerate(الخيارات, 1):
                زر = Button(text=f"{فهرس}. {خيار}", size_hint_y=None, height=46)
                زر.bind(on_release=lambda _, idx=فهرس: self._إغلاق_مع_نتيجة(idx))
                قائمة_أزرار.add_widget(زر)
            تمرير.add_widget(قائمة_أزرار)
            صندوق.add_widget(تمرير)

        if يسمح_بالإدخال:
            self.حقل = TextInput(hint_text=تلميح, multiline=False, size_hint_y=None, height=48)
            صندوق.add_widget(self.حقل)
            صف_أزرار = BoxLayout(size_hint_y=None, height=48, spacing=8)
            زر_تأكيد = Button(text="تأكيد")
            زر_تأكيد.bind(on_release=lambda _: self._إغلاق_مع_نتيجة(self.حقل.text.strip()))
            زر_تخطي = Button(text="تخطي")
            زر_تخطي.bind(on_release=lambda _: self._إغلاق_مع_نتيجة(""))
            صف_أزرار.add_widget(زر_تأكيد)
            صف_أزرار.add_widget(زر_تخطي)
            صندوق.add_widget(صف_أزرار)

        self.add_widget(صندوق)

    def _إغلاق_مع_نتيجة(self, قيمة):
        self.dismiss()
        if not self._future.done():
            self._future.set_result(قيمة)


async def طلب_إدخال_واجهة(العنوان, الخيارات=None, يسمح_بالإدخال=False, تلميح=""):
    حلقة = asyncio.get_running_loop()
    مستقبل = حلقة.create_future()

    def _فتح():
        نافذة = واجهة_تفاعلية(العنوان, الخيارات=الخيارات, يسمح_بالإدخال=يسمح_بالإدخال, تلميح=تلميح)

        def _تمرير_النتيجة(fut):
            if not مستقبل.done():
                حلقة.call_soon_threadsafe(مستقبل.set_result, fut.result())

        نافذة._future.add_done_callback(_تمرير_النتيجة)
        نافذة.open()

    Clock.schedule_once(lambda _: _فتح(), 0)
    return await مستقبل


async def اختيار_المخالفة():
    المسار, العقدة = [], القائمة
    العنوان = "اختر نوع المخالفة:"
    while isinstance(العقدة, dict):
        if حدث_الإيقاف.is_set():
            break
        الخيارات = list(العقدة.keys())
        رقم = await طلب_إدخال_واجهة(العنوان, الخيارات=الخيارات)
        تسمية = الخيارات[رقم - 1]
        المسار.append(تسمية)
        العقدة = العقدة[تسمية]
        العنوان = f"{تسمية}:"
    نص_السبب = ""
    if العقدة == سبب and not حدث_الإيقاف.is_set():
        قيمة = await طلب_إدخال_واجهة(
            "سبب أو نص البلاغ (اختياري):",
            يسمح_بالإدخال=True,
            تلميح="اتركه فارغاً للتخطي",
        )
        نص_السبب = str(قيمة or "").strip()
    return المسار, نص_السبب


async def عرض_الحالة(الاحصائيات):
    async with قفل_الإدخال_والإخراج:
        الاجزاء = [
            f"[{اسم}] ناجح: {بيانات['ناجح']} | فاشل: {بيانات['فاشل']}"
            for اسم, بيانات in الاحصائيات.items()
        ]
        التطبيق = App.get_running_app()
        if التطبيق:
            Clock.schedule_once(lambda _, نص="  ||  ".join(الاجزاء): التطبيق.تحديث_الإحصائيات(نص), 0)


async def تسجيل_الدخول(العميل, بيانات_الحساب, جميع_الحسابات):
    await العميل.connect()
    if await العميل.is_user_authorized():
        print(f"{اخضر}تم تسجيل الدخول مسبقاً (حساب محفوظ).{اعادة}")
        return True

    الهاتف = بيانات_الحساب.get("هاتف")
    if الهاتف:
        print(f"{سماوي}استخدام الرقم المحفوظ: {الهاتف}{اعادة}")
    else:
        الهاتف = str(await طلب_إدخال_واجهة(
            "رقم الهاتف (مع رمز الدولة، مثل +964...):",
            يسمح_بالإدخال=True,
            تلميح="+9647...",
        )).strip()
    await العميل.send_code_request(الهاتف)

    while True:
        الرمز = str(await طلب_إدخال_واجهة(
            f"رمز التحقق للحساب {الهاتف}:",
            يسمح_بالإدخال=True,
            تلميح="أدخل الرمز",
        )).strip()
        try:
            await العميل.sign_in(الهاتف, الرمز)
            break
        except errors.PhoneCodeInvalidError:
            print(f"{احمر}رمز التحقق خاطئ، حاول مرة أخرى.{اعادة}")
        except errors.PhoneCodeExpiredError:
            print(f"{اصفر}انتهت صلاحية الرمز، جاري إرسال رمز جديد.{اعادة}")
            await العميل.send_code_request(الهاتف)
        except errors.SessionPasswordNeededError:
            while True:
                كلمة_المرور = str(await طلب_إدخال_واجهة(
                    "كلمة مرور التحقق بخطوتين:",
                    يسمح_بالإدخال=True,
                    تلميح="كلمة المرور",
                ))
                try:
                    await العميل.sign_in(password=كلمة_المرور)
                    break
                except errors.PasswordHashInvalidError:
                    print(f"{احمر}كلمة المرور خاطئة، حاول مرة أخرى.{اعادة}")
            break

    بيانات_الحساب["هاتف"] = الهاتف
    بيانات_الحساب["جلسة"] = العميل.session.save()
    await حفظ_الحسابات(جميع_الحسابات)
    print(f"{اخضر}تم حفظ الحساب بنجاح.{اعادة}")
    return True


async def ابلاغ_مرة_واحدة(العميل, الوجهة, المعرفات, المسار, نص_السبب, الذاكرة, السؤال, التسمية):
    خيار, ملاحظة, خطوة = b"", "", 0
    for _ in range(8):
        if حدث_الإيقاف.is_set():
            return False
        الاستجابة = await العميل(functions.messages.ReportRequest(
            peer=الوجهة, id=المعرفات, option=خيار, message=ملاحظة
        ))
        if isinstance(الاستجابة, types.ReportResultReported):
            return True
        if isinstance(الاستجابة, types.ReportResultAddComment):
            خيار = الاستجابة.option
            ملاحظة = نص_السبب
            if not ملاحظة and not getattr(الاستجابة, "optional", False):
                ملاحظة = ملاحظة_افتراضية
        elif isinstance(الاستجابة, types.ReportResultChooseOption):
            مختار = None
            if خطوة < len(الذاكرة):
                مختار = next((خ for خ in الاستجابة.options if خ.text == الذاكرة[خطوة]), None)
            elif خطوة < len(المسار):
                مختار = مطابقة_الخيار(الاستجابة.options, المسار[خطوة])
            if مختار is None and السؤال and not حدث_الإيقاف.is_set():
                async with قفل_الإدخال_والإخراج:
                    رقم = await طلب_إدخال_واجهة(
                        f"[{التسمية}] {الاستجابة.title}",
                        الخيارات=[خ.text for خ in الاستجابة.options],
                    )
                مختار = الاستجابة.options[رقم - 1]
            if مختار is None:
                return False
            if خطوة >= len(الذاكرة):
                الذاكرة.append(مختار.text)
            خيار = مختار.option
            خطوة += 1
        else:
            return False
    return False


async def تنفيذ_بلاغات_الحساب(العميل, التسمية, المجموعات, المسار, نص_السبب, العدد, الاحصائيات):
    الاحصائيات[التسمية] = {"ناجح": 0, "فاشل": 0}
    try:
        if any(م["خاص"] for م in المجموعات.values()):
            try:
                await العميل.get_dialogs()  # يملأ ذاكرة الكيانات للمحادثات الخاصة
            except Exception:
                pass

        for المحادثة, مجموعة in المجموعات.items():
            if حدث_الإيقاف.is_set():
                break
            if مجموعة.get("خاص"):
                async with قفل_الإدخال_والإخراج:
                    print(f"\n{اصفر}[{التسمية}] تحذير: هذه الوجهة قناة أو مجموعة خاصة ({المحادثة}).{اعادة}")
            try:
                الوجهة = await العميل.get_input_entity(المحادثة)
            except Exception as خطأ:
                async with قفل_الإدخال_والإخراج:
                    print(f"\n{احمر}[{التسمية}] تعذر فتح {المحادثة}: {خطأ}{اعادة}")
                الاحصائيات[التسمية]["فاشل"] += العدد
                await عرض_الحالة(الاحصائيات)
                continue

            الذاكرة = []   # يتم تخزين اختيارات القائمة لكل محادثة
            for محاولة in range(العدد):
                if حدث_الإيقاف.is_set():
                    break
                النتيجة = False
                while not حدث_الإيقاف.is_set():
                    try:
                        النتيجة = await ابلاغ_مرة_واحدة(
                            العميل, الوجهة, مجموعة["معرفات"], المسار, نص_السبب, الذاكرة, السؤال=(محاولة == 0), التسمية=التسمية
                        )
                        break
                    except errors.FloodWaitError as خطأ_انتظار:
                        for _ in range(خطأ_انتظار.seconds + 1):
                            if حدث_الإيقاف.is_set():
                                break
                            await asyncio.sleep(1)
                    except Exception:
                        النتيجة = False
                        break
                if حدث_الإيقاف.is_set():
                    break
                if النتيجة:
                    الاحصائيات[التسمية]["ناجح"] += 1
                else:
                    الاحصائيات[التسمية]["فاشل"] += 1
                await عرض_الحالة(الاحصائيات)
                for _ in range(int(فاصل_زمني * 10)):
                    if حدث_الإيقاف.is_set():
                        break
                    await asyncio.sleep(0.1)
    finally:
        await العميل.disconnect()


async def تشغيل_المحرك_المتزامن(الحسابات, نص_الروابط, المسار, نص_السبب, العدد):
    حدث_الإيقاف.clear()
    تشغيل_مراقب_الإيقاف()
    طباعة_الترحيب()

    الجلسات = []
    for فهرس, بيانات_الحساب in enumerate(الحسابات, 1):
        print(f"\n{سماوي}{عريض}=== مصادقة الحساب #{فهرس} ==={اعادة}")
        العميل = TelegramClient(
            StringSession(بيانات_الحساب.get("جلسة", "")),
            بيانات_الحساب["معرف_api"],
            بيانات_الحساب["مفتاح_api"],
            lang_code="ar",
            system_lang_code="ar",
        )
        try:
            نجح_الدخول = await تسجيل_الدخول(العميل, بيانات_الحساب, الحسابات)
        except Exception as خطأ:
            print(f"{احمر}فشل تسجيل الدخول للحساب #{فهرس}: {خطأ}{اعادة}")
            نجح_الدخول = False

        if نجح_الدخول:
            التسمية = بيانات_الحساب.get("هاتف") or f"حساب #{فهرس}"
            الجلسات.append((التسمية, العميل))
        else:
            await العميل.disconnect()

    if not الجلسات:
        print(f"{احمر}لا توجد حسابات مصادق عليها متاحة.{اعادة}")
        return

    المجموعات = قراءة_الروابط_من_نص(نص_الروابط)
    if not المجموعات:
        print(f"{احمر}لا توجد روابط صالحة للتنفيذ.{اعادة}")
        for _, العميل in الجلسات:
            await العميل.disconnect()
        return

    print(f"\n{اخضر}{عريض}جاري بدء جميع الحسابات في الوقت نفسه... (اضغط SS للإيقاف){اعادة}\n")
    الاحصائيات = {}
    المهام = [
        asyncio.create_task(
            تنفيذ_بلاغات_الحساب(العميل, التسمية, المجموعات, المسار, نص_السبب, العدد, الاحصائيات)
        )
        for التسمية, العميل in الجلسات
    ]
    await asyncio.gather(*المهام)

    اجمالي_الناجح = sum(بيانات["ناجح"] for بيانات in الاحصائيات.values())
    اجمالي_الفاشل = sum(بيانات["فاشل"] for بيانات in الاحصائيات.values())
    حالة_التوقف = f" {اصفر}(تم الإيقاف بواسطة المستخدم){اعادة}" if حدث_الإيقاف.is_set() else ""
    print(f"\n\n{ارجواني}{عريض}================ الملخص{حالة_التوقف}{ارجواني}{عريض} ================{اعادة}")
    print(f"{اخضر}ناجح: {اجمالي_الناجح}{اعادة}   {احمر}فاشل: {اجمالي_الفاشل}{اعادة}")


class تطبيقي(App):
    def build(self):
        Window.clearcolor = (0.07, 0.07, 0.1, 1)
        self.title = "Mo.dark Telethon v2.0"
        self._loop = asyncio.new_event_loop()
        threading.Thread(target=self._تشغيل_حلقة_asyncio, daemon=True).start()

        الجذر = BoxLayout(orientation="vertical", padding=10, spacing=8)
        الجذر.add_widget(Label(text="MO.DARK تيليثون v2.0", size_hint_y=None, height=40))

        صف_الحسابات = BoxLayout(size_hint_y=None, height=44, spacing=6)
        self.حقل_api_id = TextInput(hint_text="API ID", input_filter="int", multiline=False)
        self.حقل_api_hash = TextInput(hint_text="API Hash", multiline=False)
        self.حقل_هاتف = TextInput(hint_text="رقم الهاتف (+964...)", multiline=False)
        صف_الحسابات.add_widget(self.حقل_api_id)
        صف_الحسابات.add_widget(self.حقل_api_hash)
        صف_الحسابات.add_widget(self.حقل_هاتف)
        الجذر.add_widget(صف_الحسابات)

        زر_إضافة = Button(text="إضافة / حفظ حساب", size_hint_y=None, height=42)
        زر_إضافة.bind(on_release=self.إضافة_حساب)
        الجذر.add_widget(زر_إضافة)

        self.حقل_الروابط = TextInput(
            hint_text="الصق روابط الرسائل (رابط في كل سطر)",
            size_hint_y=None,
            height=110,
        )
        الجذر.add_widget(self.حقل_الروابط)

        صف_العدد = BoxLayout(size_hint_y=None, height=42, spacing=6)
        self.حقل_العدد = TextInput(
            text="1",
            hint_text=f"العدد (1-{اقصى_بلاغات})",
            input_filter="int",
            multiline=False,
        )
        زر_مخالفة = Button(text="اختيار المخالفة")
        زر_مخالفة.bind(on_release=self.فتح_اختيار_المخالفة)
        صف_العدد.add_widget(self.حقل_العدد)
        صف_العدد.add_widget(زر_مخالفة)
        الجذر.add_widget(صف_العدد)

        self.تسمية_المخالفة = Label(text="المخالفة المحددة: لم يتم الاختيار بعد", size_hint_y=None, height=32)
        الجذر.add_widget(self.تسمية_المخالفة)

        صف_التحكم = BoxLayout(size_hint_y=None, height=46, spacing=8)
        زر_بدء = Button(text="بدء الإرسال المتزامن")
        زر_بدء.bind(on_release=self.بدء_الإرسال)
        زر_إيقاف = Button(text="إيقاف (SS)")
        زر_إيقاف.bind(on_release=lambda _: حدث_الإيقاف.set())
        صف_التحكم.add_widget(زر_بدء)
        صف_التحكم.add_widget(زر_إيقاف)
        الجذر.add_widget(صف_التحكم)

        self.تسمية_الحالة = Label(text="الحالة: جاهز", size_hint_y=None, height=34)
        الجذر.add_widget(self.تسمية_الحالة)

        self.حقل_السجل = TextInput(readonly=True, multiline=True)
        الجذر.add_widget(self.حقل_السجل)

        self._مسار_المخالفة = []
        self._نص_السبب = ""
        self.الحسابات = تحميل_الحسابات_من_ملف()
        self.إلحاق_سجل(f"تم تحميل {len(self.الحسابات)} حساب محفوظ.")
        return الجذر

    def _تشغيل_حلقة_asyncio(self):
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()

    def إلحاق_سجل(self, نص):
        نص_نظيف = re.sub(r"\x1b\[[0-9;]*m", "", str(نص))
        Clock.schedule_once(lambda _, t=نص_نظيف: self._تحديث_نص_السجل(t), 0)

    def _تحديث_نص_السجل(self, نص):
        self.حقل_السجل.text = (self.حقل_السجل.text + "\n" + نص).strip()

    def تحديث_الإحصائيات(self, نص):
        self.تسمية_الحالة.text = f"الحالة: {نص}"

    def إضافة_حساب(self, _):
        معرف_نص = self.حقل_api_id.text.strip()
        مفتاح = self.حقل_api_hash.text.strip()
        هاتف = self.حقل_هاتف.text.strip()
        if not معرف_نص.isdigit() or not مفتاح:
            Popup(title="تنبيه", content=Label(text="أدخل API ID و API Hash بشكل صحيح."), size_hint=(0.8, 0.3)).open()
            return
        self.الحسابات.append({
            "معرف_api": int(معرف_نص),
            "مفتاح_api": مفتاح,
            "هاتف": هاتف,
            "جلسة": "",
        })
        حفظ_الحسابات_مباشر(self.الحسابات)
        self.حقل_api_id.text = ""
        self.حقل_api_hash.text = ""
        self.حقل_هاتف.text = ""
        self.إلحاق_سجل(f"تم حفظ حساب جديد ({هاتف or 'بدون رقم'}). الإجمالي: {len(self.الحسابات)}")

    def فتح_اختيار_المخالفة(self, _):
        asyncio.run_coroutine_threadsafe(self._مهمة_اختيار_المخالفة(), self._loop)

    async def _مهمة_اختيار_المخالفة(self):
        المسار, نص_السبب = await اختيار_المخالفة()
        self._مسار_المخالفة = المسار
        self._نص_السبب = نص_السبب
        نص_عرض = " -> ".join(المسار) if المسار else "لم يتم الاختيار"
        Clock.schedule_once(lambda _: setattr(self.تسمية_المخالفة, "text", f"المخالفة: {نص_عرض}"), 0)

    def بدء_الإرسال(self, _):
        if not self.الحسابات:
            Popup(title="تنبيه", content=Label(text="أضف حساباً واحداً على الأقل أولاً."), size_hint=(0.8, 0.3)).open()
            return
        العدد_الخام = self.حقل_العدد.text.strip()
        العدد = int(العدد_الخام) if العدد_الخام.isdigit() else 1
        العدد = max(1, min(العدد, اقصى_بلاغات))
        نص_الروابط = self.حقل_الروابط.text
        المسار = list(self._مسار_المخالفة)
        نص_السبب = self._نص_السبب
        الحسابات = list(self.الحسابات)

        asyncio.run_coroutine_threadsafe(
            تشغيل_المحرك_المتزامن(الحسابات, نص_الروابط, المسار, نص_السبب, العدد),
            self._loop,
        )


if __name__ == "__main__":
    تطبيقي().run()
