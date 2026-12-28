import tkinter as tk
from tkinter import ttk, messagebox

FILE = 'grades.txt'
students = []
shown = []
sort_column = 0
reverse_order = False


def read_grades():
    try:
        with open(FILE, encoding='utf-8') as f:
            for line in f:
                try:
                    name, mark = line.strip().rsplit(',', 1)
                    students.append([name, float(mark)])
                except ValueError:
                    continue
    except FileNotFoundError:
        pass


def save_grades():
    with open(FILE, 'w', encoding='utf-8') as f:
        for name, mark in students:
            f.write(f'{name},{mark}\n')


def show_grades(*args):
    table.delete(*table.get_children())
    shown.clear()
    word = search.get().lower()
    rows = list(enumerate(students))
    rows.sort(key=lambda row: row[1][sort_column], reverse=reverse_order)
    for i, (name, mark) in rows:
        if word in name.lower():
            shown.append(i)
            result = 'Pass' if mark >= 50 else 'Fail'
            table.insert('', 'end', iid=str(i), values=(name, mark, result), tags=('odd',) if len(shown) % 2 == 0 else ())
    marks = [s[1] for s in students]
    n = len(marks)
    average = round(sum(marks) / n, 2) if n else '-'
    highest = max(marks) if n else '-'
    passed = str(round(100 * sum(m >= 50 for m in marks) / n)) + '%' if n else '-'
    for label, value in zip(stat_values, (n, average, highest, passed)):
        label.config(text=str(value))


def sort_by(column):
    global sort_column, reverse_order
    if sort_column == column:
        reverse_order = not reverse_order
    else:
        sort_column = column
        reverse_order = False
    show_grades()


def get_details():
    name = name_box.get().strip()
    try:
        mark = float(mark_box.get())
    except ValueError:
        messagebox.showwarning('Grade', 'Enter a number')
        return None
    if not name or ',' in name or not 0 <= mark <= 100:
        messagebox.showwarning('Details', 'Enter a name without commas and a grade from 0 to 100')
        return None
    return [name, mark]


def finish():
    try:
        save_grades()
    except OSError as e:
        messagebox.showerror('Save', str(e))
        return
    name_box.delete(0, 'end')
    mark_box.delete(0, 'end')
    show_grades()


def add_student():
    row = get_details()
    if row:
        students.append(row)
        finish()


def update_student():
    selected = table.selection()
    if not selected:
        messagebox.showinfo('Student', 'Select a student first')
        return
    row = get_details()
    if row:
        students[int(selected[0])] = row
        finish()


def delete_student():
    selected = table.selection()
    if not selected:
        messagebox.showinfo('Student', 'Select a student first')
        return
    if messagebox.askyesno('Delete', 'Delete this student?'):
        students.pop(int(selected[0]))
        finish()


def select_student(event):
    selected = table.selection()
    if selected:
        name, mark = students[int(selected[0])]
        name_box.delete(0, 'end')
        name_box.insert(0, name)
        mark_box.delete(0, 'end')
        mark_box.insert(0, str(mark))



read_grades()
root = tk.Tk()
root.title("Student Grade Manager")
root.geometry("1080x680")
root.minsize(900, 570)
root.configure(bg="#f1f5f9")

BG = "#f1f5f9"
NAVY = "#17263c"
BLUE = "#2563eb"
WHITE = "#ffffff"
MUTED = "#64748b"
INK = "#17263c"
BORDER = "#dce4ee"
font = ("Segoe UI", 11)
style = ttk.Style(root)
style.theme_use("clam")
style.configure("TEntry", padding=9, fieldbackground=WHITE, foreground=INK)
style.configure("Grades.Treeview", background=WHITE, fieldbackground=WHITE,
                foreground=INK, rowheight=39, font=font, borderwidth=0)
style.configure("Grades.Treeview.Heading", background="#e8eef7", foreground=INK,
                font=("Segoe UI", 10, "bold"), padding=10, relief="flat")
style.map("Grades.Treeview", background=[("selected", BLUE)], foreground=[("selected", WHITE)])
style.map("Grades.Treeview.Heading", background=[("active", "#dbeafe")])

