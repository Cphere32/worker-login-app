import hashlib
import hmac
import json
import os
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

WEBHOOK_URL = "https://hook.eu1.make.com/8fk74z2mnauhsponljx3d1jo2bkp1xb7"
USERS_FILE = Path(__file__).parent / "users.json"
MAX_TRIES = 5


def check_password(name, password):
    if not USERS_FILE.exists():
        return False
    user = json.loads(USERS_FILE.read_text(encoding="utf-8")).get(name)
    if user is None:
        return False
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(user["salt"]), 600_000
    )
    return hmac.compare_digest(hashed.hex(), user["hash"])


def create_user(name, password):
    """ترجع False إذا الاسم مستخدم من قبل"""
    users = json.loads(USERS_FILE.read_text(encoding="utf-8")) if USERS_FILE.exists() else {}
    if name in users:
        return False
    salt = os.urandom(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    users[name] = {"salt": salt.hex(), "hash": hashed.hex()}
    USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
    return True


def signup_page():
    with st.form("signup_form"):
        name = st.text_input("اسم المستخدم").strip()
        password = st.text_input("كلمة المرور (8 حروف على الأقل)", type="password")
        confirm = st.text_input("أعد كلمة المرور", type="password")
        submitted = st.form_submit_button("إنشاء حساب")

    if submitted:
        if not name:
            st.error("اكتب اسم المستخدم")
        elif len(password) < 8:
            st.error("كلمة المرور قصيرة")
        elif password != confirm:
            st.error("كلمتا المرور غير متطابقتين")
        elif not create_user(name, password):
            st.error("الاسم مستخدم من قبل")
        else:
            st.success("تم إنشاء الحساب، ادخل من تبويب تسجيل الدخول")


def send_to_make(name):
    """يرسل الاسم والوقت فقط"""
    data = {"worker": name, "time": datetime.now().isoformat(timespec="seconds")}
    api_key = st.secrets.get("MAKE_API_KEY", "")
    headers = {"x-make-apikey": api_key} if api_key else {}
    try:
        requests.post(WEBHOOK_URL, json=data, headers=headers, timeout=10).raise_for_status()
    except requests.RequestException:
        st.toast("ما انحفظ الدخول في Make")


def login_page():
    tries = st.session_state.get("tries", 0)
    if tries >= MAX_TRIES:
        st.error("محاولات كثيرة غلط. حاول لاحقاً.")
        return

    with st.form("login_form"):
        name = st.text_input("اسم الموظف").strip()
        password = st.text_input("كلمة المرور", type="password")
        submitted = st.form_submit_button("تسجيل الدخول")

    if submitted:
        if check_password(name, password):
            st.session_state.user = name
            st.session_state.tries = 0
            send_to_make(name)
            st.rerun()
        else:
            st.session_state.tries = tries + 1
            st.error("الاسم أو كلمة المرور غير صحيحة")


def main_page():
    # حط محتوى موقعك هنا
    st.title(f"أهلاً {st.session_state.user} 👋")
    st.write("هذي صفحة الموقع.")

    if st.button("تسجيل الخروج"):
        del st.session_state.user
        st.rerun()


st.set_page_config(page_title="Worker Portal", page_icon="🔐")

if "user" in st.session_state:
    main_page()
else:
    st.markdown("## 🔐 بوابة الموقع")
    login_tab, signup_tab = st.tabs(["تسجيل الدخول", "إنشاء حساب"])
    with login_tab:
        login_page()
    with signup_tab:
        signup_page()
