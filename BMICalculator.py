import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Database setup
conn = sqlite3.connect('bmi_data.db')
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT NOT NULL,
    weight REAL NOT NULL,
    height REAL NOT NULL,
    bmi REAL NOT NULL,
    category TEXT NOT NULL,
    timestamp TEXT NOT NULL
)
''')
conn.commit()

# BMI calculation and categorization
def calculate_bmi(weight, height):
    return weight / ((height/100) ** 2)

def categorize_bmi(bmi):
    if bmi < 18.5:
        return 'Underweight'
    elif 18.5 <= bmi < 25:
        return 'Normal weight'
    elif 25 <= bmi < 30:
        return 'Overweight'
    else:
        return 'Obesity'

# Main Application
def submit_record():
    user = user_var.get().strip()
    try:
        weight = float(weight_var.get())
        height = float(height_var.get())
    except ValueError:
        messagebox.showerror('Invalid input', 'Please enter numeric values for weight and height.')
        return
    if not user or weight <= 0 or height <= 0:
        messagebox.showerror('Invalid input', 'Please provide valid user name, weight and height.')
        return

    bmi = calculate_bmi(weight, height)
    category = categorize_bmi(bmi)
    timestamp = datetime.datetime.now().isoformat()

    c.execute('INSERT INTO records (user, weight, height, bmi, category, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
              (user, weight, height, bmi, category, timestamp))
    conn.commit()

    result_var.set(f"BMI: {bmi:.2f} ({category})")
    update_user_list()

# History and trend visualization
def update_user_list():
    users = [row[0] for row in c.execute('SELECT DISTINCT user FROM records')]
    user_combo['values'] = users

def show_history(event=None):
    selected = user_combo.get()
    if not selected:
        return
    rows = c.execute('SELECT timestamp, weight, height, bmi, category FROM records WHERE user=? ORDER BY timestamp', (selected,)).fetchall()
    for i in tree.get_children():
        tree.delete(i)
    for row in rows:
        tree.insert('', tk.END, values=row)
    timestamps = [datetime.datetime.fromisoformat(r[0]) for r in rows]
    bmis = [r[3] for r in rows]
    fig = Figure(figsize=(5,3))
    ax = fig.add_subplot(111)
    ax.plot(timestamps, bmis, marker='o')
    ax.set_title('BMI Trend')
    ax.set_xlabel('Date')
    ax.set_ylabel('BMI')
    fig.autofmt_xdate()
    canvas = FigureCanvasTkAgg(fig, master=history_frame)
    canvas.get_tk_widget().grid(row=2, column=0, columnspan=2, padx=10, pady=10)
    canvas.draw()

# UI Setup
def setup_ui(root):
    global history_frame, user_combo, tree

    tab_control = ttk.Notebook(root)
    calc_frame = ttk.Frame(tab_control)
    history_frame = ttk.Frame(tab_control)

    tab_control.add(calc_frame, text='Calculate BMI')
    tab_control.add(history_frame, text='History')
    tab_control.pack(expand=1, fill='both')

    # Calculate tab
    ttk.Label(calc_frame, text='User Name:').grid(row=0, column=0, pady=5, sticky='e')
    ttk.Entry(calc_frame, textvariable=user_var).grid(row=0, column=1, pady=5)
    ttk.Label(calc_frame, text='Weight (kg):').grid(row=1, column=0, pady=5, sticky='e')
    ttk.Entry(calc_frame, textvariable=weight_var).grid(row=1, column=1, pady=5)
    ttk.Label(calc_frame, text='Height (cm):').grid(row=2, column=0, pady=5, sticky='e')
    ttk.Entry(calc_frame, textvariable=height_var).grid(row=2, column=1, pady=5)
    ttk.Button(calc_frame, text='Submit', command=submit_record).grid(row=3, column=0, columnspan=2, pady=10)
    ttk.Label(calc_frame, textvariable=result_var, font=('Arial', 12, 'bold')).grid(row=4, column=0, columnspan=2)

    # History tab
    ttk.Label(history_frame, text='Select User:').grid(row=0, column=0, pady=5, sticky='e')
    user_combo = ttk.Combobox(history_frame, textvariable=tk.StringVar())
    user_combo.grid(row=0, column=1, pady=5)
    user_combo.bind('<<ComboboxSelected>>', show_history)

    cols = ('Timestamp', 'Weight', 'Height', 'BMI', 'Category')
    tree = ttk.Treeview(history_frame, columns=cols, show='headings')
    for col in cols:
        tree.heading(col, text=col)
    tree.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

# Variables
root = tk.Tk()
root.title('BMI Calculator')
user_var = tk.StringVar()
weight_var = tk.StringVar()
height_var = tk.StringVar()
result_var = tk.StringVar()

setup_ui(root)
update_user_list()

root.mainloop()