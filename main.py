#!/usr/bin/env python3
# encoding: utf-8
import os, sys, json, time, uuid, datetime, platform, threading, hashlib, webbrowser
import requests

from kivy.lang import Builder
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.list import OneLineAvatarIconListItem, IconLeftWidget, TwoLineAvatarIconListItem
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.uix.snackbar import Snackbar

Window.softinput_mode = "below_target"

ADMIN_HASH = hashlib.sha256("FaresGomea_The_King_2026!@#".encode()).hexdigest()

def _data_dir():
    try: return MDApp.get_running_app().user_data_dir
    except: return os.path.expanduser("~/.fares_gomea")

def _load_cfg():
    f = os.path.join(_data_dir(), "config.json")
    try:
        with open(f, "r") as x: return json.load(x)
    except: return {}

def _save_cfg(d):
    d_dir = _data_dir()
    os.makedirs(d_dir, exist_ok=True)
    with open(os.path.join(d_dir, "config.json"), "w") as x:
        json.dump(d, x, indent=2)

def _device_id():
    f = os.path.join(_data_dir(), ".devid")
    try:
        with open(f) as x:
            v = x.read().strip()
            if v: return v
    except: pass
    v = str(uuid.uuid4())
    try:
        with open(f, "w") as x: x.write(v)
    except: pass
    return v

def _device_model():
    try:
        from jnius import autoclass
        B = autoclass("android.os.Build")
        return f"{B.BRAND} {B.MODEL}"
    except: return platform.node() or "Android Device"

