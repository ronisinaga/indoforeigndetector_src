from ctypes import windll
import os
import tkinter as tk

try:
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

class About(tk.Toplevel):
    def __init__(self,parent):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.build_ui()
        self.load_data()
        self.center_to_parent(parent)
    
    def build_ui(self):
        self.title("Tentang Aplikasi")
        self.geometry("600x500")
        self.resizable(False,False)
        self.status_custom_text = tk.StringVar(value="Tentang Aplikasi...")
        container = tk.Frame(self)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        status_custom = tk.Label(self, textvariable=self.status_custom_text,
                              relief="sunken", anchor="w")
        status_custom.pack(side="bottom", fill="x")
        self.btn_close = tk.Button(self,text="Tutup",font=("Segoe UI", 11),command=self.tutup_window)
        self.btn_close.pack(side="bottom", padx=10, pady=(5,10),fill="x")
        title = tk.Label(container, text="Deteksi Bahasa Asing Dalam Dokumen",                 font=("Segoe UI", 16, "bold"))
        title.pack(pady=(0,10), anchor="w")
        self.content = tk.Label(container, text="",
                         font=("Segoe UI", 11),justify="left",wraplength=600)
        self.content.pack(anchor="w")
        self.content.bind("<Configure>", self.on_resize)
        self.about_path = r"data\about.txt"

    def on_resize(self,event):
        self.content.config(wraplength=event.width)

    def load_data(self):
        if os.path.exists(self.about_path):
            with open(self.about_path, "r", encoding="utf-8") as f:
                content = f.read()
                self.content.config(text=content)
    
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