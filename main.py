"""
main.py — Mohsen Studio
نقطة البداية للبرنامج
"""

import sys
import customtkinter as ctk

from database import initialize_database
from windows.login_window import LoginWindow
from windows.admin_dashboard import AdminDashboard
from windows.cashier_dashboard import CashierDashboard


class App:
    def __init__(self):
        # تهيئة قاعدة البيانات في أول تشغيل
        initialize_database()

        # النافذة الرئيسية (مخفية — بتشتغل كـ controller بس)
        self.root = ctk.CTk()
        self.root.withdraw()  # إخفاء النافذة الرئيسية

        self.login_window   = None
        self.dashboard      = None

        self._show_login()
        self.root.mainloop()

    # ─────────────────────────────────────────────────────────────────────────

    def _show_login(self):
        """فتح شاشة تسجيل الدخول"""
        if self.dashboard:
            self.dashboard.destroy()
            self.dashboard = None

        self.login_window = LoginWindow(on_login_success=self._on_login)
        self.login_window.protocol("WM_DELETE_WINDOW", self._on_close)
        self.login_window.mainloop()

    def _on_login(self, user: dict):
        """بعد تسجيل الدخول بنجاح — افتح الداشبورد المناسب"""
        self.login_window.destroy()

        role = user.get("role")

        if role == "admin":
            self.dashboard = AdminDashboard(
                parent=self.root,
                user=user,
                on_logout=self._show_login
            )
        elif role == "cashier":
            self.dashboard = CashierDashboard(
                parent=self.root,
                user=user,
                on_logout=self._show_login
            )
        else:
            self._show_login()

    def _on_close(self):
        """إغلاق البرنامج"""
        self.root.quit()
        sys.exit(0)


if __name__ == "__main__":
    App()