def label(parent, text, size=11, color=INK, bg=WHITE, bold=False):
    return tk.Label(parent, text=text, font=("Segoe UI", size, "bold" if bold else "normal"),
                    fg=color, bg=bg, anchor="w")

def action(parent, text, command, bg=BLUE, fg=WHITE):
    return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                     activebackground=bg, activeforeground=fg, relief="flat",
                     bd=0, cursor="hand2", font=("Segoe UI", 10, "bold"),
                     padx=14, pady=10)

header = tk.Frame(root, bg=NAVY, padx=26, pady=19)
header.pack(fill="x")
label(header, "GRADEBOOK", 10, "#93c5fd", NAVY, True).pack(anchor="w")
label(header, "Student Grade Manager", 23, WHITE, NAVY, True).pack(anchor="w")
label(header, "Manage student records and track class performance", 10, "#cbd5e1", NAVY).pack(anchor="w")

body = tk.Frame(root, bg=BG, padx=22, pady=16)
body.pack(fill="both", expand=True)
metrics = tk.Frame(body, bg=BG)
metrics.pack(fill="x", pady=(0, 16))
stat_values = []
for i, title in enumerate(("Total students", "Average grade", "Highest grade", "Pass rate")):
    metrics.columnconfigure(i, weight=1, uniform="metrics")
    tile = tk.Frame(metrics, bg=WHITE, padx=14, pady=9, highlightbackground=BORDER, highlightthickness=1)
    tile.grid(row=0, column=i, sticky="nsew", padx=(0, 8) if i < 3 else 0)
    label(tile, title, 10, MUTED).pack(anchor="w")
    value = label(tile, "-", 20, BLUE, WHITE, True)
    value.pack(anchor="w")
    stat_values.append(value)

workspace = tk.Frame(body, bg=BG)
workspace.pack(fill="both", expand=True)
left = tk.Frame(workspace, bg=WHITE, padx=18, pady=16, highlightbackground=BORDER, highlightthickness=1)
left.pack(side="left", fill="y", padx=(0, 14))
label(left, "Student details", 15, INK, WHITE, True).pack(anchor="w", pady=(0, 12))
label(left, "Student name", 10, MUTED).pack(anchor="w")
name_box = ttk.Entry(left, width=23)
name_box.pack(fill="x", pady=(4, 12))
label(left, "Grade (0 - 100)", 10, MUTED).pack(anchor="w")
mark_box = ttk.Entry(left, width=23)
mark_box.pack(fill="x", pady=(4, 16))
action(left, "Add student", add_student).pack(fill="x", pady=3)
action(left, "Update selected", update_student, "#e2e8f0", INK).pack(fill="x", pady=3)
action(left, "Delete selected", delete_student, "#fee2e2", "#b91c1c").pack(fill="x", pady=3)
label(left, "Select a row to edit it.", 9, MUTED).pack(anchor="w", pady=(12, 0))

right = tk.Frame(workspace, bg=WHITE, padx=16, pady=16, highlightbackground=BORDER, highlightthickness=1)
right.pack(side="left", fill="both", expand=True)
label(right, "Student records", 15, INK, WHITE, True).pack(anchor="w")
label(right, "Search by name or click a column to sort.", 10, MUTED).pack(anchor="w", pady=(2, 10))
search = tk.StringVar()
ttk.Entry(right, textvariable=search).pack(fill="x", pady=(0, 12))
table_frame = tk.Frame(right, bg=WHITE)
table_frame.pack(fill="both", expand=True)
table = ttk.Treeview(table_frame, columns=("name", "grade", "result"), show="headings",
                     selectmode="browse", style="Grades.Treeview")
for i, col in enumerate(("name", "grade", "result")):
    table.heading(col, text=col.title(), command=lambda i=i: sort_by(i))
    table.column(col, width=200 if i == 0 else 85, minwidth=65, anchor="w" if i == 0 else "center")
table.tag_configure("odd", background="#f1f5f9")
table.pack(side="left", fill="both", expand=True)
scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
scroll.pack(side="right", fill="y")
table.configure(yscrollcommand=scroll.set)
table.bind("<<TreeviewSelect>>", select_student)
search.trace_add("write", show_grades)
show_grades()
root.mainloop()
