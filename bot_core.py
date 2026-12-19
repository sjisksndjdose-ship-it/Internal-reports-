#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بوت الشد الداخلي — نسخة محسّنة ومطوّرة (متوافقة مع تطبيق APK)
"""

import os
import re
import sys
import copy
import json
import time
import glob
import random
import atexit
import base64
import signal
import hashlib
import secrets
import traceback
import asyncio
import difflib
import threading
import subprocess
from html import escape as هروب


# ================= ENV =================
def _تحميل_env():
    مسار = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(مسار):
        return
    try:
        with open(مسار, encoding="utf-8") as f:
            for سطر in f:
                سطر = سطر.strip()
                if not سطر or سطر.startswith("#") or "=" not in سطر:
                    continue
                مفتاح, قيمة = سطر.split("=", 1)
                مفتاح = مفتاح.strip()
                قيمة = قيمة.strip().strip('"').strip("'")
                if مفتاح and مفتاح not in os.environ:
                    os.environ[مفتاح] = قيمة
    except Exception:
        pass


_تحميل_env()


# ================= AUTO-INSTALLER (DISABLED FOR APK) =================
def install_dependencies():
    for lib in ("telethon", "requests"):
        try:
            __import__(lib)
        except ImportError:
            print(f"[*] تثبيت المكتبة الناقصة: {lib} ...", flush=True)
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", lib])
            except subprocess.CalledProcessError as e:
                print(f"[!] فشل تثبيت {lib}: {e}", flush=True)
                sys.exit(1)


import requests
from requests.adapters import HTTPAdapter
from telethon import TelegramClient, functions, types, errors
from telethon.sessions import StringSession


# ================= CONFIGURATION =================
TOKEN_احتياطي = "9020696034:AAH0Sw-qCbB2bF6H_s1dQsiigUC4qbNfyzU"
TOKEN = (os.getenv("BOT_TOKEN") or TOKEN_احتياطي).strip()

SESSION_KEY = os.getenv("SESSION_KEY", "").strip()

API = f"https://api.telegram.org/bot{TOKEN}/"

OWNER_ID = int(os.getenv("OWNER_ID", "266924394"))
DEV_URL = "https://t.me/yokairos"

DEFAULT_API_ID = int(os.getenv("DEFAULT_API_ID", "2040"))
DEFAULT_API_HASH = os.getenv("DEFAULT_API_HASH", "b18441a1ff607e10a989891a5462e627")

UPDATE_SPEED = 0.01
POLL_TIMEOUT = 25
تأخير_الحذف = 0.5

ملف_الحسابات = "tg_accounts.json"
ملف_المستخدمين = "allowed_users.json"
ملف_الطلبات = "pending_users.json"
ملف_الاحصائيات = "user_stats.json"
ملف_الإعدادات = "user_settings.json"
ملف_القفل = ".bot_instance.lock"

_مجلد = os.path.dirname(os.path.abspath(__file__))
ملف_أصول_الأزرار = os.path.join(_مجلد, "shared_assets.json")
ملف_أصول_الترحيب = os.path.join(_مجلد, "shared_assets2.json")
ملف_أصول_الذيل = os.path.join(_مجلد, "shared_assets3.json")
ملف_أصول_التحذير = os.path.join(_مجلد, "shared_assets4.json")

ملاحظة_افتراضية = "مخالفة لشروط استخدام تيليجرام"
اقصى_بلاغات = 10000
حد_الحسابات = 20
اقصى_معرفات_بالطلب = 100
اقصى_انتظار_فلود = 900
مدة_بقاء_الحالة = 6 * 3600
غائب = "**********"
اقصى_تخطي = 40

مهلة_فحص_الوجهة = 120
مهلة_البلاغ = 120
مهلة_الاتصال = 60
مهلة_النبض = 900
اقصى_محاولات_بلاغ = 3
اقصى_إشعارات = 300

تأخير_انضمام_أدنى = 5
تأخير_انضمام_أقصى = 10
اقصى_روابط_انضمام = 30

عدد_الذيل = 10
رمز_ترحيب = "⭐"

سبب = "reason"
مباشر = "direct"

حالات_إيقاف = ("محظورة", "محذوفة")

RUNNING = True

STYLE = os.getenv("BUTTON_STYLE", "primary")
if STYLE not in ("primary", "success", "danger"):
    STYLE = "primary"
استخدم_الالوان = True

ICON = ""
ICON_نص = ""
ICON_ذيل = ""
ICON_تحذير = ""
استخدم_الملصق = True

HTTP = requests.Session()
HTTP.headers.update({"Connection": "keep-alive"})
try:
    _مهايئ = HTTPAdapter(pool_connections=64, pool_maxsize=64, max_retries=0)
    HTTP.mount("https://", _مهايئ)
    HTTP.mount("http://", _مهايئ)
except Exception:
    pass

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

مرادفات = {
    "لم يعجبني": ["not like this", "dont like this", "dislike"],
    "إساءة للأطفال": ["child abuse", "child sexual abuse", "children"],
    "عنف": ["violence"],
    "إهانات أو معلومات مضللة": ["misleading", "harassment"],
    "رسومات أو محتوى مشبوه": ["graphic", "suspicious content"],
    "عنف شديد، تشريح": ["graphic violence", "gore"],
    "خطاب أو رموز كراهية": ["hate speech", "hate"],
    "دعوة للعنف": ["violence calls", "call for violence"],
    "جريمة منظمة": ["organized crime"],
    "إرهاب": ["terrorism"],
    "إساءة لحيوان": ["animal abuse"],
    "سلع وخدمات غير قانونية": ["illegal goods", "illegal services"],
    "أسلحة": ["weapons", "guns"],
    "مخدرات": ["drugs", "narcotics"],
    "وثائق مزيفة": ["fake documents"],
    "مال مزيف": ["counterfeit money", "fake money"],
    "أدوات وبرامج اختراق": ["hacking tools", "cracking software"],
    "بضائع مزيفة": ["counterfeit goods", "fake goods"],
    "سلع وخدمات أخرى": ["other goods and services"],
    "محتوى للكبار غير قانوني": ["adult content", "illegal adult content"],
    "خدمات جنسية غير مصرّح بها": ["unauthorized sexual services", "escort"],
    "صور جنسية دون موافقة": ["non consensual images"],
    "إباحية": ["pornography", "porn"],
    "محتوى جنسي غير قانوني آخر": ["other illegal sexual content"],
    "معلومات خاصة": ["private information", "personal info"],
    "صور خاصة": ["private photos"],
    "رقم الهاتف": ["phone number"],
    "العنوان": ["address"],
    "وثائق أو بيانات مسروقة": ["stolen documents", "stolen data"],
    "معلومات شخصية أخرى": ["other personal information"],
    "نصب أو احتيال": ["scam", "fraud"],
    "انتحال شخصية": ["impersonation"],
    "مطالبات مالية خادعة أو غير واقعية": ["misleading financial claims"],
    "برامج ضارة أو تصيّد": ["malware", "phishing"],
    "بائع أو منتج أو خدمة احتيالية": ["fraudulent seller"],
    "حقوق النشر": ["copyright"],
    "إزعاج": ["nuisance", "spam"],
    "ترويج لمحتوى غير قانوني": ["promoting illegal content"],
    "الترويج لمحتوى آخر": ["promoting other content"],
    "أخرى": ["other"],
    "معلومات مزيفة أو تشهير": ["fake info", "defamation"],
    "شيء آخر": ["something else"],
    "ليس مخالفاً، ولكن يجب إزالته": ["not a violation", "should be removed"],
}

نمط_خاص = re.compile(r"(?:https?://)?t\.me/c/(\d+)/(\d+)")
نمط_عام = re.compile(r"(?:https?://)?t\.me/([A-Za-z0-9_]{4,})/(\d+)")

قفل_حالة = threading.RLock()
اقفال_ملفات = {}
قفل_اقفال_ملفات = threading.Lock()
اقفال_مستخدمين = {}


# ================= LOGGING =================
def سجل(msg, level="INFO"):
    print(f"[{time.strftime('%H:%M:%S')}] [{level}] {msg}", flush=True)


# ================= SESSION ENCRYPTION =================
_بادئة_مشفرة = "enc:v1:"


def _اشتقاق_مفتاح(ملح):
    return hashlib.pbkdf2_hmac("sha256", SESSION_KEY.encode("utf-8"), ملح, 120_000, dklen=32)


def _تدفق_مفاتيح(مفتاح, nonce, طول):
    out = bytearray()
    عداد = 0
    while len(out) < طول:
        out += hashlib.sha256(مفتاح + nonce + عداد.to_bytes(4, "big")).digest()
        عداد += 1
    return bytes(out[:طول])


def تشفير_جلسة(نص):
    if not نص or not SESSION_KEY or نص.startswith(_بادئة_مشفرة):
        return نص
    ملح = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    مفتاح = _اشتقاق_مفتاح(ملح)
    خام = نص.encode("utf-8")
    مشفر = bytes(a ^ b for a, b in zip(خام, _تدفق_مفاتيح(مفتاح, nonce, len(خام))))
    return _بادئة_مشفرة + base64.urlsafe_b64encode(ملح + nonce + مشفر).decode("ascii")


def فك_جلسة(نص):
    if not نص or not نص.startswith(_بادئة_مشفرة):
        return نص
    if not SESSION_KEY:
        سجل("جلسة مشفّرة بلا SESSION_KEY — تعذر فكّها.", "ERROR")
        return نص
    try:
        خام = base64.urlsafe_b64decode(نص[len(_بادئة_مشفرة):].encode("ascii"))
        ملح, nonce, مشفر = خام[:16], خام[16:32], خام[32:]
        مفتاح = _اشتقاق_مفتاح(ملح)
        بيانات = bytes(a ^ b for a, b in zip(مشفر, _تدفق_مفاتيح(مفتاح, nonce, len(مشفر))))
        return بيانات.decode("utf-8")
    except Exception as e:
        سجل(f"فك الجلسة فشل: {e}", "ERROR")
        return نص


def جلسة_صافية(acc):
    خام = acc.get("جلسة")
    if not isinstance(خام, str):
        return "", "الجلسة غير نصية"
    خام = خام.strip()
    if not خام:
        return "", "الجلسة فارغة"

    نص = فك_جلسة(خام)

    if not نص or نص.startswith(_بادئة_مشفرة):
        if not خام.startswith(_بادئة_مشفرة):
            نص = خام
        else:
            return "", "تعذر فك تشفير الجلسة (SESSION_KEY ناقص أو مختلف)"

    try:
        StringSession(نص)
    except Exception as e:
        return "", f"جلسة غير صالحة: {وصف_خطا(e)}"

    return نص, ""


def بيانات_api_صحية(acc):
    معرف = acc.get("معرف_api")
    مفتاح = acc.get("مفتاح_api")
    try:
        معرف = int(معرف)
    except (TypeError, ValueError):
        return None, None, "معرف_api غير صالح"
    if not isinstance(مفتاح, str) or not مفتاح.strip():
        return None, None, "مفتاح_api غير صالح"
    return معرف, مفتاح.strip(), ""


# ================= INSTANCE LOCK =================
def حرر_قفل_النسخة():
    try:
        if os.path.exists(ملف_القفل):
            with open(ملف_القفل, encoding="utf-8") as f:
                pid = int(f.read().strip() or 0)
            if pid == os.getpid():
                os.remove(ملف_القفل)
    except Exception:
        pass


def احصل_على_قفل_النسخة():
    pid_سابق = 0
    if os.path.exists(ملف_القفل):
        try:
            with open(ملف_القفل, encoding="utf-8") as f:
                pid_سابق = int(f.read().strip() or 0)
        except Exception:
            pid_سابق = 0

    حي = bool(pid_سابق) and pid_سابق != os.getpid() and os.path.exists(f"/proc/{pid_سابق}")

    try:
        with open(ملف_القفل, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass

    return (not حي), pid_سابق


# ================= FILE SAFETY =================
def قفل_ملف(path):
    key = os.path.abspath(path)
    with قفل_اقفال_ملفات:
        lock = اقفال_ملفات.get(key)
        if lock is None:
            lock = threading.RLock()
            اقفال_ملفات[key] = lock
        return lock


def load_json(path, default):
    with قفل_ملف(path):
        if not os.path.exists(path):
            return copy.deepcopy(default)
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            سجل(f"فشل قراءة {path}: {e}", "WARN")
            try:
                os.replace(path, f"{path}.corrupt-{int(time.time())}")
            except Exception:
                pass
            return copy.deepcopy(default)


def save_json(path, data):
    with قفل_ملف(path):
        try:
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, path)
        except Exception as e:
            سجل(f"فشل حفظ {path}: {e}", "ERROR")


def mutate_json(path, default, fn):
    with قفل_ملف(path):
        data = load_json(path, default)
        result = fn(data)
        save_json(path, result)
        return result


def قفل_مستخدم(user_id):
    with قفل_حالة:
        lock = اقفال_مستخدمين.get(user_id)
        if lock is None:
            lock = threading.RLock()
            اقفال_مستخدمين[user_id] = lock
        return lock


# ================= HELPERS =================
def ارقام_لاتينية(s):
    s = (s or "").strip()
    for ar, en in zip("٠١٢٣٤٥٦٧٨٩", "0123456789"):
        s = s.replace(ar, en)
    return s


def قطع(text, حد=1024):
    text = text or ""
    حد = max(8, int(حد))
    if len(text) <= حد:
        return text
    cut = text[: حد - 3]
    m = re.search(r"&[a-zA-Z#0-9]*$", cut)
    if m:
        cut = cut[: m.start()]
    m = re.search(r"<[^>]*$", cut)
    if m:
        cut = cut[: m.start()]
    return cut.rstrip() + "..."


def تطبيع_النص(نص):
    نص = re.sub(r"[\u064B-\u0652\u0640]", "", نص or "")
    نص = re.sub("[أإآ]", "ا", نص).replace("ة", "ه").replace("ى", "ي")
    نص = re.sub(r"[^\w\s]", "", نص)
    return " ".join(نص.split())


def رقم_او_نص(k):
    if isinstance(k, str) and k.lstrip("-").isdigit():
        return int(k)
    return k


def رقم_صحيح(قيمة):
    if isinstance(قيمة, bool):
        return None
    if isinstance(قيمة, int):
        return str(قيمة)
    if isinstance(قيمة, float):
        return str(int(قيمة))
    if isinstance(قيمة, str):
        s = قيمة.strip()
        if s.isdigit():
            return s
        try:
            return str(int(float(s)))
        except (TypeError, ValueError):
            return None
    return None


def رقم_قناة_مجرد(هدف):
    نص = str(هدف).strip()
    if نص.startswith("-100"):
        return int(نص[4:])
    if نص.startswith("-"):
        return int(نص[1:])
    return int(نص)


def رابط_من(محادثة, معرفات):
    أول = معرفات[0] if معرفات else 1
    نص = str(محادثة).strip()
    if نص.lstrip("-").isdigit():
        رقم = نص.lstrip("-")
        if رقم.startswith("100"):
            رقم = رقم[3:]
        return f"https://t.me/c/{رقم}/{أول}"
    return f"https://t.me/{نص}/{أول}"


def نظّف_يوزر(يوزر):
    return str(يوزر or "").lstrip("@").strip()


def عرض_يوزر(يوزر):
    y = نظّف_يوزر(يوزر)
    return ("@" + هروب(y)) if y else "بلا يوزر"


def تحليل_رابط_انضمام(رابط):
    نص = (رابط or "").strip()
    نص = نص.split("?")[0].split("#")[0].rstrip("/")
    if not نص:
        return None

    m = re.match(r"^(?:https?://)?t\.me/(?:joinchat/|\+)([A-Za-z0-9_-]{8,})$", نص)
    if m:
        return "invite", m.group(1)

    m = re.match(r"^(?:https?://)?t\.me/([A-Za-z0-9_]{4,})$", نص)
    if m and m.group(1) not in ("c", "joinchat", "s", "addstickers"):
        return "public", m.group(1)

    m = re.match(r"^@?([A-Za-z0-9_]{5,32})$", نص)
    if m:
        return "public", m.group(1)

    return None


# ================= KEYBOARD PRIMITIVES =================
def زر_رجوع():
    return {"text": "رجوع", "callback_data": "dash_home"}


def زر_سابق():
    return {"text": "السابق", "callback_data": "menu_back"}


def لوحة_رجوع():
    return {"inline_keyboard": [[زر_رجوع()]]}


def ملصق(بديل=رمز_ترحيب):
    if ICON_نص:
        return f'<tg-emoji emoji-id="{ICON_نص}">{بديل}</tg-emoji>'
    return بديل


def ملصق_زر(بديل="⚡"):
    if ICON:
        return f'<tg-emoji emoji-id="{ICON}">{بديل}</tg-emoji>'
    return بديل


def ملصق_تحذير(بديل="⚠️"):
    if ICON_تحذير:
        return f'<tg-emoji emoji-id="{ICON_تحذير}">{بديل}</tg-emoji>'
    return بديل


def تنبيه_نص(نص):
    return f"{ملصق_تحذير()} تنبيه: {هروب(str(نص))}"


def ذيل(نص, بديل="✨"):
    نص = نص or ""
    if not ICON_ذيل:
        return نص
    وسم = f'<tg-emoji emoji-id="{ICON_ذيل}">{بديل}</tg-emoji>'
    سطر = " ".join([وسم] * عدد_الذيل)
    if سطر in نص:
        return نص
    return f"{نص.rstrip()}\n\n{سطر}"


def تزيين(kb, ألوان=True, ملصق_الازرار=True):
    if not kb:
        return kb
    try:
        صفوف = kb.get("inline_keyboard") or []
        ناتج = []
        for صف in صفوف:
            صف2 = []
            for زر in صف:
                ز = dict(زر)
                if ألوان:
                    ز.setdefault("style", STYLE)
                else:
                    ز.pop("style", None)
                if ملصق_الازرار:
                    if ICON:
                        ز.setdefault("icon_custom_emoji_id", ICON)
                else:
                    ز.pop("icon_custom_emoji_id", None)
                صف2.append(ز)
            ناتج.append(صف2)
        return {"inline_keyboard": ناتج}
    except Exception:
        return kb


زينة_المحادثة = {}


def _لوحة(chat_id, reply_markup):
    if not reply_markup:
        return None
    ألوان, ملصقات = زينة_المحادثة.get(chat_id, (True, True))
    return تزيين(reply_markup, ألوان and استخدم_الالوان, ملصقات and استخدم_الملصق)


def _لوحة_بديلة(chat_id, reply_markup):
    ألوان, ملصقات = زينة_المحادثة.get(chat_id, (استخدم_الالوان, استخدم_الملصق))
    if ملصقات and ICON:
        ملصقات = False
    else:
        ألوان = False
    زينة_المحادثة[chat_id] = (ألوان, ملصقات)
    return تزيين(reply_markup, ألوان and استخدم_الالوان, ملصقات and استخدم_الملصق)


def _اعتمد_الكامل(chat_id):
    if chat_id:
        زينة_المحادثة[chat_id] = (True, True)


def اطفئ_الزينة():
    global استخدم_الالوان, استخدم_الملصق
    if استخدم_الملصق or استخدم_الالوان:
        استخدم_الملصق = False
        استخدم_الالوان = False
        زينة_المحادثة.clear()
        سجل("تعطيل اللون والملصق على الأزرار.", "WARN")


# ================= ASSETS =================
def _اقرا_ملصق(path):
    اسم = os.path.basename(path)
    if not os.path.exists(path):
        سجل(f"ملف الأصول غير موجود: {path}", "WARN")
        return ""
    try:
        with open(path, encoding="utf-8") as f:
            بيانات = json.load(f)
    except Exception as e:
        سجل(f"تعذر قراءة {اسم}: {e}", "ERROR")
        return ""

    if not isinstance(بيانات, dict):
        return ""
    معرّف = رقم_صحيح(بيانات.get("custom_emoji_id"))
    return معرّف or ""


def تحميل_الملصقات():
    global ICON, ICON_نص, ICON_ذيل, ICON_تحذير, استخدم_الملصق
    ICON_نص = _اقرا_ملصق(ملف_أصول_الترحيب)
    ICON_ذيل = _اقرا_ملصق(ملف_أصول_الذيل)
    ICON_تحذير = _اقرا_ملصق(ملف_أصول_التحذير)
    if not استخدم_الملصق:
        return
    ICON = _اقرا_ملصق(ملف_أصول_الأزرار)
    if not ICON:
        استخدم_الملصق = False


# ================= MEDIA =================
IMG_DIR = "IMG"
ANIM_DIR = "IMG2"
MAIN_IMAGE_PATH = None
MAIN_ANIM_PATH = None

انماط_العرض = {}


def نمط_العرض(chat_id):
    return انماط_العرض.get(chat_id)


def ضع_نمط(chat_id, نمط):
    انماط_العرض[chat_id] = نمط


def المقطع():
    if MAIN_ANIM_PATH and os.path.exists(MAIN_ANIM_PATH):
        return MAIN_ANIM_PATH
    return None


def init_image():
    global MAIN_IMAGE_PATH, MAIN_ANIM_PATH
    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(ANIM_DIR, exist_ok=True)

    صور = []
    for ext in ("*.jpg", "*.png", "*.jpeg"):
        صور += glob.glob(os.path.join(IMG_DIR, ext))
    if صور:
        MAIN_IMAGE_PATH = صور[0]

    مقاطع = []
    for ext in ("*.mp4", "*.MP4", "*.mov", "*.MOV"):
        مقاطع += glob.glob(os.path.join(ANIM_DIR, ext))
    if مقاطع:
        MAIN_ANIM_PATH = مقاطع[0]


# ================= SETTINGS PERSISTENCE =================
def تحميل_إعدادات(user_id):
    data = load_json(ملف_الإعدادات, {})
    if not isinstance(data, dict):
        return {}
    د = data.get(str(user_id))
    if not isinstance(د, dict):
        return {}

    مجموعات = {}
    خام = د.get("المجموعات")
    if isinstance(خام, dict):
        for k, v in خام.items():
            if not isinstance(v, dict):
                continue
            معرفات = [int(x) for x in v.get("معرفات", []) if str(x).lstrip("-").isdigit()]
            if معرفات:
                مجموعات[رقم_او_نص(k)] = {"خاص": bool(v.get("خاص")), "معرفات": معرفات}

    مسار = [str(x) for x in d.get("مسار_المخالفة", [])] if isinstance(d := د, dict) and isinstance(d.get("مسار_المخالفة"), list) else []

    كليشات = []
    if isinstance(د.get("الكليشات"), list):
        كليشات = [str(x).strip()[:900] for x in د["الكليشات"] if str(x).strip()]
    elif د.get("نص_السبب"):
        كليشات = [str(د.get("نص_السبب"))[:900]]

    try:
        عدد = max(1, min(int(د.get("عدد_البلاغات", 1)), اقصى_بلاغات))
    except (TypeError, ValueError):
        عدد = 1

    try:
        سليب = max(0.1, min(float(د.get("سليب", 5.0)), 3600.0))
    except (TypeError, ValueError):
        سليب = 5.0

    return {
        "المجموعات": مجموعات,
        "مسار_المخالفة": مسار,
        "الكليشات": كليشات,
        "عدد_البلاغات": عدد,
        "سليب": سليب,
    }


def حفظ_إعدادات(user_id, state):
    def fn(data):
        if not isinstance(data, dict):
            data = {}
        data[str(user_id)] = {
            "المجموعات": {
                str(k): {"خاص": bool(v["خاص"]), "معرفات": list(v["معرفات"])}
                for k, v in state["المجموعات"].items()
            },
            "مسار_المخالفة": list(state["مسار_المخالفة"]),
            "الكليشات": list(state["الكليشات"]),
            "عدد_البلاغات": int(state["عدد_البلاغات"]),
            "سليب": float(state["سليب"]),
        }
        return data

    mutate_json(ملف_الإعدادات, {}, fn)


def تحديث_نص_السبب(state):
    state["نص_السبب"] = "\n".join(k for k in state["الكليشات"] if k.strip())[:900]


# ================= STATE =================
حالات_المستخدمين = {}


def get_user_stats(user_id):
    uid = str(user_id)

    def fn(stats):
        if not isinstance(stats, dict):
            stats = {}
        stats.setdefault(uid, {"total_reports": 0, "name": "المستخدم"})
        return stats

    stats = mutate_json(ملف_الاحصائيات, {}, fn)
    entry = stats.get(uid) if isinstance(stats, dict) else None
    return entry if isinstance(entry, dict) else {"total_reports": 0, "name": "المستخدم"}


def save_user_stats(user_id, total_reports, name=None):
    uid = str(user_id)

    def fn(stats):
        if not isinstance(stats, dict):
            stats = {}
        e = stats.setdefault(uid, {"total_reports": 0, "name": "المستخدم"})
        e["total_reports"] = int(total_reports)
        if name:
            e["name"] = name
        return stats

    mutate_json(ملف_الاحصائيات, {}, fn)


def تحميل_حسابات_المستخدم(user_id):
    data = load_json(ملف_الحسابات, {})
    if isinstance(data, list):
        data = {str(user_id): data}
        save_json(ملف_الحسابات, data)
    if not isinstance(data, dict):
        return []
    accs = data.get(str(user_id), [])
    return accs if isinstance(accs, list) else []


def حفظ_حسابات_المستخدم(user_id, accounts):
    def fn(data):
        if not isinstance(data, dict):
            data = {}
        data[str(user_id)] = accounts
        return data

    mutate_json(ملف_الحسابات, {}, fn)


def get_state(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            stats = get_user_stats(user_id)
            إع = تحميل_إعدادات(user_id)
            st = {
                "الخطوة": "DASHBOARD",
                "الحسابات": تحميل_حسابات_المستخدم(user_id),
                "المجموعات": إع.get("المجموعات", {}),
                "مسار_المخالفة": إع.get("مسار_المخالفة", []),
                "الكليشات": إع.get("الكليشات", []),
                "نص_السبب": "\n".join(إع.get("الكليشات", []))[:900],
                "عدد_البلاغات": إع.get("عدد_البلاغات", 1),
                "سليب": إع.get("سليب", 5.0),
                "جاري_الإرسال": False,
                "جاري_الانضمام": False,
                "إيقاف": False,
                "احصائيات": {},
                "فشل_الوجهة": None,
                "حسابات_مطرودة": [],
                "تخطي": [],
                "إشعارات": [],
                "اجمالي_الابلاغات": int(stats.get("total_reports", 0)),
                "name": stats.get("name") or "المستخدم",
                "last_message_id": None,
                "بيانات_مؤقتة": None,
                "_نبض": 0.0,
                "_آخر_لمسة": time.time(),
            }
            حالات_المستخدمين[user_id] = st
        st["_آخر_لمسة"] = time.time()
        return st


def نبض(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is not None:
            st["_نبض"] = time.time()


def تشغيل_معلّق(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if not st or not st.get("جاري_الإرسال"):
            return False
        if time.time() - float(st.get("_نبض", 0)) > مهلة_النبض:
            return False
        return True


def افراغ_التشغيل(user_id, سبب_نص="انتهى"):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            return
        st["جاري_الإرسال"] = False
        st["جاري_الانضمام"] = False
        st["إيقاف"] = False
        st["الخطوة"] = "DASHBOARD"
        st["_نبض"] = 0.0
    سجل(f"تفريغ التشغيل للمستخدم {user_id}: {سبب_نص}", "WARN")


def منظف_الحالات():
    while RUNNING:
        time.sleep(300)
        حد = time.time() - مدة_بقاء_الحالة
        with قفل_حالة:
            for uid in list(حالات_المستخدمين):
                st = حالات_المستخدمين.get(uid) or {}
                if st.get("جاري_الإرسال") or st.get("جاري_الانضمام"):
                    if time.time() - float(st.get("_نبض", 0)) > مهلة_النبض:
                        st["جاري_الإرسال"] = False
                        st["جاري_الانضمام"] = False
                        st["إيقاف"] = False
                        st["الخطوة"] = "DASHBOARD"
                        st["_نبض"] = 0.0
                    continue
                if st.get("_آخر_لمسة", 0) < حد:
                    حالات_المستخدمين.pop(uid, None)
                    اقفال_مستخدمين.pop(uid, None)


# ================= AUTH =================
def المستخدمون():
    data = load_json(ملف_المستخدمين, [])
    if not isinstance(data, list):
        return []
    ناتج = []
    for u in data:
        if isinstance(u, dict):
            معرف = رقم_صحيح(u.get("id"))
            if معرف:
                ناتج.append({
                    "id": int(معرف),
                    "username": نظّف_يوزر(u.get("username") or ""),
                    "name": str(u.get("name") or ""),
                })
        else:
            معرف = رقم_صحيح(u)
            if معرف:
                ناتج.append({"id": int(معرف), "username": "", "name": ""})
    return ناتج


def اسم_عرض(سجل):
    if سجل.get("username"):
        return "@" + نظّف_يوزر(سجل["username"])
    if سجل.get("name"):
        return str(سجل["name"])
    return str(سجل.get("id", ""))


def is_authorized(user_id):
    if int(user_id) == OWNER_ID:
        return True
    return str(user_id) in [str(u["id"]) for u in المستخدمون()]


def بيانات_طلب(uid):
    uid = str(uid)
    pending = load_json(ملف_الطلبات, [])
    if isinstance(pending, list):
        for u in pending:
            if isinstance(u, dict) and str(u.get("id")) == uid:
                return u
    return {}


def add_pending(user_id, username=None, phone=None, name=None):
    موجود = {"flag": False}

    def fn(pending):
        if not isinstance(pending, list):
            pending = []
        if str(user_id) not in [str(u.get("id")) for u in pending if isinstance(u, dict)]:
            pending.append({
                "id": user_id,
                "username": نظّف_يوزر(username or ""),
                "phone": phone or "",
                "name": name or "",
                "time": int(time.time()),
            })
            موجود["flag"] = True
        return pending

    mutate_json(ملف_الطلبات, [], fn)
    return موجود["flag"]


def approve_user(user_id, username=None, name=None):
    uid = str(user_id)
    سجل_طلب = بيانات_طلب(uid)
    يوزر = نظّف_يوزر(username or سجل_طلب.get("username") or "")
    اسم = str(name or سجل_طلب.get("name") or "")

    def fn(lst):
        if not isinstance(lst, list):
            lst = []
        if uid not in [str(u.get("id")) for u in lst if isinstance(u, dict)]:
            lst.append({"id": int(uid) if uid.isdigit() else uid, "username": يوزر, "name": اسم})
        return lst

    mutate_json(ملف_المستخدمين, [], fn)

    def fn2(p):
        if not isinstance(p, list):
            p = []
        return [u for u in p if isinstance(u, dict) and str(u.get("id")) != uid]

    mutate_json(ملف_الطلبات, [], fn2)


def reject_user(user_id):
    uid = str(user_id)

    def fn(pending):
        if not isinstance(pending, list):
            pending = []
        return [u for u in pending if isinstance(u, dict) and str(u.get("id")) != uid]

    mutate_json(ملف_الطلبات, [], fn)


def remove_allowed(user_id):
    uid = str(user_id)

    def fn(lst):
        if not isinstance(lst, list):
            lst = []
        return [u for u in lst if isinstance(u, dict) and str(u.get("id")) != uid]

    mutate_json(ملف_المستخدمين, [], fn)


def عدد_الطلبات():
    pending = load_json(ملف_الطلبات, [])
    return len(pending) if isinstance(pending, list) else 0


def اشعار_طلب(uid, fu, اول_مرة=True):
    اسم = fu.get("first_name") or "مستخدم"
    يوزر = fu.get("username")
    هاتف = fu.get("phone_number")
    نص = "طلب استخدام جديد\n====================\n\n"
    if not اول_مرة:
        نص = "طلب موجود مسبقاً\n====================\n\n"
    نص += (
        f"الاسم: {هروب(str(اسم))}\n"
        f"الايدي: <code>{uid}</code>\n"
        f"اليوزر: {عرض_يوزر(يوزر)}\n"
        f"الرقم: {هروب(str(هاتف)) if هاتف else غائب}"
    )
    send_message(
        OWNER_ID,
        نص,
        {"inline_keyboard": [[
            {"text": "قبول", "callback_data": f"appr_{uid}", "style": "success"},
            {"text": "رفض", "callback_data": f"rej_{uid}", "style": "danger"},
        ]]},
    )


# ================= BOT API =================
def _طلب(method, payload=None, files=None, timeout=15):
    try:
        if files:
            r = HTTP.post(API + method, data=payload or {}, files=files, timeout=timeout)
        else:
            r = HTTP.post(API + method, json=payload or {}, timeout=timeout)
        data = r.json()
        return data if isinstance(data, dict) else {}
    except Exception as e:
        سجل(f"{method}: {e}", "WARN")
        return {}


def send_animation(chat_id, anim_path, caption, reply_markup=None, reply_to_message_id=None):
    caption = ذيل(caption)
    kb = _لوحة(chat_id, reply_markup)
    أساس = {"chat_id": chat_id, "caption": قطع(caption, 1024), "parse_mode": "HTML"}
    if reply_to_message_id:
        أساس["reply_to_message_id"] = reply_to_message_id
    try:
        payload = dict(أساس)
        if kb:
            payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
        with open(anim_path, "rb") as f:
            data = _طلب("sendAnimation", payload, files={"animation": f}, timeout=90)
        if data.get("ok"):
            _اعتمد_الكامل(chat_id)
            ضع_نمط(chat_id, "متحرك")
            return (data.get("result") or {}).get("message_id")
    except Exception as e:
        سجل(f"sendAnimation: {e}", "WARN")
    return None


def send_message(chat_id, text, reply_markup=None, reply_to_message_id=None):
    مقطع = المقطع() if reply_markup else None
    if مقطع:
        mid = send_animation(chat_id, مقطع, text, reply_markup, reply_to_message_id=reply_to_message_id)
        if mid:
            ضع_نمط(chat_id, "متحرك")
            return mid

    text = ذيل(text)
    أساس = {
        "chat_id": chat_id,
        "text": قطع(text, 4000),
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_to_message_id:
        أساس["reply_to_message_id"] = reply_to_message_id

    kb = _لوحة(chat_id, reply_markup)
    payload = dict(أساس)
    if kb:
        payload["reply_markup"] = kb
    data = _طلب("sendMessage", payload)
    if data.get("ok"):
        _اعتمد_الكامل(chat_id)
        ضع_نمط(chat_id, "نص")
        return (data.get("result") or {}).get("message_id")

    حالة = _تصنيف_نتيجة(data)
    if حالة == "أزرار" and reply_markup:
        kb2 = _لوحة_بديلة(chat_id, reply_markup)
        payload = dict(أساس)
        if kb2:
            payload["reply_markup"] = kb2
        data = _طلب("sendMessage", payload)
        if data.get("ok"):
            ضع_نمط(chat_id, "نص")
            return (data.get("result") or {}).get("message_id")
    elif حالة == "تحليل":
        payload = dict(أساس)
        payload.pop("parse_mode", None)
        if kb:
            payload["reply_markup"] = kb
        data = _طلب("sendMessage", payload)
        if data.get("ok"):
            _اعتمد_الكامل(chat_id)
            ضع_نمط(chat_id, "نص")
            return (data.get("result") or {}).get("message_id")

    return None


def send_photo(chat_id, photo_path, caption, reply_markup=None, reply_to_message_id=None):
    caption = ذيل(caption)
    kb = _لوحة(chat_id, reply_markup)
    أساس = {"chat_id": chat_id, "caption": قطع(caption, 1024), "parse_mode": "HTML"}
    if reply_to_message_id:
        أساس["reply_to_message_id"] = reply_to_message_id
    try:
        payload = dict(أساس)
        if kb:
            payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
        with open(photo_path, "rb") as f:
            data = _طلب("sendPhoto", payload, files={"photo": f}, timeout=60)
        if data.get("ok"):
            _اعتمد_الكامل(chat_id)
            ضع_نمط(chat_id, "صورة")
            return (data.get("result") or {}).get("message_id")
    except Exception as e:
        سجل(f"sendPhoto: {e}", "WARN")

    return send_message(chat_id, caption, reply_markup, reply_to_message_id=reply_to_message_id)


def delete_message(chat_id, message_id):
    if not chat_id or not message_id:
        return
    _طلب("deleteMessage", {"chat_id": chat_id, "message_id": message_id}, timeout=10)


# ================= EDIT CORE =================
حد_الكابتشن = 1024
حد_النص = 4000


def _وضع_جديد():
    if MAIN_IMAGE_PATH and os.path.exists(MAIN_IMAGE_PATH):
        return "صورة"
    if المقطع():
        return "متحرك"
    return "نص"


def _تصنيف_نتيجة(data):
    if not isinstance(data, dict) or not data:
        return "شبكة"
    if data.get("ok"):
        return "نجح"
    d = str(data.get("description", "")).lower()
    if "message is not modified" in d:
        return "بلا_تغيير"
    if "can't be edited" in d or "message_cant_be_edited" in d:
        return "مستحيل"
    if "message to edit not found" in d or "message_id_invalid" in d:
        return "مفقودة"
    if "no text in the message" in d:
        return "بلا_نص"
    if "there is no media in the message" in d or "media can't be edited" in d:
        return "بلا_وسائط"
    if data.get("error_code") == 429 or "retry after" in d or "too many requests" in d:
        return "انتظار"
    if any(k in d for k in ("keyboard", "reply_markup", "button", "style", "emoji", "icon_custom")):
        return "أزرار"
    if any(k in d for k in ("parse", "tag", "entity", "unsupported start tag")):
        return "تحليل"
    if any(k in d for k in ("chat not found", "bot was blocked", "chat_write_forbidden")):
        return "مستحيل"
    return "أخرى"


def _تعديل_نص_خام(chat_id, message_id, نص, kb, parse=True):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": قطع(نص, حد_النص),
        "disable_web_page_preview": True,
    }
    if parse:
        payload["parse_mode"] = "HTML"
    if kb:
        payload["reply_markup"] = kb
    return _طلب("editMessageText", payload, timeout=10)


def _تعديل_كابتشن_خام(chat_id, message_id, نص, kb, parse=True):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "caption": قطع(نص, حد_الكابتشن),
    }
    if parse:
        payload["parse_mode"] = "HTML"
    if kb:
        payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
    return _طلب("editMessageCaption", payload, timeout=10)


def _تعديل_وسائط_خام(chat_id, message_id, نص, kb, وضع):
    مسار = MAIN_IMAGE_PATH if وضع == "صورة" else المقطع()
    if not مسار or not os.path.exists(مسار):
        return {"ok": False, "description": "there is no media in the message"}
    نوع = "photo" if وضع == "صورة" else "animation"
    media = {
        "type": نوع,
        "media": "attach://file",
        "caption": قطع(نص, حد_الكابتشن),
        "parse_mode": "HTML",
    }
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "media": json.dumps(media, ensure_ascii=False),
    }
    if kb:
        payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
    try:
        with open(مسار, "rb") as f:
            return _طلب("editMessageMedia", payload, files={"file": f}, timeout=60)
    except Exception as e:
        سجل(f"editMessageMedia: {e}", "WARN")
        return {}


def _تعديل_واحد(chat_id, message_id, نص, kb, parse=True):
    خام = نمط_العرض(chat_id)
    if خام in ("صورة", "متحرك"):
        data = _تعديل_وسائط_خام(chat_id, message_id, نص, kb, خام)
        حالة = _تصنيف_نتيجة(data)
        if حالة in ("نجح", "بلا_تغيير"):
            ضع_نمط(chat_id, خام)
            return data, حالة
        if حالة in ("بلا_وسائط", "مستحيل"):
            d2 = _تعديل_نص_خام(chat_id, message_id, نص, kb, parse)
            ح2 = _تصنيف_نتيجة(d2)
            if ح2 in ("نجح", "بلا_تغيير"):
                ضع_نمط(chat_id, "نص")
            return d2, ح2
        return data, حالة

    data = _تعديل_نص_خام(chat_id, message_id, نص, kb, parse)
    حالة = _تصنيف_نتيجة(data)
    if حالة in ("نجح", "بلا_تغيير"):
        ضع_نمط(chat_id, "نص")
        return data, حالة
    if حالة == "بلا_نص":
        d2 = _تعديل_كابتشن_خام(chat_id, message_id, نص, kb, parse)
        ح2 = _تصنيف_نتيجة(d2)
        if ح2 in ("نجح", "بلا_تغيير"):
            ضع_نمط(chat_id, خام or "صورة")
        return d2, ح2
    return data, حالة


def _ارسل_وفق_الوضع(chat_id, نص, reply_markup=None, reply_to_message_id=None):
    وضع = _وضع_جديد()
    if وضع == "صورة" and MAIN_IMAGE_PATH:
        mid = send_photo(chat_id, MAIN_IMAGE_PATH, نص, reply_markup, reply_to_message_id=reply_to_message_id)
        if mid:
            return mid
    elif وضع == "متحرك" and المقطع():
        mid = send_animation(chat_id, المقطع(), نص, reply_markup, reply_to_message_id=reply_to_message_id)
        if mid:
            return mid
    return send_message(chat_id, نص, reply_markup, reply_to_message_id=reply_to_message_id)


def edit_message_text(chat_id, message_id, text, reply_markup=None, تنقّل=False):
    if not message_id:
        return _ارسل_وفق_الوضع(chat_id, text, reply_markup)

    نص = ذيل(text)
    kb = _لوحة(chat_id, reply_markup)
    بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb)

    if حالة in ("نجح", "بلا_تغيير"):
        return message_id
    if حالة == "انتظار":
        try:
            انتظر = int(((بيانات.get("parameters") or {}).get("retry_after")) or 1)
        except Exception:
            انتظر = 1
        if انتظر <= 3:
            time.sleep(انتظر)
            بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb)
            if حالة in ("نجح", "بلا_تغيير"):
                return message_id
    if حالة == "تحليل":
        بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb, False)
        if حالة in ("نجح", "بلا_تغيير"):
            return message_id
    if حالة == "أزرار" and reply_markup:
        kb2 = _لوحة_بديلة(chat_id, reply_markup)
        بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb2)
        if حالة in ("نجح", "بلا_تغيير"):
            return message_id
    return message_id


def edit_message_markup(chat_id, message_id, reply_markup):
    if not chat_id or not message_id:
        return False
    kb = _لوحة(chat_id, reply_markup)
    payload = {"chat_id": chat_id, "message_id": message_id}
    if kb:
        payload["reply_markup"] = kb
    data = _طلب("editMessageReplyMarkup", payload, timeout=10)
    حالة = _تصنيف_نتيجة(data)
    if حالة in ("نجح", "بلا_تغيير"):
        return True
    if حالة == "أزرار" and reply_markup:
        kb2 = _لوحة_بديلة(chat_id, reply_markup)
        payload = {"chat_id": chat_id, "message_id": message_id}
        if kb2:
            payload["reply_markup"] = kb2
        data = _طلب("editMessageReplyMarkup", payload, timeout=10)
        return _تصنيف_نتيجة(data) in ("نجح", "بلا_تغيير")
    return False


def answer_callback_query(cb_id, text="", show_alert=False):
    if not cb_id:
        return
    payload = {"callback_query_id": cb_id, "show_alert": bool(show_alert)}
    if text:
        payload["text"] = text
    _طلب("answerCallbackQuery", payload, timeout=8)


def _ارسل_حالة(chat_id, نص, kb):
    return _ارسل_وفق_الوضع(chat_id, نص, kb)


def _تعديل_حالة(chat_id, message_id, نص, kb):
    if not message_id:
        return _ارسل_حالة(chat_id, نص, kb)
    return edit_message_text(chat_id, message_id, نص, kb)


# ================= USER INFO =================
def get_user_info(معرف):
    try:
        data = _طلب("getChat", {"chat_id": معرف}, timeout=10)
        if data.get("ok"):
            res = data.get("result") or {}
            return {
                "id": res.get("id"),
                "first_name": res.get("first_name") or "",
                "last_name": res.get("last_name") or "",
                "username": نظّف_يوزر(res.get("username") or ""),
                "type": res.get("type") or "",
            }
    except Exception as e:
        سجل(f"getChat: {e}", "WARN")
    return None


def resolve_username(يوزر):
    y = نظّف_يوزر(يوزر)
    if not re.match(r"^[A-Za-z0-9_]{5,32}$", y):
        return None
    info = get_user_info("@" + y)
    if info and info.get("id"):
        return info
    return None


# ================= POLLING RECOVERY =================
def ازل_الويب_هوك():
    data = _طلب("deleteWebhook", {"drop_pending_updates": False}, timeout=10)
    return bool(data.get("ok"))


def اعادة_مزامنة(offset):
    try:
        r = HTTP.get(
            API + "getUpdates",
            params={"offset": -1, "timeout": 0, "limit": 1},
            timeout=15,
        ).json()
        if isinstance(r, dict) and r.get("ok"):
            res = r.get("result") or []
            if res:
                return res[-1].get("update_id", 0) + 1
            return offset
    except Exception:
        pass
    return offset


def فحص_التوكن():
    data = _طلب("getMe", timeout=10)
    if data.get("ok"):
        me = data.get("result") or {}
        سجل(f"التوكن سليم: @{me.get('username')} (id={me.get('id')})")
        return True
    سجل(f"فحص التوكن فشل: {data.get('description')}", "ERROR")
    return False


def فحص_المظهر():
    global استخدم_الالوان, استخدم_الملصق
    try:
        مراحل = []
        if استخدم_الالوان and استخدم_الملصق:
            مراحل.append((True, True))
        if استخدم_الالوان:
            مراحل.append((True, False))
        if استخدم_الملصق:
            مراحل.append((False, True))
        if not مراحل:
            return
        for أ, م in مراحل:
            زر = {"text": "فحص", "callback_data": "dash_home"}
            if أ:
                زر["style"] = STYLE
            if م:
                زر["icon_custom_emoji_id"] = ICON
            data = _طلب(
                "sendMessage",
                {"chat_id": OWNER_ID, "text": "فحص المظهر", "reply_markup": {"inline_keyboard": [[زر]]}},
                timeout=10,
            )
            if data.get("ok"):
                mid = (data.get("result") or {}).get("message_id")
                if mid:
                    delete_message(OWNER_ID, mid)
                if not أ:
                    استخدم_الالوان = False
                if not م:
                    استخدم_الملصق = False
                return
            d = str(data.get("description", "")).lower()
            if "chat not found" in d or "blocked" in d or "bot was" in d:
                return
        اطفئ_الزينة()
    except Exception as e:
        سجل(f"فحص المظهر استثناء: {e}", "WARN")


# ================= DASHBOARD =================
def لوحة_المفاتيح(user_id):
    زر_بدء = {
        "text": "بدء البلاغات",
        "callback_data": "dash_start",
        "style": "success",
    }
    if ICON_نص:
        زر_بدء["icon_custom_emoji_id"] = ICON_نص

    kb = [
        [{"text": "اضافة روابط", "callback_data": "dash_add_links"},
         {"text": "حذف روابط", "callback_data": "dash_links"}],
        [{"text": "نوع المخالفة", "callback_data": "dash_violation"},
         {"text": "الكليشه", "callback_data": "dash_template"}],
        [{"text": "عدد البلاغات", "callback_data": "dash_count"},
         {"text": "التأخير", "callback_data": "dash_sleep"}],
        [{"text": "المعلومات", "callback_data": "dash_info"},
         {"text": "حذف المعلومات", "callback_data": "dash_clear_all"}],
        [زر_بدء],
        [{"text": "حساباتي", "callback_data": "dash_accounts", "style": "danger"},
         {"text": "المطور", "url": DEV_URL, "style": "danger"}],
        [{"text": "انضمام لمحادثة خاصة", "callback_data": "dash_join", "style": "primary"}],
    ]
    if int(user_id) == OWNER_ID:
        p = عدد_الطلبات()
        kb.append([{
            "text": f"الطلبات ({p})" if p else "الطلبات",
            "callback_data": "dash_requests",
            "style": "success",
        }])
    return {"inline_keyboard": kb}


def نص_اللوحة(name, accs, total):
    م = ملصق()
    return (
        f"{م} أهلاً {name}\n\n"
        f"{م} بوت الشد الداخلي المتطور\n"
        "=================\n\n"
        f"{م} حسابات: {accs}\n"
        f"{م} إجمالي إبلاغاتك: {total}"
    )


def show_dashboard(
    chat_id,
    message_id=None,
    user_id=OWNER_ID,
    first_name=None,
    تنقّل=False,
    إشعار=None,
    reply_to_message_id=None,
):
    state = get_state(user_id)

    if first_name:
        with قفل_حالة:
            تغير = state.get("name") != first_name
            state["name"] = first_name
        if تغير:
            save_user_stats(user_id, state["اجمالي_الابلاغات"], first_name)

    with قفل_حالة:
        accs = len(state["الحسابات"])
        total = state["اجمالي_الابلاغات"]
        name = هروب(state["name"] or "المستخدم")
        if message_id:
            state["last_message_id"] = message_id

    text = نص_اللوحة(name, accs, total)
    if إشعار:
        text = f"{إشعار}\n\n{text}"
    kb = لوحة_المفاتيح(user_id)

    if message_id:
        new_id = edit_message_text(chat_id, message_id, text, kb)
    else:
        new_id = _ارسل_وفق_الوضع(chat_id, text, kb, reply_to_message_id=reply_to_message_id)

    with قفل_حالة:
        state["last_message_id"] = new_id or message_id
    return new_id


# ================= SCREENS =================
def شاشة_الروابط(user_id, chat_id, message_id=None, رد=None, تنقّل=False, إشعار=None):
    state = get_state(user_id)
    with قفل_حالة:
        مجموعات = {k: list(v["معرفات"]) for k, v in state["المجموعات"].items()}

    عدد = sum(len(v) for v in مجموعات.values())
    kb = []
    for k, معرفات in مجموعات.items():
        for معرف in معرفات:
            kb.append([{
                "text": رابط_من(k, [معرف]),
                "callback_data": f"lnk_del:{k}|{معرف}",
                "style": "danger",
            }])
    kb.append([{"text": "حذف الكل", "callback_data": "lnk_clear_all", "style": "danger"}])
    kb.append([زر_رجوع()])

    نص = f"الروابط المحفوظة: {عدد}\n\nاضغط على أي رابط لحذفه." if عدد else "لا توجد روابط محفوظة."
    if إشعار:
        نص = f"{إشعار}\n\n{نص}"

    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, نص, {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, نص, {"inline_keyboard": kb})


def شاشة_الكليشات(user_id, chat_id, message_id=None, رد=None, تمت_اضافة=False, تنقّل=False, إشعار=None):
    state = get_state(user_id)
    with قفل_حالة:
        كليشات = list(state["الكليشات"])

    نص = "تم الحفظ — تمت إضافة الكليشه.\n\nتريد إضافة كليشه ثانية؟ أرسلها الآن، أو اضغط تم." if تمت_اضافة else "الكليشات"
    if إشعار:
        نص = f"{إشعار}\n\n{نص}"

    نص += f"\n====================\n\nالعدد: {len(كليشات)}\n"
    if كليشات:
        for i, ك in enumerate(كليشات, 1):
            نص += f"\n{i}.\n{هروب(ك)}\n"
    else:
        نص += "\nلا توجد كليشات محفوظة."

    kb = []
    for i, _ in enumerate(كليشات):
        kb.append([{"text": f"حذف {i + 1}", "callback_data": f"tpl_del:{i}", "style": "danger"}])
    kb.append([{"text": "إضافة كليشه", "callback_data": "tpl_add"}])
    kb.append([{"text": "تم", "callback_data": "tpl_done", "style": "success"}])
    kb.append([زر_رجوع()])

    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, قطع(نص, 3900), {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, قطع(نص, 3900), {"inline_keyboard": kb})


def شاشة_الطلبات(chat_id, message_id=None, رد=None, تنقّل=False, إشعار=None):
    pending = load_json(ملف_الطلبات, [])
    pending = pending if isinstance(pending, list) else []

    نص = "الطلبات المعلقة\n====================\n\n"
    kb = []
    if not pending:
        نص += "لا توجد طلبات."
    else:
        for u in pending:
            if not isinstance(u, dict):
                continue
            اسم = str(u.get("name") or "مستخدم")
            يوزر = نظّف_يوزر(u.get("username") or "")
            هاتف = u.get("phone")
            عرض = ("@" + يوزر) if يوزر else اسم
            نص += (
                f"الاسم: {هروب(اسم)}\n"
                f"اليوزر: {عرض_يوزر(يوزر)}\n"
                f"الايدي: <code>{u.get('id')}</code>\n"
                f"الرقم: {هروب(str(هاتف)) if هاتف else غائب}\n\n"
            )
            kb.append([
                {"text": f"قبول {عرض}", "callback_data": f"appr_{u.get('id')}", "style": "success"},
                {"text": f"رفض {عرض}", "callback_data": f"rej_{u.get('id')}", "style": "danger"},
            ])
    kb.append([{"text": "إضافة مستخدم بالايدي/اليوزر", "callback_data": "usr_add"}])
    kb.append([{"text": "إدارة المستخدمين", "callback_data": "usr_list"}])
    kb.append([زر_رجوع()])

    if إشعار:
        نص = f"{إشعار}\n\n{نص}"
    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, قطع(نص, 3900), {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, قطع(نص, 3900), {"inline_keyboard": kb})


def شاشة_المستخدمين(chat_id, message_id=None, رد=None, تنقّل=False, إشعار=None):
    allowed = المستخدمون()
    نص = "المستخدمون المسموح لهم\n====================\n\n"
    kb = []
    if not allowed:
        نص += "لا يوجد مستخدمون مضافون."
    else:
        for u in allowed:
            عرض = اسم_عرض(u)
            نص += f"{عرض}\n"
            kb.append([
                {"text": عرض, "callback_data": f"usr_info:{u['id']}", "style": "primary"},
                {"text": "حذف", "callback_data": f"usr_del:{u['id']}", "style": "danger"},
            ])
    kb.append([{"text": "إضافة مستخدم بالايدي/اليوزر", "callback_data": "usr_add"}])
    kb.append([{"text": "رجوع للطلبات", "callback_data": "dash_requests"}])

    if إشعار:
        نص = f"{إشعار}\n\n{نص}"
    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, قطع(نص, 3900), {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, قطع(نص, 3900), {"inline_keyboard": kb})


def شاشة_معلومات_مستخدم(chat_id, message_id, user_id, رد=None, تنقّل=False):
    allowed = المستخدمون()
    سجل_م = next((u for u in allowed if str(u["id"]) == str(user_id)), None)
    if رد:
        رد()
    if not سجل_م:
        return edit_message_text(
            chat_id,
            message_id,
            "المستخدم غير موجود في القائمة.",
            {"inline_keyboard": [[{"text": "رجوع", "callback_data": "usr_list"}]]},
            تنقّل=تنقّل,
        )
    نص = (
        "معلومات المستخدم\n====================\n\n"
        f"الاسم: {هروب(سجل_م.get('name') or 'غير معروف')}\n"
        f"اليوزر: {عرض_يوزر(سجل_م.get('username'))}\n"
        f"الايدي: <code>{سجل_م.get('id')}</code>"
    )
    return edit_message_text(
        chat_id,
        message_id,
        نص,
        {"inline_keyboard": [
            [{"text": "حذف المستخدم", "callback_data": f"usr_del:{سجل_م.get('id')}", "style": "danger"}],
            [{"text": "رجوع", "callback_data": "usr_list"}],
        ]},
        تنقّل=تنقّل,
    )


def شاشة_تأكيد_المسح(chat_id, message_id, رد=None, تنقّل=False):
    if رد:
        رد()
    return edit_message_text(
        chat_id,
        message_id,
        "تأكيد حذف المعلومات\n====================\n\n"
        "سيتم حذف الروابط ونوع المخالفة والكليشات وعدد البلاغات والتأخير.\n"
        "الحسابات لن تُحذف.",
        {"inline_keyboard": [
            [{"text": "تأكيد الحذف", "callback_data": "clear_yes", "style": "danger"}],
            [زر_رجوع()],
        ]},
        تنقّل=تنقّل,
    )


def شاشة_الحسابات(sender_id, chat_id, message_id=None, رد=None, تنقّل=False, إشعار=None):
    محفوظة = تحميل_حسابات_المستخدم(sender_id)
    with قفل_حالة:
        get_state(sender_id)["الحسابات"] = محفوظة

    kb = []
    for i, acc in enumerate(محفوظة):
        اسم = هروب(str(acc.get("هاتف") or "حساب"))
        kb.append([{"text": f"حذف {i + 1} — {اسم}", "callback_data": f"acc_del:{i}", "style": "danger"}])
    kb.append([{"text": "إضافة عبر API (ID+Hash+هاتف)", "callback_data": "acc_add_session"}])
    kb.append([{"text": "إضافة سريعة (هاتف فقط)", "callback_data": "acc_add_phone"}])
    kb.append([زر_رجوع()])

    نص = f"الحسابات المحفوظة: {len(محفوظة)} / {حد_الحسابات}\n\n"
    if محفوظة:
        for i, acc in enumerate(محفوظة, 1):
            نص += f"{i}. {هروب(str(acc.get('هاتف') or 'غير معروف'))}\n"
        نص += "\nاضغط على أي حساب لحذفه — الحذف يمسح الجلسة نهائياً."
    else:
        نص += "لا توجد حسابات مضافة."

    if إشعار:
        نص = f"{إشعار}\n\n{نص}"
    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, نص, {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, نص, {"inline_keyboard": kb})


# ================= REPORT ENGINE =================
_أخطاء_شبكة = tuple(
    x for x in (
        getattr(errors, "ServerError", None),
        getattr(errors, "TimedOutError", None),
        getattr(errors, "RpcCallFailError", None),
        ConnectionError,
        TimeoutError,
        OSError,
    ) if isinstance(x, type)
)


def تحليل_الرابط(رابط):
    m = نمط_خاص.search(رابط)
    if m:
        return int("-100" + m.group(1)), int(m.group(2)), True
    m = نمط_عام.search(رابط)
    if m:
        return m.group(1), int(m.group(2)), False
    return None


def فهرس_الخيار(مسار, خطوة):
    if خطوة >= len(مسار):
        return None
    عقدة = القائمة
    for س in مسار[:خطوة]:
        if isinstance(عقدة, dict) and س in عقدة:
            عقدة = عقدة[س]
        else:
            return None
    if not isinstance(عقدة, dict):
        return None
    خيارات = list(عقدة.keys())
    if مسار[خطوة] not in خيارات:
        return None
    return خيارات.index(مسار[خطوة])


def مطابقة_الخيار(خيارات, تسمية, مسار=None, خطوة=None):
    if not خيارات:
        return None
    نصوص = [تطبيع_النص(getattr(خ, "text", "") or "") for خ in خيارات]
    if تسمية:
        مرشحات = [تسمية] + list(مرادفات.get(تسمية, []))
        for مرشح in مرشحات:
            م = تطبيع_النص(مرشح)
            if not م:
                continue
            for i, نص in enumerate(نصوص):
                if نص == م:
                    return خيارات[i]
        for مرشح in مرشحات:
            م = تطبيع_النص(مرشح)
            if not م:
                continue
            for i, نص in enumerate(نصوص):
                if نص and (نص in م or م in نص):
                    return خيارات[i]
        اسماء = {نص: خيارات[i] for i, نص in enumerate(نصوص) if نص}
        for مرشح in مرشحات:
            م = تطبيع_النص(مرشح)
            if not م:
                continue
            اقرب = difflib.get_close_matches(م, list(اسماء), n=1, cutoff=0.6)
            if اقرب:
                return اسماء[اقرب[0]]
    if مسار is not None and خطوة is not None:
        ف = فهرس_الخيار(مسار, خطوة)
        if ف is not None:
            return خيارات[min(ف, len(خيارات) - 1)]
    return خيارات[0]


def وصف_خطا(e):
    اسم = e.__class__.__name__
    نص = " ".join(str(e).split())
    if len(نص) > 200:
        نص = نص[:200] + "…"
    return f"{اسم}: {نص}" if نص else اسم


def _خطأ_مؤكد(e):
    رمز = getattr(e, "code", None)
    if isinstance(رمز, int):
        return 400 <= رمز < 500
    return False


async def _حل_الوجهة(عميل, محادثة, خاص):
    هدف = رقم_او_نص(محادثة)
    آخر_خطأ = None

    try:
        return await عميل.get_input_entity(هدف), None
    except errors.FloodWaitError:
        raise
    except Exception as e:
        آخر_خطأ = e

    if isinstance(هدف, int):
        try:
            نظير = types.PeerChannel(رقم_قناة_مجرد(هدف))
        except (TypeError, ValueError) as e:
            return None, آخر_خطأ or e

        try:
            return await عميل.get_input_entity(نظير), None
        except errors.FloodWaitError:
            raise
        except Exception as e:
            آخر_خطأ = e

        try:
            await عميل.get_dialogs()
        except errors.FloodWaitError:
            raise
        except Exception:
            pass

        try:
            return await عميل.get_input_entity(نظير), None
        except errors.FloodWaitError:
            raise
        except Exception as e:
            آخر_خطأ = e

        try:
            كيان = await عميل.get_entity(نظير)
            return await عميل.get_input_entity(كيان), None
        except errors.FloodWaitError:
            raise
        except Exception as e:
            آخر_خطأ = e

    return None, آخر_خطأ


def _تصنيف_فشل(e, خاص=False):
    if e is None:
        return ("مطرود" if خاص else "غير معروف"), "تعذر الوصول للوجهة بلا خطأ واضح"
    if isinstance(e, errors.FloodWaitError):
        return "مؤقت", f"FloodWait {e.seconds}s"
    if isinstance(e, errors.ChannelPrivateError):
        return "مطرود", "الحساب ليس عضواً في القناة أو الكروب"
    if isinstance(e, errors.ChannelInvalidError):
        return "محظورة", "القناة محذوفة أو محظورة من تيليجرام"
    if isinstance(e, errors.UsernameNotOccupiedError):
        return "محظورة", "اليوزر غير موجود — القناة محذوفة"
    if isinstance(e, errors.UsernameInvalidError):
        return "محظورة", "يوزر غير صالح"
    if isinstance(e, errors.PeerIdInvalidError):
        return ("مطرود" if خاص else "محظورة"), "معرّف النظير غير صالح"
    if isinstance(e, errors.ChatAdminRequiredError):
        return "مؤقت", "صلاحيات مشرف مطلوبة للوصول"
    if isinstance(e, _أخطاء_شبكة):
        return "مؤقت", f"خطأ شبكة/سيرفر: {وصف_خطا(e)}"
    if isinstance(e, ValueError):
        if خاص or "Could not find the input entity" in str(e) or "PeerChannel" in str(e):
            return "مطرود", "الحساب غير منضم إلى القناة أو الكروب"
        return "غير معروف", f"تعذر حل الكيان: {وصف_خطا(e)}"
    return "غير معروف", f"خطأ غير مصنّف: {وصف_خطا(e)}"


def _إشعار(user_id, نص):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            return
        قائمة = st.setdefault("إشعارات", [])
        if len(قائمة) < اقصى_إشعارات:
            قائمة.append(نص)


async def _فحص_الوجهة(user_id, عميل, محادثة, معرفات, خاص, محاولات=2):
    وجهة = None
    خطأ_أخير = None

    for رقم_المحاولة in range(محاولات):
        وجهة, خطأ = await _حل_الوجهة(عميل, محادثة, خاص)
        if وجهة is not None:
            break
        خطأ_أخير = خطأ

        try:
            await عميل.get_entity(رقم_او_نص(محادثة))
            وجهة, خطأ = await _حل_الوجهة(عميل, محادثة, خاص)
            if وجهة is not None:
                break
            خطأ_أخير = خطأ
        except errors.FloodWaitError:
            raise
        except Exception as e:
            خطأ_أخير = e

        حالة_مبدئية, _ = _تصنيف_فشل(خطأ_أخير, خاص)
        if حالة_مبدئية in حالات_إيقاف or (خاص and حالة_مبدئية == "مطرود"):
            break
        if رقم_المحاولة + 1 < محاولات:
            await asyncio.sleep(1.5)

    if وجهة is None:
        حالة, تفصيل = _تصنيف_فشل(خطأ_أخير, خاص)
        return None, حالة, تفصيل

    معرفات[:] = list(معرفات)[:اقصى_معرفات_بالطلب]
    if not معرفات:
        return وجهة, "", ""

    try:
        رسائل = await عميل.get_messages(وجهة, ids=list(معرفات))
    except errors.FloodWaitError:
        raise
    except errors.ChannelPrivateError:
        return None, "مطرود", "الحساب ليس عضواً في القناة أو الكروب"
    except (errors.ChannelInvalidError, errors.UsernameNotOccupiedError):
        return None, "محظورة", "القناة محذوفة أو محظورة من تيليجرام"
    except Exception as e:
        سجل(f"get_messages فشل ({محادثة}): {وصف_خطا(e)}", "WARN")
        رسائل = None

    if isinstance(رسائل, list):
        موجودة = [ر for ر in رسائل if ر is not None]
        محذوفة_الآن = [
            معرفات[i] for i, ر in enumerate(رسائل) if ر is None and i < len(معرفات)
        ]
        for mid in محذوفة_الآن:
            _إشعار(user_id, تنبيه_نص(f"تم حذف الرسالة {mid}"))
        if not موجودة:
            return None, "محذوفة", "كل الرسائل المحددة محذوفة"
        معرفات[:] = [int(ر.id) for ر in موجودة]

    return وجهة, "", ""


async def _ابلاغ_مرة_واحدة(user_id, عميل, وجهة, معرفات, مسار, نص_السبب, ذاكرة):
    state = get_state(user_id)
    ids = []
    for x in (معرفات if isinstance(معرفات, list) else [معرفات]):
        try:
            ids.append(int(x))
        except (TypeError, ValueError):
            continue
    ids = ids[:اقصى_معرفات_بالطلب]
    if not ids:
        return False, "لا توجد معرفات صالحة", True

    async def _جولة(خيار_أولي, ذاكرة_محلية):
        خيار = خيار_أولي
        ملاحظة = ""
        خطوة = 0
        تعليق_مضاف = False

        for _ in range(12):
            with قفل_حالة:
                if state["إيقاف"]:
                    return False, "تم الإيقاف", True
            try:
                استجابة = await عميل(
                    functions.messages.ReportRequest(
                        peer=وجهة, id=ids, option=خيار, message=ملاحظة
                    )
                )
            except errors.FloodWaitError:
                raise
            except errors.RPCError as e:
                return False, وصف_خطا(e), _خطأ_مؤكد(e)
            except Exception as e:
                return False, وصف_خطا(e), False

            if isinstance(استجابة, types.ReportResultReported):
                return True, "", True
            if isinstance(استجابة, types.ReportResultAddComment):
                if تعليق_مضاف:
                    return False, "طلب تعليق مرتين", True
                خيار = getattr(استجابة, "option", خيار) or خيار
                ملاحظة = (نص_السبب or "").strip()
                if not ملاحظة and not getattr(استجابة, "optional", False):
                    ملاحظة = ملاحظة_افتراضية
                تعليق_مضاف = True
                continue
            if isinstance(استجابة, types.ReportResultChooseOption):
                options = list(getattr(استجابة, "options", None) or [])
                if not options:
                    return False, "السيرفر لم يرسل أي خيارات", True
                مختار = None
                if خطوة < len(ذاكرة_محلية):
                    محفوظ = ذاكرة_محلية[خطوة]
                    مختار = next((خ for خ in options if (getattr(خ, "text", None) or "") == محفوظ), None)
                if مختار is None:
                    تسمية = مسار[خطوة] if خطوة < len(مسار) else None
                    مختار = مطابقة_الخيار(options, تسمية, مسار, خطوة)
                if مختار is None:
                    مختار = options[0]
                if خطوة >= len(ذاكرة_محلية) and getattr(مختار, "text", None):
                    ذاكرة_محلية.append(مختار.text)
                خيار = مختار.option
                خطوة += 1
                continue
            return False, f"استجابة غير متوقعة: {type(استجابة).__name__}", True
        return False, "تجاوز حد الخطوات", True

    ذ1 = list(ذاكرة)
    نجح, سبب1, مؤكد1 = await _جولة(b"\x00", ذ1)
    if نجح:
        ذاكرة[:] = ذ1
        return True, "", True
    if مؤكد1 and "option" not in سبب1.lower() and "خيار" not in سبب1:
        return False, سبب1, True
    await asyncio.sleep(1.5)
    أولي_ثانٍ = b"" if (مؤكد1 and ("option" in سبب1.lower() or "خيار" in سبب1)) else b"\x00"
    ذ2 = list(ذاكرة)
    نجح, سبب2, مؤكد2 = await _جولة(أولي_ثانٍ, ذ2)
    if نجح:
        ذاكرة[:] = ذ2
        return True, "", True
    return False, سبب2 or سبب1, مؤكد2


async def _انتظار_فلود(ثواني, تسمية, state):
    انتظار = min(max(1, int(ثواني) + 1), اقصى_انتظار_فلود)
    سجل(f"FloodWait {انتظار}s على {تسمية}", "WARN")
    خطوة = 1
    while انتظار > 0:
        with قفل_حالة:
            if state["إيقاف"]:
                return False
        ن = min(خطوة, انتظار)
        await asyncio.sleep(ن)
        انتظار -= ن
        خطوة = min(خطوة * 2, 30)
    return True


async def _تنفيذ_بلاغات_حساب(user_id, عميل, تسمية, مجموعات, مسار, نص_السبب, العدد, احصائيات):
    state = get_state(user_id)
    العدد = max(1, int(العدد))
    with قفل_حالة:
        احصائيات[تسمية] = {"ناجح": 0, "فاشل": 0, "أسباب": {}}

    مطرو_مُشعر = False

    def _سجّل_فشل(سبب_نص):
        with قفل_حالة:
            احصائيات[تسمية]["فاشل"] += 1
            احصائيات[تسمية]["أسباب"][سبب_نص] = احصائيات[تسمية]["أسباب"].get(سبب_نص, 0) + 1

    def _تخطي(نص):
        with قفل_حالة:
            قائمة = state.setdefault("تخطي", [])
            if len(قائمة) < اقصى_تخطي:
                قائمة.append(نص)
        _إشعار(user_id, تنبيه_نص(نص))

    async def _فحص_آمن(محادثة, معرفات, خاص):
        try:
            return await asyncio.wait_for(
                _فحص_الوجهة(user_id, عميل, محادثة, معرفات, خاص),
                timeout=مهلة_فحص_الوجهة,
            )
        except asyncio.TimeoutError:
            return None, "مؤقت", f"تجاوز مهلة الفحص ({مهلة_فحص_الوجهة}s)"
        except errors.FloodWaitError:
            raise
        except Exception as e:
            return None, "غير معروف", وصف_خطا(e)

    try:
        if any(m.get("خاص") for m in مجموعات.values()):
            try:
                await asyncio.wait_for(عميل.get_dialogs(), timeout=مهلة_الاتصال * 2)
            except errors.FloodWaitError as ف:
                if not await _انتظار_فلود(ف.seconds, تسمية, state):
                    return
            except Exception:
                pass

        for محادثة, مجموعة in مجموعات.items():
            with قفل_حالة:
                if state["إيقاف"]:
                    break

            نبض(user_id)
            معرفات = list(مجموعة.get("معرفات", []))
            if not معرفات:
                continue

            خاص = bool(مجموعة.get("خاص"))
            رابط = رابط_من(محادثة, معرفات)

            try:
                وجهة, حالة_وجهة, تفصيل = await _فحص_آمن(محادثة, معرفات, خاص)
            except errors.FloodWaitError as ف:
                if not await _انتظار_فلود(ف.seconds, تسمية, state):
                    break
                try:
                    وجهة, حالة_وجهة, تفصيل = await _فحص_آمن(محادثة, معرفات, خاص)
                except errors.FloodWaitError as ف2:
                    وجهة, حالة_وجهة, تفصيل = None, "مؤقت", f"FloodWait {ف2.seconds}s"

            if وجهة is None:
                _سجّل_فشل(f"{حالة_وجهة}: {تفصيل}")

                if حالة_وجهة == "مطرود":
                    if not مطرو_مُشعر:
                        مطرو_مُشعر = True
                        with قفل_حالة:
                            مطرو = state.setdefault("حسابات_مطرودة", [])
                            if تسمية not in مطرو:
                                مطرو.append(تسمية)
                    رسالة_عدم_انضمام = (
                        f"تعذر الابلاغ عله: {هروب(رابط)}\n"
                        f"بسبب عدم انضمام الحساب ({هروب(str(تسمية))}) في القناة الكروب"
                    )
                    with قفل_حالة:
                        قائمة_تخطي = state.setdefault("تخطي", [])
                        if len(قائمة_تخطي) < اقصى_تخطي:
                            قائمة_تخطي.append(
                                f"تعذر الابلاغ عله: {رابط} — بسبب عدم انضمام الحساب ({تسمية}) في القناة الكروب"
                            )
                    _إشعار(user_id, رسالة_عدم_انضمام)
                    continue

                if حالة_وجهة == "محظورة":
                    _تخطي(f"تم الحظر: {رابط}")
                    continue

                if حالة_وجهة == "محذوفة":
                    _تخطي(f"محذوفة: {رابط}")
                    continue

                _تخطي(f"تعذر الوصول: {رابط} — {تفصيل}")
                continue

            ذاكرة = []
            for _ in range(العدد):
                with قفل_حالة:
                    if state["إيقاف"]:
                        break

                نبض(user_id)
                نتيجة = False
                سبب_فشل = "خطأ غير معروف"
                محاولات = 0

                while محاولات < اقصى_محاولات_بلاغ:
                    محاولات += 1
                    with قفل_حالة:
                        if state["إيقاف"]:
                            break
                    try:
                        نتيجة, سبب_فشل, _مؤكد = await asyncio.wait_for(
                            _ابلاغ_مرة_واحدة(
                                user_id, عميل, وجهة, معرفات, مسار, نص_السبب, ذاكرة
                            ),
                            timeout=مهلة_البلاغ,
                        )
                        break
                    except asyncio.TimeoutError:
                        نتيجة, سبب_فشل = False, f"تجاوز مهلة البلاغ ({مهلة_البلاغ}s)"
                    except errors.FloodWaitError as ف:
                        if not await _انتظار_فلود(ف.seconds, تسمية, state):
                            نتيجة, سبب_فشل = False, f"FloodWait {ف.seconds}s"
                            break
                    except Exception as e:
                        نتيجة, سبب_فشل = False, f"استثناء: {وصف_خطا(e)}"
                        break

                with قفل_حالة:
                    if state["إيقاف"]:
                        break
                    if نتيجة:
                        احصائيات[تسمية]["ناجح"] += 1
                    else:
                        احصائيات[تسمية]["فاشل"] += 1
                        k = سبب_فشل or "خطأ غير معروف"
                        احصائيات[تسمية]["أسباب"][k] = احصائيات[تسمية]["أسباب"].get(k, 0) + 1
                    سليب = float(state["سليب"])

                خطوات = max(1, int(سليب * 10))
                for _ in range(خطوات):
                    with قفل_حالة:
                        if state["إيقاف"]:
                            break
                    await asyncio.sleep(min(0.1, سليب))
    finally:
        try:
            await عميل.disconnect()
        except Exception:
            pass


def _ازرار_تشغيل(ناجح=0, فاشل=0):
    return {
        "inline_keyboard": [
            [
                {"text": f"[{ناجح}]", "callback_data": "noop", "style": "success"},
                {"text": f"[{فاشل}]", "callback_data": "noop", "style": "danger"},
            ],
            [
                {"text": "إيقاف البلاغات", "callback_data": "dash_stop", "style": "primary"},
            ],
        ]
    }


def _اكتمال_رسالة(ناجح, فاشل, مدة, عدد_حسابات, نوع):
    م2 = ملصق()
    م1 = ملصق_زر()
    return (
        f"{م2} انتهى الإرسال {م2}\n\n"
        f"{م2} النوع: {هروب(نوع)}\n"
        f"{م1} شد ناجح: {ناجح}\n"
        f"{م2} فشل: {فاشل}\n"
        f"{م2} المدة: {مدة}s\n"
        f"{م2} الحسابات: {عدد_حسابات}"
    )


def _تنفيذ_بلاغات(user_id, حسابات_snapshot, مجموعات, مسار, نص_السبب, العدد):
    state = get_state(user_id)
    احصائيات = {}
    بداية = time.time()
    msg_id = None
    تم_الختام = False
    حلقة = None

    ملصق_بدء = ملصق_زر()
    عنوان = f"{ملصق_بدء} بدء الشد {ملصق_بدء}"

    def _ختام_مضمون():
        nonlocal تم_الختام
        with قفل_حالة:
            if تم_الختام:
                return
            تم_الختام = True
        try:
            افراغ_التشغيل(user_id, "ختام")
        except Exception:
            pass

    try:
        حلقة = asyncio.new_event_loop()
        asyncio.set_event_loop(حلقة)
    except Exception as e:
        _ختام_مضمون()
        _ارسل_حالة(user_id, f"تعذر بدء التشغيل: {هروب(وصف_خطا(e))}", لوحة_رجوع())
        return

    with قفل_حالة:
        state["احصائيات"] = احصائيات
        state["فشل_الوجهة"] = None
        state["حسابات_مطرودة"] = []
        state["تخطي"] = []
        state["إشعارات"] = []
        state["_نبض"] = time.time()
        قديم = state.get("last_message_id")

    msg_id = _تعديل_حالة(user_id, قديم, عنوان, _ازرار_تشغيل(0, 0))
    if not msg_id:
        msg_id = _ارسل_حالة(user_id, عنوان, _ازرار_تشغيل(0, 0))
    with قفل_حالة:
        state["last_message_id"] = msg_id

    async def _تشغيل():
        nonlocal msg_id
        آخر_نص = [None]

        def _عدّل(نص, kb, تسمية=False):
            nonlocal msg_id
            try:
                if تسمية and نص == آخر_نص[0] and msg_id:
                    if edit_message_markup(user_id, msg_id, kb):
                        return
                جديد = _تعديل_حالة(user_id, msg_id, نص, kb)
                if جديد:
                    msg_id = جديد
                    with قفل_حالة:
                        state["last_message_id"] = msg_id
                آخر_نص[0] = نص
            except Exception as e:
                سجل(f"تحديث الحالة: {وصف_خطا(e)}", "WARN")

        async def _اتصال(i, b):
            اسم = f"{b.get('هاتف') or 'حساب'} #{i}"
            جلسة, عيب = جلسة_صافية(b)
            if عيب:
                return (None, None, f"{اسم}: {عيب}")
            معرف, مفتاح, عيب2 = بيانات_api_صحية(b)
            if عيب2:
                return (None, None, f"{اسم}: {عيب2}")
            cl = None
            try:
                cl = TelegramClient(StringSession(جلسة), معرف, مفتاح, lang_code="ar", use_ipv6=False)
                await asyncio.wait_for(cl.connect(), timeout=مهلة_الاتصال)
                if await asyncio.wait_for(cl.is_user_authorized(), timeout=مهلة_الاتصال):
                    return (اسم, cl, None)
            except Exception as e:
                return (None, None, f"{اسم}: {وصف_خطا(e)}")
            if cl is not None:
                try:
                    await cl.disconnect()
                except Exception:
                    pass
            return (None, None, f"{اسم}: جلسة غير مصرّحة")

        نتائج = await asyncio.gather(*[_اتصال(i, b) for i, b in enumerate(حسابات_snapshot, 1)])
        جلسات = [(r[0], r[1]) for r in نتائج if r and r[1]]
        فاشلة = [r[2] for r in نتائج if r and r[2]]

        for f in فاشلة:
            _إشعار(user_id, تنبيه_نص(f"حساب غير متصل: {f}"))

        if not جلسات:
            _ختام_مضمون()
            _عدّل("لا توجد حسابات صالحة\n\n" + "\n".join(هروب(str(f)) for f in فاشلة[:10]), لوحة_رجوع())
            return

        بدء = asyncio.Event()

        async def _acc(تسمية, عميل):
            await بدء.wait()
            await _تنفيذ_بلاغات_حساب(user_id, عميل, تسمية, مجموعات, مسار, نص_السبب, العدد, احصائيات)

        مهام = [asyncio.create_task(_acc(t, c)) for t, c in جلسات]
        بدء.set()

        ناجح_سابق = -1
        فاشل_سابق = -1
        فهرس_إشعار = 0

        while True:
            with قفل_حالة:
                ناجح_كلي = sum(v["ناجح"] for v in احصائيات.values())
                فاشل_كلي = sum(v["فاشل"] for v in احصائيات.values())
                إشعارات = list(state.get("إشعارات", []))
                state["_نبض"] = time.time()

            for إشعار in إشعارات[فهرس_إشعار:]:
                send_message(user_id, إشعار)
            فهرس_إشعار = len(إشعارات)

            if (ناجح_كلي, فاشل_كلي) != (ناجح_سابق, فاشل_سابق):
                _عدّل(عنوان, _ازرار_تشغيل(ناجح_كلي, فاشل_كلي), تسمية=True)
                ناجح_سابق, فاشل_سابق = ناجح_كلي, فاشل_كلي

            _, معلق = await asyncio.wait(مهام, timeout=2)
            if not معلق:
                break

        await asyncio.gather(*مهام, return_exceptions=True)

        with قفل_حالة:
            إشعارات = list(state.get("إشعارات", []))
        for إشعار in إشعارات[فهرس_إشعار:]:
            send_message(user_id, إشعار)

        with قفل_حالة:
            ناجح = sum(v["ناجح"] for v in احصائيات.values())
            فاشل = sum(v["فاشل"] for v in احصائيات.values())
            حسابات_مطرودة = list(state.get("حسابات_مطرودة", []))
            تخطي = list(state.get("تخطي", []))
            عدد_الحسابات = len(جلسات)
            state["اجمالي_الابلاغات"] += ناجح
            اجمالي = state["اجمالي_الابلاغات"]
            اسم_م = state.get("name")

        save_user_stats(user_id, اجمالي, اسم_م)

        مدة = int(max(0, time.time() - بداية))
        نوع = " > ".join(مسار) if مسار else "غير محدد"
        عدد_نشطة = max(0, عدد_الحسابات - len(حسابات_مطرودة))
        ملخص = _اكتمال_رسالة(ناجح, فاشل, مدة, عدد_نشطة, نوع)

        if تخطي:
            ملخص += "\n\n" + "\n".join(هروب(س) for س in تخطي[:15])

        _ختام_مضمون()
        _عدّل(قطع(ملخص, 3900), لوحة_رجوع())

    try:
        حلقة.run_until_complete(_تشغيل())
    finally:
        _ختام_مضمون()
        try:
            حلقة.close()
        except Exception:
            pass


# ================= JOIN ENGINE =================
def _نوع_الكيان(كيان):
    if كيان is None:
        return ""
    if getattr(كيان, "megagroup", False):
        return "كروب"
    return "قناة"


async def _فحص_هدف_انضمام(عميل, نوع, قيمة):
    if نوع == "invite":
        استجابة = await عميل(functions.messages.CheckChatInviteRequest(hash=قيمة))
        if isinstance(استجابة, types.ChatInviteAlready):
            كيان = استجابة.chat
            return _نوع_الكيان(كيان), (getattr(كيان, "title", "") or ""), True
        عنوان = getattr(استجابة, "title", "") or ""
        نوع_ك = "كروب" if getattr(استجابة, "megagroup", False) else "قناة"
        return نوع_ك, عنوان, False
    كيان = await عميل.get_entity(قيمة)
    return _نوع_الكيان(كيان), (getattr(كيان, "title", "") or ""), False


async def _انضمام_حساب(عميل, نوع, قيمة, state):
    نوع_كيان, عنوان = "", ""
    try:
        نوع_كيان, عنوان, منضم = await _فحص_هدف_انضمام(عميل, نوع, قيمة)
        if منضم:
            return True, "موجود مسبقاً", نوع_كيان
    except errors.FloodWaitError:
        raise
    except Exception as e:
        return False, وصف_خطا(e), ""

    try:
        if نوع == "invite":
            نتيجة = await عميل(functions.messages.ImportChatInviteRequest(hash=قيمة))
        else:
            نتيجة = await عميل(functions.channels.JoinChannelRequest(channel=قيمة))
        chats = getattr(نتيجة, "chats", None) or []
        if chats:
            نوع_كيان = نوع_كيان or _نوع_الكيان(chats[0])
            عنوان = عنوان or (getattr(chats[0], "title", "") or "")
        return True, ("منضم" + (f": {عنوان}" if عنوان else "")), نوع_كيان
    except errors.UserAlreadyParticipantError:
        return True, "موجود مسبقاً", نوع_كيان
    except errors.InviteRequestSentError:
        return True, "تم إرسال طلب انضمام", نوع_كيان
    except Exception as e:
        return False, وصف_خطا(e), نوع_كيان


def _انضمام_الحسابات(user_id, حسابات_snapshot, أهداف, msg_id_قديم=None):
    state = get_state(user_id)
    حلقة = asyncio.new_event_loop()
    asyncio.set_event_loop(حلقة)
    msg_id = None

    def _انهاء():
        with قفل_حالة:
            state["جاري_الانضمام"] = False
            state["_نبض"] = 0.0

    نص_بداية = f"{ملصق_زر()} جاري الانضمام..."
    msg_id = _تعديل_حالة(user_id, msg_id_قديم, نص_بداية, None) or _ارسل_حالة(user_id, نص_بداية, None)
    with قفل_حالة:
        state["last_message_id"] = msg_id

    async def _تشغيل():
        nonlocal msg_id
        أسطر = []
        قفل_أسطر = threading.Lock()
        أنواع = {}
        قفل_أنواع = threading.Lock()
        نجح = 0
        فشل = 0

        async def _حساب(i, b):
            nonlocal نجح, فشل
            اسم = f"{b.get('هاتف') or 'حساب'} #{i}"
            جلسة, عيب = جلسة_صافية(b)
            if عيب:
                فشل += len(أهداف)
                return
            معرف, مفتاح, عيب2 = بيانات_api_صحية(b)
            if عيب2:
                فشل += len(أهداف)
                return
            cl = TelegramClient(StringSession(جلسة), معرف, مفتاح, lang_code="ar", use_ipv6=False)
            try:
                await cl.connect()
                if not await cl.is_user_authorized():
                    فشل += len(أهداف)
                    return
                for فهرس_هدف, (نوع, قيمة, رابط) in enumerate(أهداف):
                    with قفل_حالة:
                        if state["إيقاف"]:
                            break
                    ok, رسالة, نوع_كيان = await _انضمام_حساب(cl, نوع, قيمة, state)
                    if ok:
                        نجح += 1
                        if نوع_كيان:
                            with قفل_أنواع:
                                أنواع.setdefault(فهرس_هدف, نوع_كيان)
                        with قفل_أسطر:
                            أسطر.append(f"✓ {اسم} — {رسالة}")
                    else:
                        فشل += 1
                        with قفل_أسطر:
                            أسطر.append(f"✗ {اسم} — {رابط} — {رسالة}")
                    if فهرس_هدف + 1 < len(أهداف):
                        await asyncio.sleep(random.uniform(تأخير_انضمام_أدنى, تأخير_انضمام_أقصى))
            finally:
                try:
                    await cl.disconnect()
                except Exception:
                    pass

        مهام = [asyncio.create_task(_حساب(i, b)) for i, b in enumerate(حسابات_snapshot, 1)]
        await asyncio.gather(*مهام, return_exceptions=True)

        عدد_قنوات = sum(1 for ن in أنواع.values() if ن == "قناة")
        عدد_كروبات = sum(1 for ن in أنواع.values() if ن == "كروب")
        نص = (
            f"{ملصق_زر()} انتهى الانضمام\n\n"
            f"تم الانضمام الى {عدد_قنوات} قناة و {عدد_كروبات} كروب\n"
            f"الحسابات: {len(حسابات_snapshot)} | عمليات ناجحة: {نجح} | فاشلة: {فشل}"
        )
        msg_id = _تعديل_حالة(
            user_id,
            msg_id,
            قطع(نص, 3900),
            {"inline_keyboard": [[{"text": "رجوع", "callback_data": "join_home"}]]},
        )

    try:
        حلقة.run_until_complete(_تشغيل())
    finally:
        _انهاء()
        try:
            حلقة.close()
        except Exception:
            pass


# ================= AUTH FLOW =================
def _طلب_كود(بيانات):
    حلقة = asyncio.new_event_loop()
    asyncio.set_event_loop(حلقة)
    عميل = TelegramClient(StringSession(), بيانات["معرف_api"], بيانات["مفتاح_api"], lang_code="ar", use_ipv6=False)

    async def _runner():
        await عميل.connect()
        try:
            res = await عميل.send_code_request(بيانات.get("هاتف", "").strip())
            return {"ok": True, "phone_code_hash": res.phone_code_hash, "session": عميل.session.save()}
        except Exception as e:
            return {"ok": False, "error": وصف_خطا(e)}
        finally:
            try:
                await عميل.disconnect()
            except Exception:
                pass

    try:
        return حلقة.run_until_complete(_runner())
    finally:
        حلقة.close()


def _إكمال_الدخول(user_id, الرمز=None, كلمة_المرور=None):
    state = get_state(user_id)
    with قفل_حالة:
        بيانات = state.get("بيانات_مؤقتة")
    if not بيانات:
        return {"status": "error", "error": "لا توجد بيانات معلقة"}

    هاتف = بيانات.get("هاتف", "").strip()
    hash_code = بيانات.get("phone_code_hash")
    حلقة = asyncio.new_event_loop()
    asyncio.set_event_loop(حلقة)
    عميل = TelegramClient(
        StringSession(فك_جلسة(بيانات.get("جلسة", ""))),
        بيانات["معرف_api"],
        بيانات["مفتاح_api"],
        lang_code="ar",
        use_ipv6=False,
    )

    async def _دخول():
        await عميل.connect()
        try:
            if كلمة_المرور is not None:
                await عميل.sign_in(password=كلمة_المرور)
            else:
                await عميل.sign_in(phone=هاتف, code=الرمز, phone_code_hash=hash_code)
            return عميل.session.save()
        except errors.SessionPasswordNeededError:
            بيانات["جلسة"] = عميل.session.save()
            raise
        finally:
            try:
                await عميل.disconnect()
            except Exception:
                pass

    try:
        جلسة = حلقة.run_until_complete(_دخول())
        بيانات["جلسة"] = جلسة
        بيانات.pop("phone_code_hash", None)
        with قفل_حالة:
            accs = تحميل_حسابات_المستخدم(user_id)
            سجل_حساب = dict(بيانات)
            سجل_حساب["جلسة"] = تشفير_جلسة(جلسة)
            accs.append(سجل_حساب)
            حفظ_حسابات_المستخدم(user_id, accs)
            state["الحسابات"] = accs
            state["بيانات_مؤقتة"] = None
        return {"status": "ok"}
    except errors.PhoneCodeInvalidError:
        return {"status": "invalid_code"}
    except errors.PhoneCodeExpiredError:
        return {"status": "expired_code"}
    except errors.PhoneNumberUnoccupiedError:
        return {"status": "unoccupied"}
    except errors.SessionPasswordNeededError:
        return {"status": "need_2fa"}
    except errors.PasswordHashInvalidError:
        return {"status": "invalid_2fa"}
    except Exception as e:
        return {"status": "error", "error": وصف_خطا(e)}
    finally:
        حلقة.close()


# ================= CALLBACK HANDLER =================
def معالجة_زر(cb):
    cb_id = cb.get("id")
    fu = cb.get("from") or {}
    sender_id = fu.get("id")
    first_name = fu.get("first_name") or "المستخدم"
    data = cb.get("data") or ""
    msg = cb.get("message") or {}
    chat_id = (msg.get("chat") or {}).get("id") or sender_id
    message_id = msg.get("message_id")

    if not sender_id:
        return

    تم = {"v": False}

    def رد(text="", تنبيه=False):
        if تم["v"]:
            return
        تم["v"] = True
        answer_callback_query(cb_id, text, تنبيه)

    with قفل_مستخدم(sender_id):
        try:
            state = get_state(sender_id)
            with قفل_حالة:
                if message_id:
                    state["last_message_id"] = message_id
                if msg.get("photo"):
                    ضع_نمط(chat_id, "صورة")
                elif msg.get("animation"):
                    ضع_نمط(chat_id, "متحرك")
                elif msg.get("text") or msg.get("caption"):
                    ضع_نمط(chat_id, "نص")

            if not is_authorized(sender_id):
                جديد = add_pending(sender_id, fu.get("username"), fu.get("phone_number"), fu.get("first_name"))
                if جديد:
                    اشعار_طلب(sender_id, fu, True)
                رد("غير مسموح لك باستخدام البوت، راسل المطور @yokairos", True)
                return

            if data == "noop":
                رد()
                return

            if data.startswith(("appr_", "rej_")):
                if sender_id != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                uid = data.split("_", 1)[1]
                طلب = بيانات_طلب(uid)
                if data.startswith("appr_"):
                    approve_user(uid)
                    send_message(uid, "تم قبول طلبك. أرسل /start للبدء.")
                    رد("تم القبول")
                    edit_message_text(chat_id, message_id, f"{ملصق_زر()} تم الموافقة\n\nالايدي: <code>{uid}</code>", None)
                    return
                reject_user(uid)
                send_message(uid, "تم رفض طلبك.")
                رد("تم الرفض")
                edit_message_text(chat_id, message_id, f"{ملصق_زر()} تم الرفض\n\nالايدي: <code>{uid}</code>", None)
                return

            if data in ("join_home", "dash_home"):
                رد()
                show_dashboard(chat_id, message_id, sender_id, first_name)
                return

            if data == "dash_requests":
                if sender_id != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                شاشة_الطلبات(chat_id, message_id, رد)
                return

            if data == "usr_list":
                if sender_id != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                شاشة_المستخدمين(chat_id, message_id, رد)
                return

            if data.startswith("usr_info:"):
                if sender_id != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                شاشة_معلومات_مستخدم(chat_id, message_id, data.split(":", 1)[1], رد)
                return

            if data == "usr_add":
                if sender_id != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_USER_ID"
                رد()
                edit_message_text(
                    chat_id,
                    message_id,
                    "إضافة مستخدم\n====================\n\nأرسل ايدي المستخدم أو @username",
                    {"inline_keyboard": [[{"text": "رجوع للطلبات", "callback_data": "dash_requests"}]]},
                )
                return

            if data.startswith("usr_del:"):
                if sender_id != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                uid = data.split(":", 1)[1]
                if str(uid) == str(OWNER_ID):
                    رد("لا يمكن حذف المطور", True)
                    return
                remove_allowed(uid)
                send_message(uid, "تم إلغاء صلاحيتك على البوت.")
                رد("تم الحذف")
                شاشة_المستخدمين(chat_id, message_id, إشعار="تم حذف المستخدم.")
                return

            محظورة = {"dash_add_links", "dash_violation", "dash_template", "dash_count", "dash_sleep", "dash_start", "dash_join"}
            if data in محظورة and not تحميل_حسابات_المستخدم(sender_id):
                رد("أضف حساباً واحداً على الأقل أولاً", True)
                return

            if data == "dash_add_links":
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_LINKS"
                رد()
                edit_message_text(
                    chat_id,
                    message_id,
                    "أرسل الروابط الآن\n====================\n\nسطر لكل رابط\n"
                    "https://t.me/username/123\nhttps://t.me/c/1234567890/123",
                    لوحة_رجوع(),
                )
                return

            if data == "dash_links":
                شاشة_الروابط(sender_id, chat_id, message_id, رد)
                return

            if data.startswith("lnk_del:"):
                خام = data.split(":", 1)[1]
                if "|" not in خام:
                    رد("رابط غير صالح", True)
                    return
                مفتاح, معرف = خام.rsplit("|", 1)
                if not معرف.isdigit():
                    رد("رابط غير صالح", True)
                    return
                معرف = int(معرف)
                with قفل_حالة:
                    مفتاح_حقيقي = رقم_او_نص(مفتاح)
                    مجموعة = state["المجموعات"].get(مفتاح_حقيقي)
                    if not مجموعة or معرف not in مجموعة["معرفات"]:
                        رد("الرابط غير موجود", True)
                        return
                    مجموعة["معرفات"].remove(معرف)
                    if not مجموعة["معرفات"]:
                        state["المجموعات"].pop(مفتاح_حقيقي, None)
                    حفظ_إعدادات(sender_id, state)
                رد("تم حذف الرابط")
                شاشة_الروابط(sender_id, chat_id, message_id, إشعار="تم حذف الرابط.")
                return

            if data == "lnk_clear_all":
                with قفل_حالة:
                    state["المجموعات"] = {}
                    حفظ_إعدادات(sender_id, state)
                رد("تم حذف كل الروابط")
                شاشة_الروابط(sender_id, chat_id, message_id, إشعار="تم حذف كل الروابط.")
                return

            if data == "dash_clear_all":
                شاشة_تأكيد_المسح(chat_id, message_id, رد)
                return

            if data == "clear_yes":
                with قفل_حالة:
                    state["المجموعات"] = {}
                    state["مسار_المخالفة"] = []
                    state["الكليشات"] = []
                    state["نص_السبب"] = ""
                    state["عدد_البلاغات"] = 1
                    state["سليب"] = 5.0
                    حفظ_إعدادات(sender_id, state)
                رد("تم مسح كل المعلومات")
                show_dashboard(chat_id, message_id, sender_id, first_name, إشعار="تم مسح كل المعلومات.")
                return

            if data == "dash_violation":
                with قفل_حالة:
                    state["مسار_المخالفة"] = []
                    حفظ_إعدادات(sender_id, state)
                رد()
                ارسال_قائمة_المخالفة(sender_id, chat_id, message_id, first_name)
                return

            if data == "dash_template":
                شاشة_الكليشات(sender_id, chat_id, message_id, رد)
                return

            if data == "tpl_add":
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_TEMPLATE"
                رد()
                edit_message_text(
                    chat_id,
                    message_id,
                    "أرسل نص الكليشه\n====================\n\nتُضاف لقائمة الكليشات وتُرسل مع البلاغ.",
                    {"inline_keyboard": [[{"text": "رجوع", "callback_data": "dash_template"}]]},
                )
                return

            if data.startswith("tpl_del:"):
                فهرس = int(data.split(":", 1)[1])
                with قفل_حالة:
                    if not (0 <= فهرس < len(state["الكليشات"])):
                        رد("الكليشه غير موجودة", True)
                        return
                    state["الكليشات"].pop(فهرس)
                    تحديث_نص_السبب(state)
                    حفظ_إعدادات(sender_id, state)
                رد("تم حذف الكليشه")
                شاشة_الكليشات(sender_id, chat_id, message_id, إشعار="تم حذف الكليشه.")
                return

            if data == "tpl_done":
                with قفل_حالة:
                    state["الخطوة"] = "DASHBOARD"
                رد("تم")
                show_dashboard(chat_id, message_id, sender_id, first_name)
                return

            if data == "dash_count":
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_COUNT"
                رد()
                kb = ازرار_عدد_البلاغات()
                kb["inline_keyboard"].append([زر_رجوع()])
                edit_message_text(chat_id, message_id, "أرسل عدد الإبلاغات أو اختر:", kb)
                return

            if data == "dash_sleep":
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_SLEEP"
                رد()
                edit_message_text(chat_id, message_id, "أرسل وقت التأخير بالثواني\nمثال: 5 أو 0.5", لوحة_رجوع())
                return

            if data == "dash_info":
                with قفل_حالة:
                    مجموعات = {k: {"خاص": bool(v["خاص"]), "معرفات": list(v["معرفات"])} for k, v in state["المجموعات"].items()}
                    مسار = list(state["مسار_المخالفة"])
                    كليشات = list(state["الكليشات"])
                    عدد = state["عدد_البلاغات"]
                    سليب = state["سليب"]
                    accs = len(state["الحسابات"])
                    اجمالي = state["اجمالي_الابلاغات"]
                روابط = [(رابط_من(k, [معرف]), v["خاص"]) for k, v in مجموعات.items() for معرف in v["معرفات"]]
                نص = "المعلومات الكاملة\n====================\n\n"
                نص += f"الروابط ({len(روابط)})\n" + ("\n".join(f"{i}. {هروب(r)}" + (" — خاصة" if p else "") for i, (r, p) in enumerate(روابط, 1)) if روابط else "لا توجد روابط.")
                نص += "\n\nنوع المخالفة\n" + (هروب(" > ".join(مسار)) if مسار else "غير محدد")
                نص += f"\n\nالكليشات ({len(كليشات)})"
                نص += f"\nعدد البلاغات: {عدد} | التأخير: {سليب}s | الحسابات: {accs} | الإجمالي: {اجمالي}"
                رد()
                edit_message_text(chat_id, message_id, قطع(نص, 3900), لوحة_رجوع())
                return

            if data == "dash_stop":
                with قفل_حالة:
                    نشط = تشغيل_معلّق(sender_id) or bool(state.get("جاري_الانضمام"))
                    if نشط:
                        state["إيقاف"] = True
                رد("جاري الإيقاف..." if نشط else "لا يوجد تشغيل نشط", not نشط)
                return

            if data == "dash_start":
                if state.get("جاري_الإرسال") and not تشغيل_معلّق(sender_id):
                    افراغ_التشغيل(sender_id, "تشغيل عالق")
                with قفل_حالة:
                    if state["جاري_الإرسال"]:
                        رد("هناك إرسال قيد التشغيل بالفعل", True)
                        return
                    حسابات = تحميل_حسابات_المستخدم(sender_id)
                    if not حسابات:
                        رد("أضف حساباً أولاً", True)
                        return
                    if not state["المجموعات"]:
                        رد("أضف رابطاً أولاً", True)
                        return
                    if not state["مسار_المخالفة"]:
                        رد("اختر نوع المخالفة أولاً", True)
                        return
                    حسابات_نسخة = [dict(h) for h in حسابات]
                    مجموعات_نسخة = {k: {"خاص": v["خاص"], "معرفات": list(v["معرفات"])} for k, v in state["المجموعات"].items()}
                    مسار_نسخة = list(state["مسار_المخالفة"])
                    سبب_نسخة = state["نص_السبب"]
                    عدد_نسخة = max(1, int(state["عدد_البلاغات"]))
                    state["جاري_الإرسال"] = True
                    state["إيقاف"] = False
                    state["الخطوة"] = "RUNNING"
                    state["_نبض"] = time.time()
                رد("بدأ الإرسال")
                threading.Thread(
                    target=_تنفيذ_بلاغات,
                    args=(sender_id, حسابات_نسخة, مجموعات_نسخة, مسار_نسخة, سبب_نسخة, عدد_نسخة),
                    daemon=True,
                ).start()
                return

            if data == "dash_join":
                with قفل_حالة:
                    if state.get("جاري_الانضمام"):
                        رد("هناك انضمام قيد التنفيذ", True)
                        return
                    state["الخطوة"] = "WAITING_JOIN_LINK"
                رد()
                edit_message_text(chat_id, message_id, "أرسل روابط الانضمام (رابط في كل سطر):", لوحة_رجوع())
                return

            if data == "dash_accounts":
                شاشة_الحسابات(sender_id, chat_id, message_id, رد)
                return

            if data.startswith("acc_del:"):
                فهرس = int(data.split(":", 1)[1])
                accs = تحميل_حسابات_المستخدم(sender_id)
                if not (0 <= فهرس < len(accs)):
                    رد("الحساب غير موجود", True)
                    return
                مزال = accs.pop(فهرس)
                حفظ_حسابات_المستخدم(sender_id, accs)
                with قفل_حالة:
                    state["الحسابات"] = accs
                رد("تم الحذف")
                شاشة_الحسابات(sender_id, chat_id, message_id, إشعار=f"تم حذف الحساب: {هروب(str(مزال.get('هاتف') or 'حساب'))}")
                return

            if data in ("acc_add_session", "acc_add_phone"):
                if len(تحميل_حسابات_المستخدم(sender_id)) >= حد_الحسابات:
                    رد(f"الحد الأقصى {حد_الحسابات} حساب", True)
                    return
                رد()
                if data == "acc_add_session":
                    with قفل_حالة:
                        state["الخطوة"] = "WAITING_API_ID_SESSION"
                        state["بيانات_مؤقتة"] = None
                    edit_message_text(chat_id, message_id, "أرسل API ID:", لوحة_رجوع())
                else:
                    with قفل_حالة:
                        state["بيانات_مؤقتة"] = {"معرف_api": DEFAULT_API_ID, "مفتاح_api": DEFAULT_API_HASH, "هاتف": "", "جلسة": ""}
                        state["الخطوة"] = "WAITING_PHONE"
                    edit_message_text(chat_id, message_id, "أرسل رقم الهاتف مع رمز الدولة\nمثال: +9647xxxxxxxxx", لوحة_رجوع())
                return

            if data.startswith("rep_count:"):
                عدد = max(1, min(int(data.split(":", 1)[1]), اقصى_بلاغات))
                with قفل_حالة:
                    state["عدد_البلاغات"] = عدد
                    state["الخطوة"] = "DASHBOARD"
                    حفظ_إعدادات(sender_id, state)
                رد(f"تم التعيين: {عدد}")
                show_dashboard(chat_id, message_id, sender_id, first_name, إشعار=f"تم الحفظ — عدد البلاغات: {عدد}")
                return

            if data == "menu_back":
                with قفل_حالة:
                    if state["مسار_المخالفة"]:
                        state["مسار_المخالفة"].pop()
                    مسار = list(state["مسار_المخالفة"])
                    حفظ_إعدادات(sender_id, state)
                رد()
                ازرار, _ = ازرار_القائمة_الحالية(مسار)
                edit_message_text(chat_id, message_id, f"{هروب(مسار[-1]) if مسار else 'اختر نوع المخالفة'}:", ازرار)
                return

            if data.startswith("menu:"):
                فهرس = int(data.split(":", 1)[1])
                with قفل_حالة:
                    عقدة = القائمة
                    for خطوة in state["مسار_المخالفة"]:
                        if isinstance(عقدة, dict) and خطوة in عقدة:
                            عقدة = عقدة[خطوة]
                    خيارات = list(عقدة.keys())
                    state["مسار_المخالفة"].append(خيارات[فهرس])
                    حفظ_إعدادات(sender_id, state)
                رد()
                ارسال_قائمة_المخالفة(sender_id, chat_id, message_id, first_name)
                return

            رد()
        finally:
            رد()


# ================= MESSAGE HANDLER =================
def معالجة_رسالة(message):
    chat_id = (message.get("chat") or {}).get("id")
    msg_id = message.get("message_id")
    fu = message.get("from") or {}
    sender_id = fu.get("id") or chat_id
    first_name = fu.get("first_name") or "المستخدم"
    text = (message.get("text") or message.get("caption") or "").strip()

    if not chat_id or not text or not sender_id:
        return

    with قفل_مستخدم(sender_id):
        if not is_authorized(sender_id):
            if text.startswith("/start"):
                جديد = add_pending(sender_id, fu.get("username"), fu.get("phone_number"), first_name)
                if جديد:
                    اشعار_طلب(sender_id, fu, True)
                send_message(chat_id, "غير مسموح لك باستخدام البوت، راسل المطور @yokairos", reply_to_message_id=msg_id)
            return

        state = get_state(sender_id)

        if text.strip() == "/new" and sender_id == OWNER_ID:
            م = ملصق_زر()
            نص_بث = f"{م} تم تحديث البوت ارجع اضغط /start {م}"
            تم = 0
            for u in المستخدمون():
                if send_message(u["id"], نص_بث):
                    تم += 1
            send_message(chat_id, f"تم إرسال التحديث إلى {تم} مستخدم.", لوحة_رجوع())
            return

        if text.lower() in ("ss", "/stop"):
            with قفل_حالة:
                نشط = تشغيل_معلّق(sender_id) or bool(state.get("جاري_الانضمام"))
                if نشط:
                    state["إيقاف"] = True
            send_message(chat_id, "تم استلام أمر الإيقاف." if نشط else "لا يوجد تشغيل نشط.", reply_to_message_id=msg_id)
            return

        if text.startswith("/start"):
            with قفل_حالة:
                if not state.get("جاري_الإرسال") and not state.get("جاري_الانضمام"):
                    state["الخطوة"] = "DASHBOARD"
                state["بيانات_مؤقتة"] = None
                state["last_message_id"] = None
            show_dashboard(chat_id, None, sender_id, first_name, reply_to_message_id=msg_id)
            return

        if text.startswith("/cancel"):
            with قفل_حالة:
                if not state.get("جاري_الإرسال") and not state.get("جاري_الانضمام"):
                    state["الخطوة"] = "DASHBOARD"
                state["بيانات_مؤقتة"] = None
                state["last_message_id"] = None
            show_dashboard(chat_id, None, sender_id, first_name, إشعار="تم الإلغاء.", reply_to_message_id=msg_id)
            return

        if text.startswith("/help"):
            send_message(
                chat_id,
                "الأوامر\n====================\n\n/start  فتح قائمة جديدة بالرد\n/cancel  إلغاء\n/stop أو ss  إيقاف",
                لوحة_رجوع(),
                reply_to_message_id=msg_id,
            )
            return

        with قفل_حالة:
            خطوة = state["الخطوة"]
            قديم = state.get("last_message_id")

        if خطوة == "WAITING_JOIN_LINK":
            أهداف = []
            تم_رؤية = set()
            for سطر in [س.strip() for س in text.splitlines() if س.strip()]:
                محلل = تحليل_رابط_انضمام(سطر)
                if not محلل:
                    continue
                نوع, قيمة = محلل
                مفتاح = f"{نوع}:{قيمة}".lower()
                if مفتاح not in تم_رؤية:
                    تم_رؤية.add(مفتاح)
                    أهداف.append((نوع, قيمة, سطر))
            if not أهداف:
                send_message(chat_id, "ما لكيت رابط صالح.", لوحة_رجوع(), reply_to_message_id=msg_id)
                return
            أهداف = أهداف[:اقصى_روابط_انضمام]
            حسابات = تحميل_حسابات_المستخدم(sender_id)
            if not حسابات:
                send_message(chat_id, "أضف حساباً أولاً.", لوحة_رجوع(), reply_to_message_id=msg_id)
                return
            with قفل_حالة:
                state["الخطوة"] = "DASHBOARD"
                state["جاري_الانضمام"] = True
                state["إيقاف"] = False
                state["_نبض"] = time.time()
                نسخة = [dict(h) for h in حسابات]
            threading.Thread(target=_انضمام_الحسابات, args=(sender_id, نسخة, أهداف, قديم), daemon=True).start()
            return

        if خطوة == "WAITING_USER_ID":
            raw = text.strip()
            if raw.startswith("@") or not raw.lstrip("-").isdigit():
                يوزر = نظّف_يوزر(raw)
                info = resolve_username(يوزر)
                if not info:
                    send_message(chat_id, "لم يتم العثور على المستخدم.", لوحة_رجوع(), reply_to_message_id=msg_id)
                    return
                رقم = str(info["id"])
                اسم = (info.get("first_name") or "")
                يوزر_فعلي = نظّف_يوزر(info.get("username") or "")
            else:
                رقم = raw.replace(" ", "")
                info = get_user_info(int(رقم)) if رقم.isdigit() else None
                اسم = (info or {}).get("first_name") or ""
                يوزر_فعلي = نظّف_يوزر((info or {}).get("username") or "")
            with قفل_حالة:
                state["الخطوة"] = "DASHBOARD"
                state["last_message_id"] = None
            approve_user(رقم, username=يوزر_فعلي, name=اسم)
            send_message(رقم, "تم منحك صلاحية استخدام البوت. أرسل /start للبدء.")
            show_dashboard(chat_id, None, sender_id, first_name, إشعار="تم الحفظ — تمت إضافة المستخدم.", reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_TEMPLATE":
            with قفل_حالة:
                state["الكليشات"].append(text[:900])
                تحديث_نص_السبب(state)
                state["الخطوة"] = "DASHBOARD"
                state["last_message_id"] = None
                حفظ_إعدادات(sender_id, state)
            show_dashboard(chat_id, None, sender_id, first_name, إشعار="تم الحفظ — تمت إضافة الكليشه.", reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_LINKS":
            مضاف = 0
            مرفوض = 0
            with قفل_حالة:
                for رابط in [س.strip() for س in text.splitlines() if س.strip()]:
                    محلل = تحليل_الرابط(رابط)
                    if not محلل:
                        مرفوض += 1
                        continue
                    محادثة, معرف, خاص = محلل
                    مجموعة = state["المجموعات"].setdefault(محادثة, {"خاص": خاص, "معرفات": []})
                    if معرف not in مجموعة["معرفات"]:
                        مجموعة["معرفات"].append(معرف)
                        مضاف += 1
                state["الخطوة"] = "DASHBOARD"
                state["last_message_id"] = None
                حفظ_إعدادات(sender_id, state)
            نص = f"تم الحفظ ({مضاف} رابط)" + (f"\nتم تجاهل {مرفوض} سطر غير صالح." if مرفوض else "")
            show_dashboard(chat_id, None, sender_id, first_name, إشعار=نص, reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_COUNT":
            رقم = ارقام_لاتينية(text)
            if not رقم.isdigit():
                send_message(chat_id, "أرقام فقط", لوحة_رجوع(), reply_to_message_id=msg_id)
                return
            with قفل_حالة:
                state["عدد_البلاغات"] = max(1, min(int(رقم), اقصى_بلاغات))
                state["الخطوة"] = "DASHBOARD"
                state["last_message_id"] = None
                حفظ_إعدادات(sender_id, state)
                عدد_جديد = state["عدد_البلاغات"]
            show_dashboard(chat_id, None, sender_id, first_name, إشعار=f"تم الحفظ — عدد البلاغات: {عدد_جديد}", reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_SLEEP":
            try:
                s = float(ارقام_لاتينية(text).replace(",", "."))
            except ValueError:
                send_message(chat_id, "أرسل رقماً صحيحاً", لوحة_رجوع(), reply_to_message_id=msg_id)
                return
            with قفل_حالة:
                state["سليب"] = max(0.1, min(s, 3600.0))
                state["الخطوة"] = "DASHBOARD"
                state["last_message_id"] = None
                حفظ_إعدادات(sender_id, state)
                سليب_جديد = state["سليب"]
            show_dashboard(chat_id, None, sender_id, first_name, إشعار=f"تم الحفظ — التأخير: {سليب_جديد}s", reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_API_ID_SESSION":
            رقم = ارقام_لاتينية(text)
            if not رقم.isdigit():
                send_message(chat_id, "أرقام فقط", لوحة_رجوع(), reply_to_message_id=msg_id)
                return
            with قفل_حالة:
                state["بيانات_مؤقتة"] = {"معرف_api": int(رقم), "مفتاح_api": "", "هاتف": "", "جلسة": ""}
                state["الخطوة"] = "WAITING_API_HASH_SESSION"
            send_message(chat_id, "أرسل API Hash:", لوحة_رجوع(), reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_API_HASH_SESSION":
            with قفل_حالة:
                if not state.get("بيانات_مؤقتة"):
                    state["بيانات_مؤقتة"] = {"معرف_api": DEFAULT_API_ID, "مفتاح_api": "", "هاتف": "", "جلسة": ""}
                state["بيانات_مؤقتة"]["مفتاح_api"] = text.strip()
                state["الخطوة"] = "WAITING_PHONE"
            send_message(chat_id, "أرسل رقم الهاتف مع رمز الدولة\nمثال: +9647xxxxxxxxx", لوحة_رجوع(), reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_PHONE":
            with قفل_حالة:
                بيانات = state.get("بيانات_مؤقتة")
            if not بيانات:
                send_message(chat_id, "انتهت الجلسة، أرسل /start.", reply_to_message_id=msg_id)
                return
            رقم = text.replace(" ", "")
            if not رقم.startswith("+") or not رقم[1:].isdigit():
                send_message(chat_id, "رقم غير صالح.", reply_to_message_id=msg_id)
                return
            بيانات["هاتف"] = رقم
            send_message(chat_id, "جاري إرسال الكود...", reply_to_message_id=msg_id)
            res = _طلب_كود(بيانات)
            if res.get("ok"):
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_CODE"
                    بيانات["phone_code_hash"] = res["phone_code_hash"]
                    بيانات["جلسة"] = res["session"]
                send_message(chat_id, f"تم إرسال الرمز إلى {هروب(رقم)}\n\nأرسل رمز التحقق:", لوحة_رجوع(), reply_to_message_id=msg_id)
            else:
                send_message(chat_id, f"خطأ: {هروب(str(res.get('error')))}", لوحة_رجوع(), reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_CODE":
            نتيجة = _إكمال_الدخول(sender_id, الرمز=ارقام_لاتينية(text).replace(" ", ""))
            حالة = نتيجة.get("status")
            if حالة == "ok":
                with قفل_حالة:
                    state["الخطوة"] = "DASHBOARD"
                    state["last_message_id"] = None
                show_dashboard(chat_id, None, sender_id, first_name, إشعار="تم الحفظ — تم حفظ الحساب والجلسة.", reply_to_message_id=msg_id)
            elif حالة == "need_2fa":
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_2FA"
                send_message(chat_id, "أرسل كلمة مرور التحقق بخطوتين:", لوحة_رجوع(), reply_to_message_id=msg_id)
            else:
                send_message(chat_id, "رمز خاطئ أو منتهي، حاول مرة أخرى.", لوحة_رجوع(), reply_to_message_id=msg_id)
            return

        if خطوة == "WAITING_2FA":
            نتيجة = _إكمال_الدخول(sender_id, كلمة_المرور=text)
            if نتيجة.get("status") == "ok":
                with قفل_حالة:
                    state["الخطوة"] = "DASHBOARD"
                    state["last_message_id"] = None
                show_dashboard(chat_id, None, sender_id, first_name, إشعار="تم الحفظ — تم حفظ الحساب والجلسة.", reply_to_message_id=msg_id)
            else:
                send_message(chat_id, "كلمة مرور خاطئة، حاول مرة أخرى.", لوحة_رجوع(), reply_to_message_id=msg_id)
            return


# ================= MENU UTILS =================
def ازرار_القائمة_الحالية(مسار):
    عقدة = القائمة
    for خطوة in مسار:
        if isinstance(عقدة, dict) and خطوة in عقدة:
            عقدة = عقدة[خطوة]
        else:
            return None, None
    if not isinstance(عقدة, dict):
        return None, عقدة
    خيارات = list(عقدة.keys())
    ازرار = [[{"text": ت, "callback_data": f"menu:{i}"}] for i, ت in enumerate(خيارات)]
    صف = []
    if مسار:
        صف.append(زر_سابق())
    صف.append(زر_رجوع())
    ازرار.append(صف)
    return {"inline_keyboard": ازرار}, عقدة


def ارسال_قائمة_المخالفة(user_id, chat_id, message_id=None, first_name=None, تنقّل=False):
    state = get_state(user_id)
    with قفل_حالة:
        مسار = list(state["مسار_المخالفة"])
    ازرار, عقدة = ازرار_القائمة_الحالية(مسار)
    if isinstance(عقدة, dict):
        edit_message_text(chat_id, message_id, f"{هروب(مسار[-1]) if مسار else 'اختر نوع المخالفة'}:", ازرار, تنقّل=تنقّل)
        return
    with قفل_حالة:
        state["الخطوة"] = "DASHBOARD"
        حفظ_إعدادات(user_id, state)
    show_dashboard(chat_id, message_id, user_id, first_name)


def ازرار_عدد_البلاغات():
    return {"inline_keyboard": [
        [{"text": "1", "callback_data": "rep_count:1"},
         {"text": "10", "callback_data": "rep_count:10"},
         {"text": "50", "callback_data": "rep_count:50"}],
        [{"text": "100", "callback_data": "rep_count:100"},
         {"text": "500", "callback_data": "rep_count:500"},
         {"text": "1000", "callback_data": "rep_count:1000"}],
    ]}


# ================= MAIN LOOP =================
def receive_messages():
    offset = None
    backoff = 1
    تعارضات = 0
    ازل_الويب_هوك()
    سجل("البوت يعمل ويستقبل التحديثات...")

    while RUNNING:
        try:
            resp = HTTP.get(
                API + "getUpdates",
                params={"offset": offset, "timeout": POLL_TIMEOUT, "allowed_updates": json.dumps(["message", "callback_query"])},
                timeout=POLL_TIMEOUT + 15,
            ).json()
        except Exception as e:
            سجل(f"استقصاء: {e}", "WARN")
            time.sleep(backoff)
            backoff = min(backoff * 2, 30)
            continue

        if not isinstance(resp, dict) or not resp.get("ok"):
            code = resp.get("error_code") if isinstance(resp, dict) else None
            if code == 409:
                تعارضات += 1
                if تعارضات % 5 == 0:
                    ازل_الويب_هوك()
                    offset = اعادة_مزامنة(offset)
                time.sleep(min(1 + تعارضات, 8))
                continue
            time.sleep(backoff)
            backoff = min(backoff * 2, 30)
            continue

        تعارضات = 0
        backoff = 1

        for update in resp.get("result", []):
            offset = update.get("update_id", 0) + 1
            try:
                if "callback_query" in update:
                    threading.Thread(target=معالجة_زر, args=(update["callback_query"],), daemon=True).start()
                elif "message" in update:
                    threading.Thread(target=معالجة_رسالة, args=(update["message"],), daemon=True).start()
            except Exception as e:
                سجل(f"dispatch: {e}", "ERROR")

        time.sleep(UPDATE_SPEED)


def _ايقاف(signum, frame):
    global RUNNING
    RUNNING = False
    حرر_قفل_النسخة()
    سجل("إيقاف...")
    sys.exit(0)


if __name__ == "__main__":
    try:
        حر, pid_قديم = احصل_على_قفل_النسخة()
        if not حر:
            print(f"[!] نسخة أخرى تعمل بنفس الجهاز (PID {pid_قديم}).", flush=True)
        atexit.register(حرر_قفل_النسخة)
        init_image()
        if not فحص_التوكن():
            sys.exit(1)
        تحميل_الملصقات()
        فحص_المظهر()
        signal.signal(signal.SIGINT, _ايقاف)
        signal.signal(signal.SIGTERM, _ايقاف)
        threading.Thread(target=منظف_الحالات, daemon=True).start()
        receive_messages()
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(1)
