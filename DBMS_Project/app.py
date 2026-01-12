import sqlite3
from tkinter import *
from tkinter import messagebox, ttk

# ================== DATABASE SETUP ==================
conn = sqlite3.connect("employees.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    department TEXT,
    salary REAL
)
""")
conn.commit()

# ================== FUNCTIONS ==================
def clear_entries():
    entry_name.delete(0, END)
    entry_age.delete(0, END)
    entry_dept.delete(0, END)
    entry_salary.delete(0, END)

def view_employees():
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute("SELECT * FROM employees")
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

def add_employee():
    name = entry_name.get()
    age = entry_age.get()
    dept = entry_dept.get()
    salary = entry_salary.get()

    if name == "" or age == "" or dept == "" or salary == "":
        messagebox.showerror("Error", "All fields are required!")
        return
    try:
        cursor.execute("INSERT INTO employees (name, age, department, salary) VALUES (?, ?, ?, ?)",
                       (name, int(age), dept, float(salary)))
        conn.commit()
        messagebox.showinfo("Success", "Employee added successfully!")
        clear_entries()
        view_employees()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def delete_employee():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select an employee to delete")
        return
    emp_id = tree.item(selected[0])['values'][0]
    cursor.execute("DELETE FROM employees WHERE id=?", (emp_id,))
    conn.commit()
    messagebox.showinfo("Deleted", "Employee deleted successfully!")
    view_employees()

def select_employee(event):
    selected = tree.selection()
    if selected:
        emp_data = tree.item(selected[0])['values']
        clear_entries()
        entry_name.insert(0, emp_data[1])
        entry_age.insert(0, emp_data[2])
        entry_dept.insert(0, emp_data[3])
        entry_salary.insert(0, emp_data[4])

def update_employee():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select an employee to update")
        return
    emp_id = tree.item(selected[0])['values'][0]
    name = entry_name.get()
    age = entry_age.get()
    dept = entry_dept.get()
    salary = entry_salary.get()

    if name == "" or age == "" or dept == "" or salary == "":
        messagebox.showerror("Error", "All fields are required!")
        return
    try:
        cursor.execute("""
        UPDATE employees
        SET name=?, age=?, department=?, salary=?
        WHERE id=?
        """, (name, int(age), dept, float(salary), emp_id))
        conn.commit()
        messagebox.showinfo("Updated", "Employee record updated successfully!")
        clear_entries()
        view_employees()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def search_employee():
    search_term = entry_search.get()
    for row in tree.get_children():
        tree.delete(row)
    query = f"SELECT * FROM employees WHERE name LIKE ? OR department LIKE ?"
    cursor.execute(query, (f"%{search_term}%", f"%{search_term}%"))
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

def reset_search():
    entry_search.delete(0, END)
    view_employees()

# ================== UI SETUP ==================
root = Tk()
root.title("Employee Database System")
root.geometry("850x550")
root.config(bg="#f0f0f0")

# ---------- Title ----------
Label(root, text="Employee Database Management System", font=("Arial", 18, "bold"), bg="#f0f0f0", fg="#333").pack(pady=10)

# ---------- Input Frame ----------
frame_inputs = Frame(root, bg="#f0f0f0")
frame_inputs.pack(pady=10)

Label(frame_inputs, text="Name:", bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=5, sticky=W)
entry_name = Entry(frame_inputs, width=25)
entry_name.grid(row=0, column=1, padx=10, pady=5)

Label(frame_inputs, text="Age:", bg="#f0f0f0").grid(row=1, column=0, padx=10, pady=5, sticky=W)
entry_age = Entry(frame_inputs, width=25)
entry_age.grid(row=1, column=1, padx=10, pady=5)

Label(frame_inputs, text="Department:", bg="#f0f0f0").grid(row=0, column=2, padx=10, pady=5, sticky=W)
entry_dept = Entry(frame_inputs, width=25)
entry_dept.grid(row=0, column=3, padx=10, pady=5)

Label(frame_inputs, text="Salary:", bg="#f0f0f0").grid(row=1, column=2, padx=10, pady=5, sticky=W)
entry_salary = Entry(frame_inputs, width=25)
entry_salary.grid(row=1, column=3, padx=10, pady=5)

# ---------- Buttons ----------
frame_buttons = Frame(root, bg="#f0f0f0")
frame_buttons.pack(pady=10)

Button(frame_buttons, text="Add", width=12, command=add_employee, bg="#4CAF50", fg="white").grid(row=0, column=0, padx=10)
Button(frame_buttons, text="Update", width=12, command=update_employee, bg="#2196F3", fg="white").grid(row=0, column=1, padx=10)
Button(frame_buttons, text="Delete", width=12, command=delete_employee, bg="#f44336", fg="white").grid(row=0, column=2, padx=10)
Button(frame_buttons, text="Clear", width=12, command=clear_entries, bg="#9E9E9E", fg="white").grid(row=0, column=3, padx=10)

# ---------- Search Bar ----------
frame_search = Frame(root, bg="#f0f0f0")
frame_search.pack(pady=10)

Label(frame_search, text="Search by Name/Dept:", bg="#f0f0f0").grid(row=0, column=0, padx=5)
entry_search = Entry(frame_search, width=30)
entry_search.grid(row=0, column=1, padx=5)
Button(frame_search, text="Search", command=search_employee, bg="#607D8B", fg="white").grid(row=0, column=2, padx=5)
Button(frame_search, text="Reset", command=reset_search, bg="#795548", fg="white").grid(row=0, column=3, padx=5)

# ---------- Data Table ----------
columns = ("ID", "Name", "Age", "Department", "Salary")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=140)
tree.pack(pady=10, fill=BOTH, expand=True)
tree.bind("<ButtonRelease-1>", select_employee)

# Initial Data Load
view_employees()

root.mainloop()
# Close the database connection when the application is closed

# --------------------------------------------------
# A simpler version without update and search functionalities       
# import sqlite3
# from tkinter import *
# from tkinter import messagebox, ttk

# # Database setup
# conn = sqlite3.connect("employees.db")
# cursor = conn.cursor()
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS employees(
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     name TEXT NOT NULL,
#     age INTEGER,
#     department TEXT,
#     salary REAL
# )
# """)
# conn.commit()

