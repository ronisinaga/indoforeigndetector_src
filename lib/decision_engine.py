import sys
from docx import Document
from docx.enum.text import WD_BREAK
import re
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import os

import fasttext

def resource_path(relative_path):
    """ Dapatkan path absolut ke resource, baik untuk dev maupun untuk PyInstaller exe """
    try:
        # PyInstaller membuat folder temp di _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# Path ke model fasttext yang sudah didownload
FASTTEXT_MODEL_PATH = r'data\models\lid.176.ftz'
KBBI_PATH = r"data\kbbi.txt"
SASTRAWI_PATH = r"data\kata-dasar.txt"
CUSTOM_PATH = r"data\custom.txt"

# Cek keberadaan model
if not os.path.exists(FASTTEXT_MODEL_PATH):
    raise FileNotFoundError(f"File model '{FASTTEXT_MODEL_PATH}' tidak ditemukan. Silakan download dari situs resmi FastText.")

# Load Model (Hanya sekali di awal agar cepat)
print("Loading FastText model...")
ft_model = fasttext.load_model(FASTTEXT_MODEL_PATH)
print("Model loaded.")

def load_kbbi(path=KBBI_PATH):
    # Pastikan file kbbi.txt ada, atau ganti dengan set kata manual untuk testing
    try:
        with open(path, "r", encoding="utf-8") as f:
            return set(w.strip().lower() for w in f.readlines())
    except FileNotFoundError:
        print(f"Warning: File {path} tidak ditemukan. Menggunakan set kosong.")
        return set()

def load_custom(path=CUSTOM_PATH):
    # Pastikan file kbbi.txt ada, atau ganti dengan set kata manual untuk testing
    try:
        with open(path, "r", encoding="utf-8") as f:
            return set(w.strip().lower() for w in f.readlines())
    except FileNotFoundError:
        print(f"Warning: File {path} tidak ditemukan. Menggunakan set kosong.")
        return set()

kbbi_words = load_kbbi()

factory = StemmerFactory()
factory.dictionary = SASTRAWI_PATH
stemmer = factory.create_stemmer()

def is_indonesian(word):
    custom_words = load_custom()
    if word.lower() in custom_words:
        return True
    base = stemmer.stem(word.lower())
    if base in kbbi_words:
        return True
    
    # Gunakan ini jika kata tidak ada di KBBI (misal typo dikit atau kata baru)
    # FastText memprediksi label, misal: ('__label__id',)
    # FastText kadang kurang akurat untuk 1 kata pendek, jadi kita pakai threshold
    try:
        predictions = ft_model.predict(word, k=1) 
        label = predictions[0][0]
        confidence = predictions[1][0]
        
        # __label__id adalah kode untuk Indonesia
        if label == '__label__id':
            # Opsional: Bisa tambah syarat confidence > 0.5 jika mau lebih ketat
            return True 
        else:
            # Jika FastText yakin ini __label__en (Inggris), maka return False
            return False
    except:
        # Fallback jika error (misal karakter aneh)
        return False
    
# --- 1. CONSOLIDATE RUNS (PENYATU PECAHAN) ---
def consolidate_runs(paragraph):
    """
    Menyatukan run yang bersebelahan jika memiliki format yang sama persis.
    Ini memperbaiki kata 'payudara' yang terpecah jadi 'payu' + 'dara'.
    """
    if len(paragraph.runs) < 2:
        return

    # Kita iterasi dari belakang ke depan agar aman saat menghapus
    i = len(paragraph.runs) - 2
    while i >= 0:
        current_run = paragraph.runs[i]
        next_run = paragraph.runs[i+1]

        # Cek apakah run ini aman untuk dimerge (bukan gambar/field)
        xml_curr = current_run._element.xml
        xml_next = next_run._element.xml
        
        is_special_curr = any(x in xml_curr for x in ['w:drawing', 'w:pict', 'w:fldChar', 'w:tab'])
        is_special_next = any(x in xml_next for x in ['w:drawing', 'w:pict', 'w:fldChar', 'w:tab'])

        if is_special_curr or is_special_next:
            i -= 1
            continue

        # Cek kesamaan Style/Format (Bold, Italic, Color, Font, Size)
        # Kita bandingkan properti dasar
        matches = (
            current_run.bold == next_run.bold and
            current_run.italic == next_run.italic and
            current_run.underline == next_run.underline and
            current_run.style == next_run.style and
            current_run.font.name == next_run.font.name and
            current_run.font.size == next_run.font.size and
            # Cek warna agak tricky, kita asumsikan jika object warnanya sama (atau sama2 None)
            str(current_run.font.color.rgb) == str(next_run.font.color.rgb)
        )

        if matches:
            # GABUNGKAN TEKS: Teks run berikutnya ditempel ke run saat ini
            current_run.text += next_run.text
            # Hapus run berikutnya dari XML paragraph
            paragraph._p.remove(next_run._element)
        
        i -= 1

