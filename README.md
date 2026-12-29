# worker-login-app
# 🔐 AI Worker Login Portal

A secure employee login and attendance tracking web application built with **Python**, **Streamlit**, **Google Gemini API**, and **Make.com**.

## ✨ Features
- **Secure Authentication:** Password hashing using PBKDF2-HMAC-SHA256 with random salts and brute-force protection.
- **AI Welcome Experience:** Generates personalized welcome messages upon login using **Gemini 2.5 Flash**.
- **Automated Logging:** Sends login events and timestamps automatically via **Make.com Webhooks** to Google Sheets.

## 🚀 Setup & Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Add your `GEMINI_API_KEY` in secret.toml in make sure the file in streamlit file  and `WEBHOOK_URL` in `app.py`.
3. Run the app:
   ```bash
   streamlit run app.py
   ```
