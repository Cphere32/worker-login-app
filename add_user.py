# يضيف موظف جديد: الاسم + كلمة المرور (تنحفظ مشفرة في users.json)
import getpass
import hashlib
import json
import os
from pathlib import Path

USERS_FILE = Path(__file__).parent / "users.json"

name = input("اسم الموظف: ").strip()
password = getpass.getpass("كلمة المرور (ما تظهر وأنت تكتب): ")

if not name or not password:
    raise SystemExit("الاسم وكلمة المرور مطلوبين")

users = json.loads(USERS_FILE.read_text(encoding="utf-8")) if USERS_FILE.exists() else {}

salt = os.urandom(16)
hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
users[name] = {"salt": salt.hex(), "hash": hashed.hex()}

USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
print("تمت إضافة الموظف:", name)
