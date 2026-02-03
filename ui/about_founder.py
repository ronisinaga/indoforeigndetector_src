from ctypes import windll
import os
import tkinter as tk

try:
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

FOUNDER_TEXT = """
Aplikasi ini dibuat oleh Roni F. Sinaga. Roni dapat dihubungi melalui email dragonif01@gmail.com. Saat ini Roni sedang mendalami machine learning, deep learning dan AI (Artificial Intelligence). Aplikasii ini dibangun sebagai salah satu cara roni dalam mengimplementasikan ilmu yang didapat.

Saat ini Roni butuh dukungan dari teman-teman pengguna aplikasi ini. Dukungan yang diharapkan bukan berupa sumbangan tetapi pemberian project yang bisa dikerjakan. Kalau bisa project yang berkaitan dengan machine learning, deep learning ataupun AI (Artificial Intelligence). Project pembuatan aplikasi seperti web, aplikasi desktop dan mobile application juga bisa
"""

class AboutFounder(tk.Toplevel):
    def __init__(self,parent):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.build_ui()
        self.center_to_parent(parent)
    
    def build_ui(self):
        self.title("Tentang Pembuat Aplikasi")
        self.geometry("600x500")
        self.resizable(False,False)
        self.status_custom_text = tk.StringVar(value="Tentang Pembuat Aplikasi...")
        container = tk.Frame(self)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        status_custom = tk.Label(self, textvariable=self.status_custom_text,
                              relief="sunken", anchor="w")
        status_custom.pack(side="bottom", fill="x")
        self.btn_close = tk.Button(self,text="Tutup",font=("Segoe UI", 11),command=self.tutup_window)
        self.btn_close.pack(side="bottom", padx=10, pady=(5,10),fill="x")
        self.content = tk.Label(container, text=FOUNDER_TEXT,
                         font=("Segoe UI", 11),justify="left",wraplength=600)
        self.content.pack(anchor="w")
        self.content.bind("<Configure>", self.on_resize)

    def on_resize(self,event):
        self.content.config(wraplength=event.width)

    def tutup_window(self):
        self.destroy()

    def center_to_parent(self, parent):
        self.update_idletasks()

        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_w = parent.winfo_width()
        parent_h = parent.winfo_height()

        win_w = self.winfo_width()
        win_h = self.winfo_height()

        x = parent_x + (parent_w // 2) - (win_w // 2)
        y = parent_y + (parent_h // 2) - (win_h // 2)

        self.geometry(f"+{x}+{y}")