def process(input_path, output_path, progress_callback=None,word_callback=None):
    doc = Document(input_path)
    total = len(doc.paragraphs)

    for i, para in enumerate(doc.paragraphs):
        consolidate_runs(para)
        original_runs_data = []

        # Cek apakah ini paragraf TOC (Daftar Isi)?
        is_toc = "TOC" in para.style.name or "Daftar Isi" in para.style.name

        # 1. ANALISIS SETIAP RUN
        for run in para.runs:
            xml_str = run._element.xml
            
            # --- DETEKSI ELEMEN SPESIAL ---
            # 1. Gambar
            has_image = ('w:drawing' in xml_str) or ('w:pict' in xml_str)
            # 2. Field Character (Bagian dari rumus TOC/Page Number)
            has_field = ('w:fldChar' in xml_str) or ('w:instrText' in xml_str)
            # 3. Tab (Titik-titik di daftar isi)
            has_tab = ('w:tab' in xml_str)
            
            # Deteksi Break
            break_type = None
            if 'w:type="page"' in xml_str:
                break_type = WD_BREAK.PAGE
            elif 'w:type="column"' in xml_str:
                break_type = WD_BREAK.COLUMN

            # KEPUTUSAN: Apakah run ini harus diawetkan (Preserved)?
            # Jika ada Gambar, ATAU (sedang di TOC DAN ada Field/Tab), maka jangan diutak-atik teksnya.
            should_preserve = has_image or (is_toc and (has_field or has_tab))

            if should_preserve:
                original_runs_data.append({
                    'type': 'preserved',
                    'element': run._element 
                })
            else:
                # Ini aman untuk diproses (Teks biasa)
                font_color_rgb = run.font.color.rgb if run.font.color and run.font.color.type == 1 else None
                
                original_runs_data.append({
                    'type': 'text_processable',
                    'text': run.text,
                    'bold': run.bold,
                    'italic': run.italic,
                    'underline': run.underline,
                    'strike': run.font.strike,
                    'superscript': run.font.superscript,
                    'subscript': run.font.subscript,
                    'font_name': run.font.name,
                    'font_size': run.font.size,
                    'color_rgb': font_color_rgb,
                    'style': run.style,
                    'break_type': break_type
                })

        # 2. HAPUS RUN LAMA
        for run in list(para.runs):
            para._p.remove(run._element)

        # 3. BANGUN ULANG
        for data in original_runs_data:
            
            # --- RESTORE ELEMENT UTUH (Gambar / Titik-titik TOC / Page Num) ---
            if data['type'] == 'preserved':
                para._p.append(data['element'])
                continue 

            # --- PROSES TEKS BIASA ---
            if not data['text'] and data['break_type']:
                r = para.add_run()
                r.add_break(data['break_type'])
                continue

            parts = re.findall(r'\w+|\W+', data['text'])

            for p in parts:
                new_run = para.add_run(p)
                
                # Restore Format
                new_run.bold = data['bold']
                new_run.underline = data['underline']
                new_run.font.strike = data['strike']
                new_run.font.superscript = data['superscript']
                new_run.font.subscript = data['subscript']
                
                if data['font_name']: new_run.font.name = data['font_name']
                if data['font_size']: new_run.font.size = data['font_size']
                if data['color_rgb']: new_run.font.color.rgb = data['color_rgb']
                if data['style']: new_run.style = data['style']

                # Logika Italic
                if data['italic']:
                    # Jika aslinya italic, biarkan italic
                    new_run.italic = True
                elif p.isalpha() and not is_indonesian(p):
                    # Jika bukan indo, italic
                    new_run.italic = True
                    # --- 2. KIRIM KATA SECARA REAL-TIME ---
                    if word_callback:
                        word_callback(p)  # Langsung lapor ke GUI detik ini juga!
                else:
                    # Default
                    new_run.italic = False

            # Restore Break di akhir run teks
            if data['break_type']:
                if para.runs:
                    para.runs[-1].add_break(data['break_type'])
                else:
                    para.add_run().add_break(data['break_type'])

        if progress_callback:
            percent = int((i + 1) / total * 100)
            progress_callback(percent)

    doc.save(output_path)
    print("Selesai. Gambar aman, Format aman, Page Break aman.")