# # Functions
# def add_employee():
#     name = entry_name.get()
#     age = entry_age.get()
#     dept = entry_dept.get()
#     salary = entry_salary.get()

#     if name == "" or age == "" or dept == "" or salary == "":
#         messagebox.showerror("Error", "All fields are required!")
#         return

#     cursor.execute("INSERT INTO employees (name, age, department, salary) VALUES (?, ?, ?, ?)",
#                    (name, age, dept, salary))
#     conn.commit()
#     messagebox.showinfo("Success", "Employee added successfully!")
#     clear_entries()
#     view_employees()

# def view_employees():
#     for row in tree.get_children():
#         tree.delete(row)
#     cursor.execute("SELECT * FROM employees")
#     for row in cursor.fetchall():
#         tree.insert("", END, values=row)

# def delete_employee():
#     selected = tree.selection()
#     if not selected:
#         messagebox.showerror("Error", "Select an employee to delete")
#         return
#     emp_id = tree.item(selected[0])['values'][0]
#     cursor.execute("DELETE FROM employees WHERE id=?", (emp_id,))
#     conn.commit()
#     messagebox.showinfo("Deleted", "Employee deleted successfully!")
#     view_employees()

# def clear_entries():
#     entry_name.delete(0, END)
#     entry_age.delete(0, END)
#     entry_dept.delete(0, END)
#     entry_salary.delete(0, END)

# # UI setup
# root = Tk()
# root.title("Employee Database System")
# root.geometry("700x500")

# # Input Fields
# Label(root, text="Name").place(x=20, y=20)
# entry_name = Entry(root)
# entry_name.place(x=120, y=20)

# Label(root, text="Age").place(x=20, y=60)
# entry_age = Entry(root)
# entry_age.place(x=120, y=60)

# Label(root, text="Department").place(x=20, y=100)
# entry_dept = Entry(root)
# entry_dept.place(x=120, y=100)

# Label(root, text="Salary").place(x=20, y=140)
# entry_salary = Entry(root)
# entry_salary.place(x=120, y=140)

# Button(root, text="Add", width=12, command=add_employee).place(x=20, y=180)
# Button(root, text="Delete", width=12, command=delete_employee).place(x=140, y=180)
# Button(root, text="View All", width=12, command=view_employees).place(x=260, y=180)

# # Table
# columns = ("ID", "Name", "Age", "Department", "Salary")
# tree = ttk.Treeview(root, columns=columns, show="headings")
# for col in columns:
#     tree.heading(col, text=col)
#     tree.column(col, width=100)
# tree.place(x=20, y=240, width=650, height=230)

# view_employees()

# root.mainloop()
    