class TwistAPI:
    BASE = "https://api.twistmena.com/music"
    AV = "11.2.9"
    def __init__(self):
        self.s = requests.Session()
        self.tg = str(uuid.uuid4()); self.sess = str(uuid.uuid4())
        self.dev = "AP3A.240905.015.A2"
        self.tok = self.acc = self.tgt = self.rf = None
        self.bal = 0; self.phone = None
        self.pkgs = {
            '1': {'id':'EAND_50_UNITS_ID_9','u':50,'c':200,'name':'50 وحدة 🥉'},
            '2': {'id':'EAND_100_UNITS_ID_10','u':100,'c':400,'name':'100 وحدة 🥈'},
            '3': {'id':'EAND_150_UNITS_ID_11','u':150,'c':600,'name':'150 وحدة 🥇'},
            '4': {'id':'EAND_300_UNITS_ID_12','u':300,'c':1200,'name':'300 وحدة 💎'},
            '5': {'id':'EAND_500_UNITS_ID_13','u':500,'c':2000,'name':'500 وحدة 👑'},
            '6': {'id':'EAND_750_UNITS_ID_14','u':750,'c':3000,'name':'750 وحدة 🔥'},
            '7': {'id':'EAND_1000_UNITS_ID_15','u':1000,'c':4000,'name':'1000 وحدة 🚀'},
        }
    def h(self):
        d = {"user-agent": f"Twist-Mobile/{self.AV} (Android; 15; Infinix X6885; music; ar-EG)",
             "app_version": self.AV, "appversion": self.AV, "channel": "mobileapp",
             "platform": "android", "accept": "application/json", "accept-language": "ar",
             "content-type": "application/json", "device_id": self.dev, "tgdeviceid": self.tg,
             "sessionid": self.sess}
        if self.tok: d["Authorization"] = f"Bearer {self.tok}"
        if self.acc: d["access-token"] = self.acc
        if self.tgt: d["tg-token"] = self.tgt
        if self.rf: d["tg-refresh-token"] = self.rf
        return d
    def fmt(self, p):
        p = p.strip().replace(" ", "").replace("+", "")
        if p.startswith("0"): return "20" + p[1:]
        if p.startswith("20"): return p
        return "20" + p
    def send(self, phone):
        try:
            r = self.s.post(f"{self.BASE}/Dlogin/sendCode", json={"dial": self.fmt(phone)}, headers=self.h(), timeout=30)
            if r.status_code == 200: self.phone = self.fmt(phone); return True, "✅ تم إرسال الكود"
            return False, f"❌ فشل ({r.status_code})"
        except Exception as e: return False, f"❌ {e}"
    def verify(self, code):
        if not self.phone: return False, "❌ أرسل الكود أولاً"
        try:
            r = self.s.post(f"{self.BASE}/Dlogin/verify", json={"dial": self.phone, "verifyCode": code, "socialServiceName": "", "socialServiceToken": ""}, headers=self.h(), timeout=30)
            if r.status_code == 200:
                d = r.json(); self.tok = d.get("token"); self.acc = d.get("accessToken"); self.tgt = d.get("tgToken"); self.rf = d.get("refreshToken")
                self.get_bal(); return True, "✅ تم تسجيل الدخول"
            return False, "❌ كود غير صحيح"
        except Exception as e: return False, f"❌ {e}"
    def get_bal(self):
        if not self.tok: return 0
        try:
            r = self.s.get(f"{self.BASE}/user/loyalty/balance/details", headers=self.h(), timeout=30)
            if r.status_code == 200: self.bal = r.json().get("balance", 0)
        except: pass
        return self.bal
    def collect(self):
        if not self.tok: return False, "❌ سجل الدخول"
        old = self.get_bal()
        try:
            r = self.s.get(f"{self.BASE}/user/loyalty/achievements/v2", headers=self.h(), timeout=30)
            if r.status_code != 200: return False, f"❌ ({r.status_code})"
            n = 0
            for cat in r.json().get("badges", []):
                for t in cat.get("badges", []):
                    if not t.get("rewarded"):
                        try:
                            time.sleep(0.6); rr = self.s.post(f"{self.BASE}/loyalty/action/{t.get('id')}", headers=self.h(), timeout=30)
                            if rr.status_code == 200: n += 1
                        except: pass
            new = self.get_bal()
            return True, f"✅ {n} مهمة\n💰 {old} → {new}\n🎁 +{new-old}"
        except Exception as e: return False, f"❌ {e}"
    def redeem(self, k):
        pk = self.pkgs.get(k)
        if not pk: return False, "❌ خيار غير صحيح", 0
        if self.bal < pk['c']: return False, f"⚠️ تحتاج {pk['c']}", 0
        try:
            r = self.s.post(f"{self.BASE}/loyalty/redeem/{pk['id']}", headers=self.h(), timeout=30)
            if r.status_code == 200:
                self.get_bal(); return True, f"✅ {pk['name']}\n💰 الرصيد: {self.bal}", pk['u']
            return False, f"❌ فشل ({r.status_code})", 0
        except Exception as e: return False, f"❌ {e}", 0

class Backend:
    def __init__(self, t, g): self.t = t; self.g = g
    def read(self):
        for i in range(3):
            try:
                r = requests.get(f"https://api.github.com/gists/{self.g}", headers={"Authorization": f"token {self.t}"}, timeout=20)
                if r.status_code == 200:
                    for f in r.json().get("files", {}).values():
                        d = json.loads(f.get("content", "{}"))
                        for k, v in [("codes",{}),("banned",[]),("devices",{}),("redemptions",{}),("maintenance",False),("delete_requests",[]),("saved_phones",[])]:
                            d.setdefault(k, v)
                        return d
                elif r.status_code == 401: raise RuntimeError("توكن غير صحيح")
                elif r.status_code == 404: raise RuntimeError("الجست مش موجود")
            except RuntimeError: raise
            except Exception: time.sleep(1 + i)
        raise RuntimeError("فشل الاتصال")
    def write(self, d):
        for i in range(3):
            try:
                r = requests.patch(f"https://api.github.com/gists/{self.g}", headers={"Authorization": f"token {self.t}", "Content-Type": "application/json"}, json={"files": {"twist_data.json": {"content": json.dumps(d, indent=2, ensure_ascii=False)}}}, timeout=20)
                if r.status_code in (200, 201): return True
            except: pass
            time.sleep(1 + i)
        return False

