import sqlite3
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import messagebox, ttk
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "reservas_aura.db"
SECTORS = ["Plaza Tralalero Tralala", "Fuente Ballerina Cappuccina", "Paseo Tung Tung Sahur", "Sector Bombardiro Crocodilo"]
HOURS = [f"{hour:02d}:00" for hour in range(8, 22)]
DURATIONS = ["1 hora", "2 horas", "3 horas"]
DURATION_HOURS = {"1 hora": 1, "2 horas": 2, "3 horas": 3}

class AuraReservationsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AURA 67 | Brainrot Italiano")
        self.root.geometry("1140x740")
        self.root.minsize(920, 640)
        self.root.configure(bg="#160d2b")
        self.connection = sqlite3.connect(DB_PATH)
        self.connection.row_factory = sqlite3.Row
        self.create_database()
        self.configure_styles()
        self.build_interface()
        self.refresh_reservations()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def create_database(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person TEXT NOT NULL,
                sector TEXT NOT NULL,
                reservation_date TEXT NOT NULL,
                start_hour INTEGER NOT NULL,
                duration INTEGER NOT NULL CHECK(duration BETWEEN 1 AND 3),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.connection.commit()

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=36, font=("Segoe UI", 10), background="#24163e", fieldbackground="#24163e", foreground="#f7edff", borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#3a1f58", foreground="#55f4e5", relief="flat")
        style.map("Treeview", background=[("selected", "#6c3db1")], foreground=[("selected", "#ffffff")])
        style.configure("TCombobox", padding=7, fieldbackground="#f7efff", background="#db61ed", foreground="#28113c", arrowcolor="#28113c")
        style.map("TCombobox", fieldbackground=[("readonly", "#f7efff")], selectbackground=[("readonly", "#f7efff")], selectforeground=[("readonly", "#28113c")])

    def build_interface(self):
        header = tk.Canvas(self.root, height=145, bg="#271044", highlightthickness=0)
        header.pack(fill="x")
        header.create_rectangle(0, 0, 2500, 145, fill="#271044", outline="")
        # Neon confetti, rings, and color blocks give the banner its arcade look.
        for x, color in [(0, "#ff3dbd"), (18, "#ffe54d"), (36, "#54f5df"), (54, "#a6ff4d"), (72, "#8a55ff")]:
            header.create_rectangle(x, 0, x + 9, 145, fill=color, outline="")
        for x, y, radius, color in [(870, 40, 32, "#ff48c4"), (1010, 105, 35, "#46f5da"), (790, 125, 16, "#fff05b"), (1090, 24, 20, "#a6ff4d"), (920, 115, 12, "#ff8b45")]:
            header.create_oval(x-radius, y-radius, x+radius, y+radius, outline=color, width=4)
        for x, y, glyph, color in [(740, 42, "✦", "#fff05b"), (960, 45, "✧", "#ff48c4"), (840, 105, "✦", "#46f5da"), (1060, 90, "✧", "#a6ff4d"), (705, 145, "✦", "#ff8b45")]:
            header.create_text(x, y, text=glyph, fill=color, font=("Segoe UI Symbol", 23, "bold"))
        header.create_text(38, 34, text="✦  AURA PLAZA  ✦     ITALIAN BRAINROT EDITION", anchor="w", fill="#54f5df", font=("Segoe UI", 10, "bold"))
        header.create_text(35, 90, text="FARMEA AURA", anchor="w", fill="#fff4ff", font=("Segoe UI", 31, "bold"))
        header.create_text(38, 133, text="RESERVÁ TU ESPACIO  ·  SUBÍ TU AURA  ·  67", anchor="w", fill="#ffe54d", font=("Segoe UI", 12, "bold"))
        header.create_text(637, 90, text="67", fill="#ff3dbd", font=("Segoe UI", 76, "bold"))

        content = tk.Frame(self.root, bg="#160d2b")
        content.pack(fill="both", expand=True, padx=32, pady=10)
        left = tk.Frame(content, bg="#2a1744", padx=18, pady=9, highlightbackground="#db61ed", highlightthickness=2)
        left.pack(side="left", fill="y", padx=(0, 20))
        left.configure(width=300)
        left.pack_propagate(False)
        tk.Label(left, text="✹ NUEVA RESERVA ✹", bg="#2a1744", fg="#ffe54d", font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0, 8))

        self.name_var = tk.StringVar()
        self.sector_var = tk.StringVar(value=SECTORS[0])
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.hour_var = tk.StringVar(value=HOURS[0])
        self.duration_var = tk.StringVar(value=DURATIONS[0])
        self.field(left, "Tu nombre", tk.Entry(left, textvariable=self.name_var, font=("Segoe UI", 10), relief="solid", bd=1))
        self.field(left, "Sector de la plaza", ttk.Combobox(left, textvariable=self.sector_var, values=SECTORS, state="readonly"))
        self.field(left, "Fecha (AAAA-MM-DD)", tk.Entry(left, textvariable=self.date_var, font=("Segoe UI", 10), relief="solid", bd=1))
        self.field(left, "Hora de inicio", ttk.Combobox(left, textvariable=self.hour_var, values=HOURS, state="readonly"))
        self.field(left, "Tiempo de farmeo", ttk.Combobox(left, textvariable=self.duration_var, values=DURATIONS, state="readonly"))
        tk.Button(left, text="✦  CONFIRMAR RESERVA  ✦", command=self.add_reservation, bg="#54f5df", fg="#211037", activebackground="#9affed", relief="flat", font=("Segoe UI", 10, "bold"), padx=12, pady=12, cursor="hand2").pack(fill="x", pady=(13, 8))
        tk.Label(left, text="Hasta 3 horas de farmeo.\nLos horarios ocupados se bloquean.", bg="#2a1744", fg="#dbbfe9", justify="left", font=("Segoe UI", 9)).pack(anchor="w", pady=(8, 0))

        right = tk.Frame(content, bg="#160d2b")
        right.pack(side="left", fill="both", expand=True)
        toolbar = tk.Frame(right, bg="#160d2b")
        toolbar.pack(fill="x", pady=(0, 12))
        tk.Label(toolbar, text="✦  RESERVAS PRÓXIMAS  ✦", bg="#160d2b", fg="#ff79d5", font=("Segoe UI", 15, "bold")).pack(side="left")
        self.count_label = tk.Label(toolbar, text="", bg="#160d2b", fg="#54f5df", font=("Segoe UI", 9, "bold"))
        self.count_label.pack(side="right", padx=6)

        table_frame = tk.Frame(right, bg="#24163e", highlightbackground="#54f5df", highlightthickness=2)
        table_frame.pack(fill="both", expand=True)
        columns = ("date", "time", "sector", "person", "duration")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        for col, title, width in [("date", "FECHA", 100), ("time", "HORA", 75), ("sector", "SECTOR", 160), ("person", "RESERVÓ", 130), ("duration", "DURACIÓN", 90)]:
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scrollbar.pack(side="right", fill="y", pady=8, padx=(0, 8))
        tk.Button(right, text="✖  CANCELAR RESERVA SELECCIONADA", command=self.cancel_reservation, bg="#ff65b8", fg="#301038", activebackground="#ff9ad0", relief="flat", font=("Segoe UI", 9, "bold"), padx=12, pady=10, cursor="hand2").pack(anchor="e", pady=(12, 0))
        tk.Label(right, text="Cada sector admite una reserva a la vez. Las reservas superpuestas se bloquean.", bg="#160d2b", fg="#b99dca", font=("Segoe UI", 9), wraplength=680).pack(anchor="w", pady=(13, 0))

    def field(self, parent, label, widget):
        tk.Label(parent, text=label.upper(), bg="#2a1744", fg="#a6ff4d", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))
        widget.pack(fill="x", ipady=3, pady=(0, 5))

    def add_reservation(self):
        person = self.name_var.get().strip()
        if not person:
            messagebox.showwarning("Falta tu nombre", "Ingresá tu nombre para guardar la reserva.", parent=self.root)
            return
        try:
            selected_date = date.fromisoformat(self.date_var.get().strip())
            if selected_date < date.today():
                raise ValueError
        except ValueError:
            messagebox.showwarning("Fecha no válida", "Usá una fecha de hoy en adelante con formato AAAA-MM-DD.", parent=self.root)
            return
        start = int(self.hour_var.get().split(":")[0])
        duration = DURATION_HOURS[self.duration_var.get()]
        if start + duration > 22:
            messagebox.showwarning("Horario fuera de servicio", "La plaza permite reservas hasta las 22:00. Elegí una hora o duración menor.", parent=self.root)
            return
        end = start + duration
        overlap = self.connection.execute("""
            SELECT 1 FROM reservations
            WHERE sector = ? AND reservation_date = ?
              AND start_hour < ? AND start_hour + duration > ?
            LIMIT 1
        """, (self.sector_var.get(), selected_date.isoformat(), end, start)).fetchone()
        if overlap:
            messagebox.showerror("Ese espacio ya está reservado", "El sector elegido tiene una reserva que se cruza con ese horario. Probá otro horario o sector.", parent=self.root)
            return
        self.connection.execute("INSERT INTO reservations (person, sector, reservation_date, start_hour, duration) VALUES (?, ?, ?, ?, ?)", (person, self.sector_var.get(), selected_date.isoformat(), start, duration))
        self.connection.commit()
        self.name_var.set("")
        self.refresh_reservations()
        messagebox.showinfo("¡Reserva confirmada!", f"{person}, tu espacio en {self.sector_var.get()} quedó reservado para el {selected_date.strftime('%d/%m/%Y')} a las {start:02d}:00.", parent=self.root)

    def refresh_reservations(self):
        for item in self.table.get_children():
            self.table.delete(item)
        rows = self.connection.execute("SELECT * FROM reservations WHERE reservation_date >= ? ORDER BY reservation_date, start_hour", (date.today().isoformat(),)).fetchall()
        for row in rows:
            self.table.insert("", "end", iid=str(row["id"]), values=(datetime.strptime(row["reservation_date"], "%Y-%m-%d").strftime("%d/%m/%Y"), f"{row['start_hour']:02d}:00", row["sector"], row["person"], f"{row['duration']} h"))
        self.count_label.config(text=f"{len(rows)} reserva{'s' if len(rows) != 1 else ''}")

    def cancel_reservation(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Seleccioná una reserva", "Elegí una fila de la lista para cancelar.", parent=self.root)
            return
        row = self.connection.execute("SELECT person, sector FROM reservations WHERE id = ?", (int(selected[0]),)).fetchone()
        if row and messagebox.askyesno("Cancelar reserva", f"¿Querés cancelar la reserva de {row['person']} en {row['sector']}?", parent=self.root):
            self.connection.execute("DELETE FROM reservations WHERE id = ?", (int(selected[0]),))
            self.connection.commit()
            self.refresh_reservations()

    def close(self):
        self.connection.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    AuraReservationsApp(root)
    root.mainloop()
