import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
import pandas as pd
import mysql.connector
from mysql.connector import Error
import os
from sqlalchemy import create_engine

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'db_presensi'
}
# URI SQLAlchemy untuk MySQL menggunakan mysqlconnector
SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}/{DB_CONFIG['database']}"

# Inisiasi tampilan CustomTkinter
ctk.set_appearance_mode("Light")  # "Light" atau "Dark"
ctk.set_default_color_theme("dark-blue")  # tema dasar; akan ditimpa pada widget khusus jika perlu

class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Manajemen Presensi Mahasiswa")
        self.root.geometry("900x650")
        try:
            self.engine = create_engine(SQLALCHEMY_DATABASE_URI)
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membuat SQLAlchemy engine:\n{e}")
            self.engine = None

        # Frame utama dengan padding
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=10, fg_color="#ffe6f2")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Judul
        title_label = ctk.CTkLabel(self.main_frame, text="PRESENSI MAHASISWA", font=("Inter", 24, "bold"), text_color="#cc0066")
        title_label.pack(pady=(10, 20))

        # Frame input dan kontrol
        input_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="#fff0f5")
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        input_frame.columnconfigure((1,3), weight=1)

        # NPM
        label_npm = ctk.CTkLabel(input_frame, text="NPM:", font=("Inter", 12, "bold"))
        label_npm.grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        self.entry_npm = ctk.CTkEntry(input_frame, placeholder_text="Masukkan NPM")
        self.entry_npm.grid(row=0, column=1, sticky=tk.EW, padx=10, pady=5)

        # Nama
        label_nama = ctk.CTkLabel(input_frame, text="Nama:", font=("Inter", 12, "bold"))
        label_nama.grid(row=0, column=2, sticky=tk.W, padx=10, pady=5)
        self.entry_nama = ctk.CTkEntry(input_frame, placeholder_text="Masukkan Nama")
        self.entry_nama.grid(row=0, column=3, sticky=tk.EW, padx=10, pady=5)

        # Tanggal
        label_tanggal = ctk.CTkLabel(input_frame, text="Tanggal:", font=("Inter", 12, "bold"))
        label_tanggal.grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        self.date_tanggal = DateEntry(input_frame, date_pattern='yyyy-MM-dd')
        self.date_tanggal.grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)

        # Status Kehadiran
        label_status = ctk.CTkLabel(input_frame, text="Status Kehadiran:", font=("Inter", 12, "bold"))
        label_status.grid(row=1, column=2, sticky=tk.W, padx=10, pady=5)
        self.status_var = tk.StringVar()
        self.combo_status = ttk.Combobox(input_frame, textvariable=self.status_var, values=["Hadir", "Tidak Hadir", "Izin", "Sakit"], state='readonly')
        self.combo_status.grid(row=1, column=3, sticky=tk.EW, padx=10, pady=5)

        # Keterangan
        label_ket = ctk.CTkLabel(input_frame, text="Keterangan:", font=("Inter", 12, "bold"))
        label_ket.grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        self.entry_ket = ctk.CTkEntry(input_frame, placeholder_text="Keterangan (opsional)")
        self.entry_ket.grid(row=2, column=1, columnspan=3, sticky=tk.EW, padx=10, pady=5)

        # Tombol aksi
        btn_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="#ffe6f2")
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        btn_add = ctk.CTkButton(btn_frame, text="Tambah Data", fg_color="#ff66aa", hover_color="#ff4d94", command=self.add_data)
        btn_add.grid(row=0, column=0, padx=10, pady=5)
        btn_update = ctk.CTkButton(btn_frame, text="Update Data", fg_color="#ff66aa", hover_color="#ff4d94", command=self.update_data)
        btn_update.grid(row=0, column=1, padx=10, pady=5)
        btn_delete = ctk.CTkButton(btn_frame, text="Hapus Data", fg_color="#ff66aa", hover_color="#ff4d94", command=self.delete_data)
        btn_delete.grid(row=0, column=2, padx=10, pady=5)
        btn_refresh = ctk.CTkButton(btn_frame, text="Refresh Tabel", fg_color="#ff66aa", hover_color="#ff4d94", command=self.load_data)
        btn_refresh.grid(row=0, column=3, padx=10, pady=5)
        btn_download = ctk.CTkButton(btn_frame, text="Download Data", fg_color="#ff66aa", hover_color="#ff4d94", command=self.download_data)
        btn_download.grid(row=0, column=4, padx=10, pady=5)

        # Frame filter interaktif
        filter_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="#fff0f5")
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        label_filter_nama = ctk.CTkLabel(filter_frame, text="Filter Nama:", font=("Inter", 12))
        label_filter_nama.grid(row=0, column=0, padx=10, pady=5)
        self.filter_nama_var = tk.StringVar()
        entry_filter_nama = ctk.CTkEntry(filter_frame, placeholder_text="Cari berdasarkan nama", textvariable=self.filter_nama_var)
        entry_filter_nama.grid(row=0, column=1, padx=10, pady=5)
        entry_filter_nama.bind('<KeyRelease>', lambda e: self.apply_filter())
        label_filter_tgl = ctk.CTkLabel(filter_frame, text="Filter Tanggal:", font=("Inter", 12))
        label_filter_tgl.grid(row=0, column=2, padx=10, pady=5)
        self.filter_date = DateEntry(filter_frame, date_pattern='yyyy-MM-dd')
        self.filter_date.grid(row=0, column=3, padx=10, pady=5)
        btn_filter_date = ctk.CTkButton(filter_frame, text="Filter", fg_color="#ff66aa", hover_color="#ff4d94", command=self.apply_filter)
        btn_filter_date.grid(row=0, column=4, padx=10, pady=5)
        btn_clear_filter = ctk.CTkButton(filter_frame, text="Hapus Filter", fg_color="#ff66aa", hover_color="#ff4d94", command=self.clear_filter)
        btn_clear_filter.grid(row=0, column=5, padx=10, pady=5)

        # Frame tabel
        table_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="#ffe6f2")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tree = ttk.Treeview(table_frame, columns=("npm","nama","tanggal","status_kehadiran","keterangan"), show='headings')
        for col in ("npm","nama","tanggal","status_kehadiran","keterangan"):
            self.tree.heading(col, text=col.replace('_',' ').title())
            self.tree.column(col, anchor=tk.CENTER)
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<ButtonRelease-1>", self.on_row_select)

        self.df_cache = pd.DataFrame()
        self.create_database()
        self.create_table()
        self.load_data()

    def create_database(self):
        try:
            temp_cfg = DB_CONFIG.copy()
            temp_cfg.pop('database')
            db = mysql.connector.connect(**temp_cfg)
            cursor = db.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        except Error as e:
            messagebox.showerror("Error", f"Gagal membuat database:\n{e}")
        finally:
            try: cursor.close(); db.close()
            except: pass

    def create_table(self):
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()
            # Buat tabel jika belum ada, npm sebagai BIGINT
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS presensi (
                    npm BIGINT,
                    nama VARCHAR(255),
                    tanggal DATE,
                    status_kehadiran VARCHAR(50),
                    keterangan TEXT,
                    PRIMARY KEY (npm, tanggal)
                )
            """
            )
            conn.commit()
            # Pastikan kolom npm Tipe BIGINT
            try:
                cursor.execute("ALTER TABLE presensi MODIFY COLUMN npm BIGINT")
            except:
                pass
            # Pastikan composite primary key (drop PK jika berbeda)
            try:
                cursor.execute("ALTER TABLE presensi DROP PRIMARY KEY")
            except:
                pass
            try:
                cursor.execute("ALTER TABLE presensi ADD PRIMARY KEY (npm, tanggal)")
            except:
                pass
            conn.commit()
        except Error as e:
            messagebox.showerror("Error", f"Gagal membuat/memperbarui tabel:\n{e}")
        finally:
            try: cursor.close(); conn.close()
            except: pass

    def connect_db(self):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Error as e:
            messagebox.showerror("Error", f"Gagal koneksi ke database:\n{e}")
            return None

    def load_data(self):
        query = "SELECT npm, nama, tanggal, status_kehadiran, keterangan FROM presensi ORDER BY tanggal, npm"
        try:
            if self.engine:
                df = pd.read_sql(query, self.engine)
            else:
                conn = self.connect_db()
                if not conn: return
                cursor = conn.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                cols = [desc[0] for desc in cursor.description]
                df = pd.DataFrame(rows, columns=cols)
                cursor.close(); conn.close()
            self.df_cache = df.copy()
            for row in self.tree.get_children(): self.tree.delete(row)
            for _, row in df.iterrows():
                self.tree.insert('', tk.END, values=(row['npm'], row['nama'], row['tanggal'], row['status_kehadiran'], row['keterangan']))
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat data:\n{e}")

    def add_data(self):
        npm_str = self.entry_npm.get().strip()
        try:
            npm_int = int(npm_str)
        except ValueError:
            messagebox.showwarning("Peringatan", "NPM harus berupa angka tanpa huruf atau karakter lain!")
            return
        nama = self.entry_nama.get().strip()
        tanggal = self.date_tanggal.get_date().strftime('%Y-%m-%d')
        status = self.status_var.get().strip()
        ket = self.entry_ket.get().strip()
        if not (npm_str and nama and status):
            messagebox.showwarning("Peringatan", "NPM, Nama, Tanggal, dan Status harus diisi!")
            return
        conn = self.connect_db()
        if not conn: return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM presensi WHERE npm=%s AND tanggal=%s", (npm_int, tanggal))
            cnt = cursor.fetchone()[0]
            if cnt > 0:
                messagebox.showerror("Error", f"Data dengan NPM {npm_int} dan tanggal {tanggal} sudah ada di database!")
                return
            cursor.execute("INSERT INTO presensi (npm,nama,tanggal,status_kehadiran,keterangan) VALUES (%s,%s,%s,%s,%s)",
                           (npm_int, nama, tanggal, status, ket))
            conn.commit()
            messagebox.showinfo("Sukses", "Data berhasil ditambahkan!")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menambah data:\n{e}")
        finally:
            cursor.close(); conn.close()

    def update_data(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih data terlebih dahulu untuk di-update")
            return
        old_vals = self.tree.item(selected[0], 'values')
        npm_old, _, tanggal_old, _, _ = old_vals
        npm_str = self.entry_npm.get().strip()
        try:
            npm_int = int(npm_str)
        except ValueError:
            messagebox.showwarning("Peringatan", "NPM harus berupa angka tanpa huruf atau karakter lain!")
            return
        nama = self.entry_nama.get().strip()
        tanggal = self.date_tanggal.get_date().strftime('%Y-%m-%d')
        status = self.status_var.get().strip()
        ket = self.entry_ket.get().strip()
        if not (npm_str and nama and status):
            messagebox.showwarning("Peringatan", "NPM, Nama, Tanggal, dan Status harus diisi!")
            return
        conn = self.connect_db()
        if not conn: return
        cursor = conn.cursor()
        try:
            if (str(npm_old) != str(npm_int)) or (str(tanggal_old) != tanggal):
                cursor.execute("SELECT COUNT(*) FROM presensi WHERE npm=%s AND tanggal=%s", (npm_int, tanggal))
                cnt = cursor.fetchone()[0]
                if cnt > 0:
                    messagebox.showerror("Error", f"Tidak dapat update: NPM {npm_int} dan tanggal {tanggal} sudah ada di database.")
                    return
                cursor.execute("DELETE FROM presensi WHERE npm=%s AND tanggal=%s", (int(npm_old), tanggal_old))
                cursor.execute("INSERT INTO presensi (npm,nama,tanggal,status_kehadiran,keterangan) VALUES (%s,%s,%s,%s,%s)",
                               (npm_int, nama, tanggal, status, ket))
            else:
                cursor.execute("UPDATE presensi SET nama=%s, status_kehadiran=%s, keterangan=%s WHERE npm=%s AND tanggal=%s",
                               (nama, status, ket, npm_int, tanggal))
            conn.commit()
            messagebox.showinfo("Sukses", "Data berhasil diupdate!")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal update data:\n{e}")
        finally:
            cursor.close(); conn.close()

    def delete_data(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih data terlebih dahulu untuk dihapus")
            return
        npm, nama, tanggal, _, _ = self.tree.item(selected[0], 'values')
        if messagebox.askyesno("Konfirmasi", f"Hapus presensi {nama} (NPM {npm}) tanggal {tanggal}?" ):
            conn = self.connect_db()
            if not conn: return
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM presensi WHERE npm=%s AND tanggal=%s", (int(npm), tanggal))
                conn.commit()
                messagebox.showinfo("Sukses", "Data berhasil dihapus")
                self.load_data()
                self.clear_inputs()
            except Exception as e:
                messagebox.showerror("Error", f"Gagal hapus data:\n{e}")
            finally:
                cursor.close(); conn.close()

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected: return
        npm, nama, tanggal, status, ket = self.tree.item(selected[0], 'values')
        self.entry_npm.delete(0, tk.END); self.entry_npm.insert(0, npm)
        self.entry_nama.delete(0, tk.END); self.entry_nama.insert(0, nama)
        try: self.date_tanggal.set_date(tanggal)
        except: pass
        self.status_var.set(status)
        self.entry_ket.delete(0, tk.END); self.entry_ket.insert(0, ket)

    def apply_filter(self):
        df = self.df_cache.copy()
        name_filter = self.filter_nama_var.get().strip().lower()
        if name_filter:
            df = df[df['nama'].str.lower().str.contains(name_filter)]
        try:
            date_val = self.filter_date.get_date().strftime('%Y-%m-%d')
            df = df[df['tanggal'].astype(str) == date_val]
        except: pass
        for row in self.tree.get_children(): self.tree.delete(row)
        for _, row in df.iterrows():
            self.tree.insert('', tk.END, values=(row['npm'], row['nama'], row['tanggal'], row['status_kehadiran'], row['keterangan']))

    def clear_filter(self):
        self.filter_nama_var.set("")
        try: self.filter_date.set_date('')
        except: pass
        self.load_data()

    def clear_inputs(self):
        self.entry_npm.delete(0, tk.END)
        self.entry_nama.delete(0, tk.END)
        try: self.date_tanggal.set_date('')
        except: pass
        self.status_var.set("")
        self.entry_ket.delete(0, tk.END)

    def download_data(self):
        query = "SELECT npm, nama, tanggal, status_kehadiran, keterangan FROM presensi ORDER BY tanggal, npm"
        try:
            if self.engine:
                df = pd.read_sql(query, self.engine)
            else:
                conn = self.connect_db()
                if not conn: return
                cursor = conn.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                cols = [desc[0] for desc in cursor.description]
                df = pd.DataFrame(rows, columns=cols)
                cursor.close(); conn.close()
            path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel file', '*.xlsx'), ('CSV file', '*.csv')])
            if path:
                _, ext = os.path.splitext(path)
                ext = ext.lower()
                if ext == '.xlsx':
                    with pd.ExcelWriter(path, engine='xlsxwriter') as writer:
                        sheet_name = 'Presensi'
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                        workbook = writer.book
                        worksheet = writer.sheets[sheet_name]
                        header_format = workbook.add_format({'bold': True, 'bg_color': '#FF99CC', 'border': 1, 'align': 'center'})
                        for col_num, value in enumerate(df.columns.values):
                            worksheet.write(0, col_num, value, header_format)
                        cell_format = workbook.add_format({'border': 1, 'text_wrap': True, 'valign': 'top'})
                        for i, col in enumerate(df.columns):
                            series = df[col].astype(str)
                            max_length = series.map(len).max() if not series.empty else 0
                            header_length = len(str(col))
                            width = max(max_length, header_length) + 2
                            worksheet.set_column(i, i, width, cell_format)
                    messagebox.showinfo("Sukses", f"Data berhasil disimpan di {path}")
                else:
                    df.to_csv(path, index=False, sep=';', encoding='utf-8-sig')
                    messagebox.showinfo("Sukses", f"Data berhasil disimpan di {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mendownload data:\n{e}")

if __name__ == '__main__':
    root = ctk.CTk()
    app = AttendanceApp(root)
    root.mainloop()