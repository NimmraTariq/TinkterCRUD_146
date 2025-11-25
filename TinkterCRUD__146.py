"""
TkinterCRUD_146_fixed.py
Full corrected Tkinter + SQLite CRUD app:
- Insert student scores (Biology, Physics, English)
- Predicts a study program (Medical / Engineering / Language) based on highest score
- Supports Create, Read, Update, Delete (CRUD)
- Shows records in a Treeview
- Database file: students_146.db
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

DB_FILENAME = "students_146.db"

def init_db():
    conn = sqlite3.connect(DB_FILENAME)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        biology REAL NOT NULL,
        physics REAL NOT NULL,
        english REAL NOT NULL,
        major TEXT NOT NULL
    );
    """)
    conn.commit()
    conn.close()

def predict_major(bio, phys, eng):
    # Determine the highest score; if tie, priority: Medical > Engineering > Language
    scores = {"Medical": bio, "Engineering": phys, "Language": eng}
    max_val = max(scores.values())
    candidates = [k for k, v in scores.items() if v == max_val]
    for p in ["Medical", "Engineering", "Language"]:
        if p in candidates:
            return p
    return "Undetermined"

class StudentApp:
    def __init__(self, root):
        self.root = root
        root.title("Tkinter CRUD - Student Scores (146)")
        root.geometry("960x540")
        root.resizable(False, False)

        # ---------- FORM FRAME ----------
        frm = ttk.Frame(root, padding=10)
        frm.pack(fill=tk.X)

        # ROW 0: Name + Predicted Major
        ttk.Label(frm, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.entry_name = ttk.Entry(frm, width=30)
        self.entry_name.grid(row=0, column=1, sticky=tk.W, padx=(6, 20))

        ttk.Label(frm, text="Predicted Major:").grid(row=0, column=2, sticky=tk.W, pady=4)
        self.var_major = tk.StringVar(value="")
        self.lbl_major = ttk.Label(frm, textvariable=self.var_major, font=("Segoe UI", 10, "bold"))
        self.lbl_major.grid(row=0, column=3, sticky=tk.W, padx=6)

        # ROW 1: Biology, Physics, English (equal spacing)
        # Use consistent padx for even spacing
        label_padx = (0, 6)
        entry_padx = (0, 20)

        ttk.Label(frm, text="Biology:").grid(row=1, column=0, sticky=tk.W, pady=4, padx=label_padx)
        self.entry_bio = ttk.Entry(frm, width=12)
        self.entry_bio.grid(row=1, column=1, sticky=tk.W, pady=4, padx=entry_padx)

        ttk.Label(frm, text="Physics:").grid(row=1, column=2, sticky=tk.W, pady=4, padx=label_padx)
        self.entry_phys = ttk.Entry(frm, width=12)
        self.entry_phys.grid(row=1, column=3, sticky=tk.W, pady=4, padx=entry_padx)

        ttk.Label(frm, text="English:").grid(row=1, column=4, sticky=tk.W, pady=4, padx=label_padx)
        self.entry_eng = ttk.Entry(frm, width=12)
        self.entry_eng.grid(row=1, column=5, sticky=tk.W, pady=4, padx=(6,0))

        # make sure columns 0..5 keep their natural sizes
        for c in range(6):
            frm.grid_columnconfigure(c, weight=0)

        # ---------- BUTTONS ----------
        btn_frame = ttk.Frame(root, padding=(10,6))
        btn_frame.pack(fill=tk.X)

        self.btn_submit = ttk.Button(btn_frame, text="Submit / Insert", command=self.add_record)
        self.btn_submit.grid(row=0, column=0, padx=6, pady=6)

        self.btn_predict = ttk.Button(btn_frame, text="Predict (Preview)", command=self.preview_prediction)
        self.btn_predict.grid(row=0, column=1, padx=6, pady=6)

        self.btn_update = ttk.Button(btn_frame, text="Update Selected", command=self.update_record)
        self.btn_update.grid(row=0, column=2, padx=6, pady=6)

        self.btn_delete = ttk.Button(btn_frame, text="Delete Selected", command=self.delete_record)
        self.btn_delete.grid(row=0, column=3, padx=6, pady=6)

        self.btn_clear = ttk.Button(btn_frame, text="Clear Fields", command=self.clear_fields)
        self.btn_clear.grid(row=0, column=4, padx=6, pady=6)

        # ---------- TREEVIEW ----------
        tree_frame = ttk.Frame(root, padding=(10,0,10,10))
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # Use descriptive, capitalized headings
        columns = ("id", "name", "biology", "physics", "english", "predicted_major")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=14)

        # Headings
        self.tree.heading("id", text="Id")
        self.tree.heading("name", text="Name")
        self.tree.heading("biology", text="Biology")
        self.tree.heading("physics", text="Physics")
        self.tree.heading("english", text="English")
        self.tree.heading("predicted_major", text="Predicted Major")

        # Column widths & anchors
        self.tree.column("id", width=50, anchor=tk.CENTER)
        self.tree.column("name", width=220, anchor=tk.W)
        self.tree.column("biology", width=110, anchor=tk.CENTER)
        self.tree.column("physics", width=110, anchor=tk.CENTER)
        self.tree.column("english", width=110, anchor=tk.CENTER)
        self.tree.column("predicted_major", width=150, anchor=tk.W)

        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # Initialize DB and load existing records
        init_db()
        self.load_records()

    # ---------- Helper functions ----------
    def get_form_values(self):
        name = self.entry_name.get().strip()
        try:
            bio = float(self.entry_bio.get().strip())
            phys = float(self.entry_phys.get().strip())
            eng = float(self.entry_eng.get().strip())
        except ValueError:
            raise ValueError("Please enter valid numeric scores for Biology, Physics, and English.")
        return name, bio, phys, eng

    def preview_prediction(self):
        try:
            _, bio, phys, eng = self.get_form_values()
        except ValueError as e:
            messagebox.showerror("Input error", str(e))
            return
        self.var_major.set(predict_major(bio, phys, eng))

    # ---------- CRUD ----------
    def add_record(self):
        try:
            name, bio, phys, eng = self.get_form_values()
        except ValueError as e:
            messagebox.showerror("Input error", str(e))
            return
        if not name:
            messagebox.showerror("Input error", "Name cannot be empty.")
            return

        major = predict_major(bio, phys, eng)
        conn = sqlite3.connect(DB_FILENAME)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO students (name, biology, physics, english, major) VALUES (?, ?, ?, ?, ?)",
            (name, bio, phys, eng, major)
        )
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Record added. Predicted major: {major}")
        self.clear_fields()
        self.load_records()

    def load_records(self):
        # Clear tree
        for r in self.tree.get_children():
            self.tree.delete(r)
        # Load from DB
        conn = sqlite3.connect(DB_FILENAME)
        cur = conn.cursor()
        cur.execute("SELECT id, name, biology, physics, english, major FROM students ORDER BY id ASC")
        rows = cur.fetchall()
        conn.close()
        # Insert rows into treeview, map major -> predicted_major column
        for row in rows:
            # row: (id, name, biology, physics, english, major)
            id_, name, bio, phys, eng, major = row
            self.tree.insert("", tk.END, values=(id_, name, bio, phys, eng, major))

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        # values correspond to: id, name, biology, physics, english, predicted_major
        self.entry_name.delete(0, tk.END)
        self.entry_name.insert(0, values[1])

        self.entry_bio.delete(0, tk.END)
        self.entry_bio.insert(0, values[2])

        self.entry_phys.delete(0, tk.END)
        self.entry_phys.insert(0, values[3])

        self.entry_eng.delete(0, tk.END)
        self.entry_eng.insert(0, values[4])

        self.var_major.set(values[5])

    def update_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select a record to update.")
            return

        record_id = self.tree.item(selected[0])["values"][0]

        try:
            name, bio, phys, eng = self.get_form_values()
        except ValueError as e:
            messagebox.showerror("Input error", str(e))
            return

        if not name:
            messagebox.showerror("Input error", "Name cannot be empty.")
            return

        major = predict_major(bio, phys, eng)

        conn = sqlite3.connect(DB_FILENAME)
        cur = conn.cursor()
        cur.execute("""
            UPDATE students
            SET name = ?, biology = ?, physics = ?, english = ?, major = ?
            WHERE id = ?
        """, (name, bio, phys, eng, major, record_id))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Record updated.")
        self.clear_fields()
        self.load_records()

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select a record to delete.")
            return

        record_id = self.tree.item(selected[0])["values"][0]
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected record?")
        if not confirm:
            return

        conn = sqlite3.connect(DB_FILENAME)
        cur = conn.cursor()
        cur.execute("DELETE FROM students WHERE id = ?", (record_id,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Deleted", "Record deleted.")
        self.clear_fields()
        self.load_records()

    def clear_fields(self):
        self.entry_name.delete(0, tk.END)
        self.entry_bio.delete(0, tk.END)
        self.entry_phys.delete(0, tk.END)
        self.entry_eng.delete(0, tk.END)
        self.var_major.set("")

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentApp(root)
    root.mainloop()
