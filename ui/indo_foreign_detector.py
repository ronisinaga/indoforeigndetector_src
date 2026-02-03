import os
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from tkinter import font
from lib import decision_engine
import threading
from tkinter import scrolledtext
from ui.custom_dictionary import CustomDictionary
from ui.about import About
from ui.about_founder import AboutFounder
from ctypes import windll

try:
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

ICON_PATH = r"assets\logo.ico"

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title_font = font.Font(family="Segoe UI", size=16, weight="bold")
        self.label_font = font.Font(family="Segoe UI", size=11)
        self.button_font = font.Font(family="Segoe UI", size=11)
        self.title("Deteksi Bahasa Asing Dalam Dokumen")
        self.geometry("1024x600")
        self.resizable(False,False)

        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.word_count_var = tk.StringVar()
        self.custom_dict_path = r"data\custom.txt"

        self.status_text = tk.StringVar(value="Deteksi Bahasa Asing Dalam Dokumen...")
        self.status_custom_text = tk.StringVar(value="Kustom Kamus Kata...")
        self.progress = tk.IntVar(value=0)
        # Kita gunakan set() karena pencarian di set jauh lebih cepat daripada list
        self.unique_words_set = set()
        self.create_menu()
        self.build_ui()

    def reset_result(self):
        self.word_count_var.set("Jumlah Kata Asing Unik: 0")
        self.result_text_area.delete(1.0, tk.END)
        self.unique_words_set = set()

    # ================= MENU =================
    def create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        #file_menu.add_separator()
        file_menu.add_command(label="Keluar", command=self.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Kustom Kamus Bahasa", command=self.custom_indonesia_dictionary)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Tentang Aplikasi", command=self.about_application)
        help_menu.add_command(label="Tentang Pembuat Aplikasi", command=self.about_founder)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.config(menu=menubar)

    def custom_indonesia_dictionary(self):
        CustomDictionary(self)

    def about_application(self):
        About(self)

    def about_founder(self):
        AboutFounder(self)

    def show_about(self):
        messagebox.showinfo(
            "Tentang",
            "Aplikasi deteksi bahasa asing dalam dokumen\n"
            "FastText + Sastrawi\nVersi 1.0"
        )

    def build_ui(self):
        title = tk.Label(self, text="Deteksi Bahasa Asing Dalam Dokumen",
                         font=("Segoe UI", 16, "bold"))
        title.pack(pady=(1,1),padx=20, anchor="w")
        title = tk.Label(self, text="Mencari bahasa asing dalam dokumen dan mengubahnya menjadi italic secara otomatis",
                         font=("Segoe UI", 11))
        title.pack(pady=(0,5),padx=20, anchor="w")
        
        try:
            self.iconbitmap(ICON_PATH)
        except Exception as e:
            print(f"Warning: Icon tidak ditemukan di {ICON_PATH}")

        frame = tk.Frame(self)
        frame.pack(padx=20, pady=10, fill="x")

        tk.Label(frame, text="File Word:",font=self.label_font).grid(row=0, column=0, sticky="w")
        tk.Entry(frame, textvariable=self.input_path, width=72,font=self.label_font).grid(row=1, column=0,pady=15)
        tk.Button(frame, text="Browse", command=self.browse_file,font=self.button_font).grid(row=1, column=1,padx=10,pady=15)
        tk.Button(frame, text="Simpan dan Proses", command=self.process_file,font=self.button_font).grid(row=1, column=2,pady=15)
        
        self.progress_bar = ttk.Progressbar(self, variable=self.progress, maximum=100)
        #self.progress_bar.pack(fill="x", padx=20, pady=5)

        # Overlay label
        self.progress_label = tk.Label(
            self.progress_bar,
            text="0%",
            font=("Segoe UI", 10, "bold"),
            background=frame.cget("bg")
        )
        self.progress_label.place(relx=0.5, rely=0.5, anchor="center")

        # ============================================================
        # TAMBAHAN: 2 CONTAINER DI BAWAH PROGRESS BAR
        # ============================================================

        # Container 1: Menampilkan Jumlah Kata (Label)
        self.count_container = tk.Frame(self)
        self.count_container.pack(fill="x", padx=20, pady=(10, 5))
        
        self.lbl_result_count = tk.Label(self.count_container, 
                                         textvariable=self.word_count_var, 
                                         font=("Segoe UI", 11, "bold"),
                                         foreground="#d32f2f", # Merah tua agar terlihat jelas
                                         anchor="w")
        self.lbl_result_count.pack(fill="x")

        # Container 2: Menampilkan TextArea (ScrolledText)
        self.text_container = tk.Frame(self)
        self.text_container.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        tk.Label(self.text_container, text="Daftar Kata Asing:", font=("Segoe UI", 10)).pack(anchor="w")
        
        self.result_text_area = scrolledtext.ScrolledText(
            self.text_container, 
            height=10, # Tinggi awal
            font=("Consolas", 10) # Font monospace agar rapi
        )
        self.result_text_area.pack(fill="both", expand=True)
        # Disable edit manual oleh user
        self.result_text_area.config(state="disabled")

        # Status Bar
        status_bar = tk.Label(self, textvariable=self.status_text,
                              relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")

    def update_progress(self, value):
        self.progress.set(value)
        self.progress_label.config(text=f"{value}%")
        self.update_idletasks()

    # Fungsi helper untuk update hasil ke GUI (dipanggil setelah proses selesai)
    def display_results(self, detected_words):
        # detected_words: list of string, misal ['upload', 'download', 'mouse']
        
        count = len(detected_words)
        self.word_count_var.set(f"Jumlah Kata Asing Ditemukan: {count}")
        
        # Masukkan ke text area
        self.result_text_area.config(state="normal") # Enable dulu biar bisa ditulis
        self.result_text_area.delete(1.0, tk.END)    # Hapus isi lama
        
        # Tulis kata-katanya, dipisah koma atau baris baru
        content = ", ".join(detected_words) 
        # Atau jika ingin per baris: content = "\n".join(detected_words)
        
        self.result_text_area.insert(tk.INSERT, content)
        self.result_text_area.config(state="disabled") # Disable lagi

    # 1. Buat fungsi KHUSUS untuk update GUI (ini jalan di Main Thread)
    def append_word_to_gui(self, word):
        # Update Text Area
        self.result_text_area.config(state="normal")
        self.result_text_area.insert(tk.END, word + "\n") # Tambah koma biar rapi
        self.result_text_area.see(tk.END) # Auto scroll ke paling bawah
        self.result_text_area.config(state="disabled")
        
        # Update Counter Jumlah Kata secara real-time
        current_text = self.word_count_var.get()
        # Ambil angka dari string "Jumlah Kata Asing Ditemukan: 5"
        try:
            current_count = int(current_text.split(": ")[-1])
        except:
            current_count = 0
            
        self.word_count_var.set(f"Jumlah Kata Asing Ditemukan: {current_count + 1}")

    def on_word_found(self, word):
        """
        Callback ini dipanggil oleh Engine setiap kali menemukan kata asing.
        Di sini kita lakukan FILTER UNIK.
        """
        # Bersihkan kata (hilangkan spasi)
        clean_word = word.strip()
        
        # --- PERBAIKAN 2: Cek apakah kata sudah ada di list/set ---
        # Kita gunakan .lower() agar "Online" dan "online" dianggap sama
        if clean_word.lower() not in self.unique_words_set:
            
            # Jika belum ada, tambahkan ke set
            self.unique_words_set.add(clean_word.lower())
            
            # Lalu suruh Main Thread untuk update GUI (Tampilkan & Hitung)
            self.after(0, self.append_word_to_gui, clean_word)
        
        # Jika sudah ada (else), abaikan saja.

    def run_engine(self):
        # NLP engine nanti dihubungkan di sini
        try:
            decision_engine.process(
                self.input_path.get(),
                self.output_path.get(),
                progress_callback=self.update_progress,
                word_callback=self.on_word_found
            )
            self.progress_bar.pack_forget()
            self.status_text.set("Selesai. File disimpan.")
            messagebox.showinfo("Sukses", "Dokumen berhasil diproses.")
        except Exception as e:
            self.progress_bar.pack_forget()
            self.status_text.set("Gagal.")
            messagebox.showerror("Error", str(e))

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Word Document", "*.docx")]
        )
        if file_path:
            self.input_path.set(file_path)

    def process_file(self):
        if not self.input_path.get():
            messagebox.showwarning("Peringatan", "Pilih file Word terlebih dahulu.")
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".docx",
            filetypes=[("Word Document", "*.docx")]
        )

        if not save_path:
            return

        self.output_path.set(save_path)
        self.progress_bar.pack(fill="x", padx=20, pady=15)
        # 1. Kosongkan Set (Daftar kata unik di memori)
        self.unique_words_set = set() 

        # 2. Kosongkan TextArea (Tampilan di layar)
        self.result_text_area.config(state="normal") # Buka kunci
        self.result_text_area.delete(1.0, tk.END)    # Hapus dari baris 1 sampai akhir
        self.result_text_area.config(state="disabled") # Kunci kembali

        # 3. Reset Label Jumlah Kata
        self.word_count_var.set("Jumlah Kata Asing Unik: 0")

        # 4. Reset Progress Bar
        self.progress.set(0)
        self.status_text.set("Memproses dokumen...")
        self.reset_result()
        thread = threading.Thread(target=self.run_engine)
        thread.start()