KV = '''
#:import dp kivy.metrics.dp
#:import sp kivy.metrics.sp

<BgScreen@MDScreen>:
    canvas.before:
        Color:
            rgba: 0.05, 0.02, 0.10, 1
        Rectangle:
            pos: self.pos
            size: self.size
        Rectangle:
            source: 'assets/background.png'
            pos: self.pos
            size: self.size
        Color:
            rgba: 0.05, 0.02, 0.10, 0.75
        Rectangle:
            pos: self.pos
            size: self.size

<SetupScreen>:
    name: "setup"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(24)
            spacing: dp(14)
            MDLabel:
                text: "⚙️ الإعداد الأولي"
                halign: "center"
                font_style: "H4"
                theme_text_color: "Custom"
                text_color: 1, 0.78, 0.22, 1
            MDLabel:
                text: "أدخل بيانات GitHub مرة واحدة فقط"
                halign: "center"
                theme_text_color: "Custom"
                text_color: 0.7, 0.7, 0.7, 1
            MDTextField:
                id: token_in
                hint_text: "GitHub Token"
                mode: "rectangle"
            MDTextField:
                id: gist_in
                hint_text: "Gist ID"
                mode: "rectangle"
            MDRaisedButton:
                text: "حفظ وبدء التطبيق"
                size_hint_x: 1
                md_bg_color: 0.55, 0.20, 0.85, 1
                on_release: app.save_setup()
            MDFlatButton:
                text: "📞 تواصل مع المالك (واتساب)"
                theme_text_color: "Custom"
                text_color: 0.2, 0.8, 0.2, 1
                on_release: app.open_whatsapp()

<ActivationScreen>:
    name: "activation"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(24)
            spacing: dp(14)
            MDLabel:
                text: "🔑 تفعيل الحساب"
                halign: "center"
                font_style: "H4"
                theme_text_color: "Custom"
                text_color: 1, 0.78, 0.22, 1
            MDLabel:
                text: "أدخل كود التفعيل الخاص بك"
                halign: "center"
                theme_text_color: "Custom"
                text_color: 0.7, 0.7, 0.7, 1
            MDTextField:
                id: code_in
                hint_text: "كود التفعيل"
                mode: "rectangle"
            MDRaisedButton:
                text: "تفعيل الآن"
                size_hint_x: 1
                md_bg_color: 0.55, 0.20, 0.85, 1
                on_release: app.do_activate()
            MDFlatButton:
                text: "📞 تواصل مع المالك (واتساب)"
                theme_text_color: "Custom"
                text_color: 0.2, 0.8, 0.2, 1
                on_release: app.open_whatsapp()

<MainScreen>:
    name: "main"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            spacing: dp(10)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDLabel:
                    text: "👑 Fares Gomea"
                    font_style: "H5"
                    bold: True
                    theme_text_color: "Custom"
                    text_color: 1, 0.78, 0.22, 1
                MDIconButton:
                    icon: "shield-account"
                    icon_color: 1, 0.78, 0.22, 1
                    on_release: app.go("admin_login")
            MDCard:
                orientation: "vertical"
                padding: dp(20)
                size_hint_y: None
                height: dp(140)
                md_bg_color: 0.1, 0.05, 0.2, 0.8
                radius: [dp(15)]
                MDLabel:
                    text: "💰 الرصيد الحالي"
                    halign: "center"
                    text_color: 0.7,0.7,0.7,1
                MDLabel:
                    id: bal_lbl
                    text: "0"
                    halign: "center"
                    font_style: "H2"
                    theme_text_color: "Custom"
                    text_color: 1, 0.78, 0.22, 1
            MDRaisedButton:
                text: "⚡ تسجيل دخول وجمع"
                size_hint_x: 1
                md_bg_color: 0.55, 0.20, 0.85, 1
                on_release: app.go("phone")
            MDRaisedButton:
                text: "🎁 سحب الوحدات"
                size_hint_x: 1
                md_bg_color: 0.95, 0.65, 0.15, 1
                on_release: app.go("redeem")
            MDRaisedButton:
                text: "📱 الحسابات المحفوظة"
                size_hint_x: 1
                md_bg_color: 0.25, 0.30, 0.55, 1
                on_release: app.load_saved_accounts()
            MDLabel:
                text: ""
            MDFlatButton:
                text: "📞 تواصل مع المالك (واتساب)"
                theme_text_color: "Custom"
                text_color: 0.2, 0.8, 0.2, 1
                on_release: app.open_whatsapp()

<PhoneScreen>:
    name: "phone"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(24)
            spacing: dp(14)
            MDLabel:
                text: "📱 رقم الهاتف"
                halign: "center"
                font_style: "H4"
                theme_text_color: "Custom"
                text_color: 1, 0.78, 0.22, 1
            MDTextField:
                id: phone_in
                hint_text: "01xxxxxxxxx"
                mode: "rectangle"
                input_filter: "int"
                max_text_length: 11
            MDRaisedButton:
                text: "📨 إرسال الكود"
                size_hint_x: 1
                md_bg_color: 0.55, 0.20, 0.85, 1
                on_release: app.do_send()
            MDFlatButton:
                text: "رجوع"
                on_release: app.go("main")

<OtpScreen>:
    name: "otp"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(24)
            spacing: dp(14)
            MDLabel:
                text: "🔐 كود التحقق"
                halign: "center"
                font_style: "H4"
                theme_text_color: "Custom"
                text_color: 1, 0.78, 0.22, 1
            MDTextField:
                id: otp_in
                hint_text: "123456"
                mode: "rectangle"
                input_filter: "int"
                max_text_length: 6
            MDRaisedButton:
                text: "✅ تأكيد وجمع"
                size_hint_x: 1
                md_bg_color: 0.55, 0.20, 0.85, 1
                on_release: app.do_verify()

<RedeemScreen>:
    name: "redeem"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            spacing: dp(10)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDIconButton:
                    icon: "arrow-left"
                    on_release: app.go("main")
                MDLabel:
                    text: "🎁 الباقات"
                    font_style: "H5"
            ScrollView:
                MDList:
                    id: pkg_list

<SavedScreen>:
    name: "saved"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            spacing: dp(10)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDIconButton:
                    icon: "arrow-left"
                    on_release: app.go("main")
                MDLabel:
                    text: "📱 الحسابات"
                    font_style: "H5"
            ScrollView:
                MDList:
                    id: saved_list

<AdminLoginScreen>:
    name: "admin_login"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(24)
            spacing: dp(14)
            MDLabel:
                text: "🔐 دخول المالك"
                halign: "center"
                font_style: "H4"
                theme_text_color: "Custom"
                text_color: 1, 0.78, 0.22, 1
            MDTextField:
                id: admin_pass
                hint_text: "كلمة السر"
                password: True
                mode: "rectangle"
            MDRaisedButton:
                text: "دخول"
                size_hint_x: 1
                md_bg_color: 0.55, 0.20, 0.85, 1
                on_release: app.check_admin()
            MDFlatButton:
                text: "رجوع"
                on_release: app.go("main")

<AdminPanelScreen>:
    name: "admin_panel"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            spacing: dp(10)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDIconButton:
                    icon: "arrow-left"
                    on_release: app.go("main")
                MDLabel:
                    text: "👑 لوحة التحكم"
                    font_style: "H5"
                    theme_text_color: "Custom"
                    text_color: 1, 0.78, 0.22, 1
            MDRaisedButton:
                text: "🔑 إدارة الأكواد"
                size_hint_x: 1
                md_bg_color: 0.3, 0.3, 0.5, 1
                on_release: app.go("admin_codes")
            MDRaisedButton:
                text: "🚫 إدارة الحظر"
                size_hint_x: 1
                md_bg_color: 0.6, 0.2, 0.2, 1
                on_release: app.go("admin_bans")
            MDRaisedButton:
                text: "🛠️ أدوات (صيانة/إحصائيات)"
                size_hint_x: 1
                md_bg_color: 0.2, 0.4, 0.2, 1
                on_release: app.go("admin_tools")

<AdminCodesScreen>:
    name: "admin_codes"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDIconButton:
                    icon: "arrow-left"
                    on_release: app.go("admin_panel")
                MDLabel:
                    text: "🔑 إدارة الأكواد"
                    font_style: "H5"
            MDTextField:
                id: code_days
                hint_text: "عدد الأيام"
                input_filter: "int"
            MDTextField:
                id: code_devs
                hint_text: "عدد الأجهزة"
                input_filter: "int"
            MDRaisedButton:
                text: "✨ توليد كود جديد"
                size_hint_x: 1
                on_release: app.gen_code()
            MDRaisedButton:
                text: "🛑 إيقاف جميع الأكواد"
                size_hint_x: 1
                md_bg_color: 0.8, 0.2, 0.2, 1
                on_release: app.stop_all_codes()

<AdminBansScreen>:
    name: "admin_bans"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDIconButton:
                    icon: "arrow-left"
                    on_release: app.go("admin_panel")
                MDLabel:
                    text: "🚫 الأجهزة المتصلة"
                    font_style: "H5"
            ScrollView:
                MDList:
                    id: devices_list

<AdminToolsScreen>:
    name: "admin_tools"
    BgScreen:
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            MDBoxLayout:
                size_hint_y: None
                height: dp(60)
                MDIconButton:
                    icon: "arrow-left"
                    on_release: app.go("admin_panel")
                MDLabel:
                    text: "🛠️ أدوات"
                    font_style: "H5"
            MDRaisedButton:
                text: "🔄 تشغيل / إيقاف الصيانة"
                size_hint_x: 1
                on_release: app.toggle_maintenance()
            MDLabel:
                id: stats_lbl
                text: "📊 إحصائيات..."
                halign: "center"
'''

