import sqlite3
from tkinter import *
from tkinter import messagebox

# ---------- Database Setup ----------
conn = sqlite3.connect('company.db')
cur = conn.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS employees(
    emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    gender TEXT,
    dob TEXT,
    department TEXT,
    designation TEXT,
    salary REAL,
    doj TEXT,
    contact TEXT,
    email TEXT,
    address TEXT,
    status TEXT
)''')
conn.commit()

# ---------- GUI ----------
root = Tk()
root.title("Employee Management System")
root.geometry("800x500")
root.config(bg="#f2f2f2")

# ---------- Functions ----------
def add_employee():
    cur.execute("INSERT INTO employees(name, gender, dob, department, designation, salary, doj, contact, email, address, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (name_var.get(), gender_var.get(), dob_var.get(), dept_var.get(), desig_var.get(),
                 sal_var.get(), doj_var.get(), contact_var.get(), email_var.get(), addr_var.get(), status_var.get()))
    conn.commit()
    messagebox.showinfo("Success", "Employee added successfully!")

def view_employees():
    cur.execute("SELECT * FROM employees")
    rows = cur.fetchall()
    listbox.delete(0, END)
    for row in rows:
        listbox.insert(END, row)

# ---------- Labels and Entries ----------
Label(root, text="Employee Name").place(x=30, y=30)
Label(root, text="Gender").place(x=30, y=60)
Label(root, text="DOB").place(x=30, y=90)
Label(root, text="Department").place(x=30, y=120)
Label(root, text="Designation").place(x=30, y=150)
Label(root, text="Salary").place(x=30, y=180)
Label(root, text="DOJ").place(x=30, y=210)
Label(root, text="Contact").place(x=30, y=240)
Label(root, text="Email").place(x=30, y=270)
Label(root, text="Address").place(x=30, y=300)
Label(root, text="Status").place(x=30, y=330)

name_var = StringVar()
gender_var = StringVar()
dob_var = StringVar()
dept_var = StringVar()
desig_var = StringVar()
sal_var = StringVar()
doj_var = StringVar()
contact_var = StringVar()
email_var = StringVar()
addr_var = StringVar()
status_var = StringVar()

Entry(root, textvariable=name_var).place(x=150, y=30)
Entry(root, textvariable=gender_var).place(x=150, y=60)
Entry(root, textvariable=dob_var).place(x=150, y=90)
Entry(root, textvariable=dept_var).place(x=150, y=120)
Entry(root, textvariable=desig_var).place(x=150, y=150)
Entry(root, textvariable=sal_var).place(x=150, y=180)
Entry(root, textvariable=doj_var).place(x=150, y=210)
Entry(root, textvariable=contact_var).place(x=150, y=240)
Entry(root, textvariable=email_var).place(x=150, y=270)
Entry(root, textvariable=addr_var).place(x=150, y=300)
Entry(root, textvariable=status_var).place(x=150, y=330)

Button(root, text="Add Employee", command=add_employee, bg="#4CAF50", fg="white").place(x=30, y=380)
Button(root, text="View Employees", command=view_employees, bg="#2196F3", fg="white").place(x=150, y=380)

listbox = Listbox(root, width=80, height=10)
listbox.place(x=320, y=30)

root.mainloop()
