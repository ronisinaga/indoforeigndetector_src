from ctypes import windll
import os
import tkinter as tk
from tkinter import messagebox
from tkinter import scrolledtext

try:
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

class CustomDictionary(tk.Toplevel):
    def __init__(self,parent):
        super().__init__(parent)
        self.title("Kamus Bahasa Indonesia Tambahan")
        self.geometry("600x500")
        self.resizable(False,False)
        self.transient(parent)
        self.grab_set()
        self.status_custom_text = tk.StringVar(value="Kamus Bahasa Indonesia Tambahan...")
        self.custom_dict_path = r"data\custom.txt"
        self.build_ui()
        self.load_data()
        self.center_to_parent(parent)

    def build_ui(self):
        # Status Bar
        status_custom = tk.Label(self, textvariable=self.status_custom_text,
                              relief="sunken", anchor="w")
        status_custom.pack(side="bottom", fill="x")
        # Tombol Simpan
        btn_save = tk.Button(self, text="Simpan Perubahan", command=self.save_custom_words, 
                             font=("Segoe UI", 10))
        btn_save.pack(side="bottom",fill="x", padx=10, pady=(5,10))

        # Label Instruksi
        lbl = tk.Label(self, text="Masukkan kata (satu per baris) bahasa indonesia:", 
                       font=("Segoe UI", 10), justify="left")
        lbl.pack(pady=10, padx=10, anchor="w")

        # Text Area untuk edit
        self.txt_area = scrolledtext.ScrolledText(self, font=("Segoe UI", 11))
        self.txt_area.pack(fill="both", expand=True, padx=10, pady=5)

    def load_data(self):
        if os.path.exists(self.custom_dict_path):
            with open(self.custom_dict_path, "r", encoding="utf-8") as f:
                content = f.read()
                self.txt_area.insert(1.0, content)
    
    # Fungsi Simpan Internal
    def save_custom_words(self):
        content = self.txt_area.get(1.0, tk.END).strip()
        with open(self.custom_dict_path, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("Tersimpan", "Kamus bahasa indonesia tambahan berhasil disimpan.", parent=self)
        self.destroy() # Tutup window setelah simpan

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