class SetupScreen(MDScreen): pass
class ActivationScreen(MDScreen): pass
class MainScreen(MDScreen): pass
class PhoneScreen(MDScreen): pass
class OtpScreen(MDScreen): pass
class RedeemScreen(MDScreen): pass
class SavedScreen(MDScreen): pass
class AdminLoginScreen(MDScreen): pass
class AdminPanelScreen(MDScreen): pass
class AdminCodesScreen(MDScreen): pass
class AdminBansScreen(MDScreen): pass
class AdminToolsScreen(MDScreen): pass

class FaresGomeaApp(MDApp):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.theme_cls.primary_palette = "DeepPurple"
        self.theme_cls.theme_style = "Dark"
        self.api = TwistAPI()
        self.backend = None
        self.data = {}
        self.dev_id = _device_id()
        self.cfg = _load_cfg()
        
    def build(self):
        Builder.load_string(KV)
        sm = MDScreenManager()
        for cls in [SetupScreen, ActivationScreen, MainScreen, PhoneScreen, OtpScreen, RedeemScreen, SavedScreen,
                    AdminLoginScreen, AdminPanelScreen, AdminCodesScreen, AdminBansScreen, AdminToolsScreen]:
            sm.add_widget(cls())
        return sm

    def on_start(self):
        if self.cfg.get("token") and self.cfg.get("gist"):
            self.backend = Backend(self.cfg["token"], self.cfg["gist"])
            threading.Thread(target=self.check_license, daemon=True).start()
        else:
            self.root.current = "setup"

    def snack(self, msg):
        try: Snackbar(text=str(msg)).open()
        except: pass

    def go(self, name):
        self.root.current = name

    def open_whatsapp(self):
        try:
            webbrowser.open("https://wa.me/201125172626")
        except Exception:
            self.snack("❌ تأكد من تثبيت واتساب")

    def save_setup(self):
        t = self.root.get_screen("setup").ids.token_in.text.strip()
        g = self.root.get_screen("setup").ids.gist_in.text.strip()
        if not t or not g:
            return self.snack("❌ أدخل البيانات كاملة")
        self.cfg = {"token": t, "gist": g}
        _save_cfg(self.cfg)
        self.backend = Backend(t, g)
        self.snack("✅ تم الحفظ!")
        threading.Thread(target=self.check_license, daemon=True).start()

    def do_activate(self):
        code = self.root.get_screen("activation").ids.code_in.text.strip().upper()
        if not code: return self.snack("❌ أدخل الكود")
        self.snack("⏳ جاري التحقق...")
        def work():
            try: d = self.backend.read()
            except Exception as e: return self.snack(f"❌ {e}")
            cd = d.get("codes", {}).get(code)
            if not cd: return self.snack("❌ كود غير صحيح")
            try:
                if datetime.datetime.fromisoformat(cd.get("expires","")) < datetime.datetime.now():
                    return self.snack("❌ انتهت الصلاحية")
            except: pass
            existing = cd.get("devices", {})
            if len(existing) >= cd.get("max_devices", 1):
                return self.snack("⚠️ الكود وصل حد الأجهزة")
            existing[self.dev_id] = {
                "model": _device_model(), "ip": "0.0.0.0",
                "activated_at": datetime.datetime.now().isoformat()
            }
            cd["devices"] = existing
            d["codes"][code] = cd
            if self.backend.write(d):
                self.data = d
                self.snack("✅ تم التفعيل")
                Clock.schedule_once(lambda dt: self.go("main"))
            else:
                self.snack("❌ فشل الحفظ")
        threading.Thread(target=work, daemon=True).start()

    def check_license(self):
        try:
            self.data = self.backend.read()
        except Exception as e:
            return self.snack(f"❌ {e}")
        if self.data.get("maintenance"):
            return self.snack("🛠️ التطبيق في وضع الصيانة")
        if self.dev_id in self.data.get("delete_requests", []):
            return self.snack("🚫 الملف موقوف")
        self.data.setdefault("devices", {})[self.dev_id] = {"model": _device_model(), "ip": "0.0.0.0", "last_seen": datetime.datetime.now().isoformat()}
        threading.Thread(target=self.backend.write, args=(self.data,), daemon=True).start()
        for b in self.data.get("banned", []):
            if b.get("device_id") == self.dev_id: return self.snack("🚫 أنت محظور")
        licensed = False
        di = self.data["devices"].get(self.dev_id, {})
        if "sub_end" in di:
            try:
                if datetime.datetime.fromisoformat(di["sub_end"]) > datetime.datetime.now(): licensed = True
            except: pass
        if not licensed:
            for c, cd in self.data.get("codes", {}).items():
                if self.dev_id in cd.get("devices", {}):
                    try:
                        if datetime.datetime.fromisoformat(cd.get("expires","")) > datetime.datetime.now(): licensed = True; break
                    except: pass
        if licensed: Clock.schedule_once(lambda dt: self.go("main"))
        else: Clock.schedule_once(lambda dt: self.go("activation"))

    def do_send(self):
        phone = self.root.get_screen("phone").ids.phone_in.text.strip()
        if len(phone) < 10: return self.snack("❌ رقم غير صحيح")
        self.snack("📨 جاري الإرسال...")
        def work():
            ok, msg = self.api.send(phone); self.snack(msg)
            if ok: Clock.schedule_once(lambda dt: self.go("otp"))
        threading.Thread(target=work, daemon=True).start()

    def do_verify(self):
        code = self.root.get_screen("otp").ids.otp_in.text.strip()
        if len(code) != 6: return self.snack("❌ كود غير صحيح")
        self.snack("⏳ جاري التحقق...")
        def work():
            ok, msg = self.api.verify(code); self.snack(msg)
            if not ok: return
            self.snack("⚡ جمع الكوينز...")
            ok2, msg2 = self.api.collect(); self.snack(msg2)
            if self.api.phone:
                sp = self.data.setdefault("saved_phones", [])
                if self.api.phone not in sp:
                    sp.append(self.api.phone)
                    self.backend.write(self.data)
            Clock.schedule_once(lambda dt: self.refresh_main())
        threading.Thread(target=work, daemon=True).start()

    def refresh_main(self):
        self.root.get_screen("main").ids.bal_lbl.text = str(self.api.bal)
        self.go("main")

    def load_saved_accounts(self):
        scr = self.root.get_screen("saved")
        scr.ids.saved_list.clear_widgets()
        saved = self.data.get("saved_phones", [])
        for p in saved:
            item = OneLineAvatarIconListItem(text=p, on_release=lambda x, ph=p: self.use_saved(ph))
            item.add_widget(IconLeftWidget(icon="account"))
            scr.ids.saved_list.add_widget(item)
        self.go("saved")

    def use_saved(self, phone):
        self.snack(f"📨 إرسال إلى {phone}...")
        def work():
            ok, msg = self.api.send(phone); self.snack(msg)
            if ok: Clock.schedule_once(lambda dt: self.go("otp"))
        threading.Thread(target=work, daemon=True).start()

    def check_admin(self):
        p = self.root.get_screen("admin_login").ids.admin_pass.text
        hashed_input = hashlib.sha256(p.encode()).hexdigest()
        if hashed_input == ADMIN_HASH:
            self.go("admin_panel")
            self.load_devices()
        else:
            self.snack("❌ كلمة سر خاطئة")

    def gen_code(self):
        days = self.root.get_screen("admin_codes").ids.code_days.text
        devs = self.root.get_screen("admin_codes").ids.code_devs.text
        try:
            days = int(days); devs = int(devs)
        except: return self.snack("❌ أدخل أرقام صحيحة")
        def work():
            try: d = self.backend.read()
            except Exception as e: return self.snack(f"❌ {e}")
            import random, string
            code = "FARES" + ''.join(random.choices(string.ascii_uppercase+string.digits, k=16))
            d.setdefault("codes", {})[code] = {
                "max_devices": devs, "devices": {},
                "created": datetime.datetime.now().isoformat(),
                "expires": (datetime.datetime.now()+datetime.timedelta(days=days)).isoformat()
            }
            if self.backend.write(d):
                Clock.schedule_once(lambda dt: self.snack(f"✅ الكود: {code}"))
            else:
                Clock.schedule_once(lambda dt: self.snack("❌ فشل الحفظ"))
        threading.Thread(target=work, daemon=True).start()

    def stop_all_codes(self):
        def work():
            try: d = self.backend.read()
            except: return self.snack("❌ فشل الاتصال")
            now = datetime.datetime.now().isoformat()
            for c in d.get("codes", {}):
                d["codes"][c]["expires"] = now
            if self.backend.write(d): Clock.schedule_once(lambda dt: self.snack("✅ تم إيقاف الكل"))
        threading.Thread(target=work, daemon=True).start()

    def load_devices(self):
        if not self.data: return
        scr = self.root.get_screen("admin_bans")
        scr.ids.devices_list.clear_widgets()
        for d_id, info in self.data.get("devices", {}).items():
            item = TwoLineAvatarIconListItem(text=info.get("model", "?"), secondary_text=info.get("ip", "?"))
            item.add_widget(IconLeftWidget(icon="cellphone"))
            scr.ids.devices_list.add_widget(item)

    def toggle_maintenance(self):
        def work():
            try: d = self.backend.read()
            except: return self.snack("❌ فشل الاتصال")
            d["maintenance"] = not d.get("maintenance", False)
            if self.backend.write(d):
                status = "مفعل" if d["maintenance"] else "متوقف"
                Clock.schedule_once(lambda dt: self.snack(f"✅ الصيانة: {status}"))
        threading.Thread(target=work, daemon=True).start()

if __name__ == "__main__":
    FaresGomeaApp().run()