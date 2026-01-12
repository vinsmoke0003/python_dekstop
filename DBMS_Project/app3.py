import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import re

class EmployeeDBMS:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Database Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#2c3e50')
        
        # Initialize database
        self.init_database()
        
        # Create UI
        self.create_widgets()
        self.refresh_table()
        
    def init_database(self):
        """Initialize SQLite database with tables"""
        self.conn = sqlite3.connect('employee_database.db')
        self.cursor = self.conn.cursor()
        
        # Create Employees table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                date_of_birth DATE NOT NULL,
                hire_date DATE NOT NULL,
                department_id INTEGER,
                job_title TEXT NOT NULL,
                salary REAL NOT NULL,
                manager_id INTEGER,
                address TEXT,
                city TEXT,
                state TEXT,
                pincode TEXT,
                status TEXT DEFAULT 'Active',
                FOREIGN KEY (department_id) REFERENCES departments(dept_id),
                FOREIGN KEY (manager_id) REFERENCES employees(emp_id)
            )
        ''')
        
        # Create Departments table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS departments (
                dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
                dept_name TEXT UNIQUE NOT NULL,
                dept_head TEXT,
                location TEXT,
                budget REAL
            )
        ''')
        
        # Create Attendance table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id INTEGER NOT NULL,
                date DATE NOT NULL,
                check_in TIME,
                check_out TIME,
                status TEXT,
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
            )
        ''')
        
        # Create Leave table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaves (
                leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id INTEGER NOT NULL,
                leave_type TEXT NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                reason TEXT,
                status TEXT DEFAULT 'Pending',
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
            )
        ''')
        
        # Insert sample departments if empty
        self.cursor.execute("SELECT COUNT(*) FROM departments")
        if self.cursor.fetchone()[0] == 0:
            departments = [
                ('Human Resources', 'Sarah Johnson', 'Building A', 500000),
                ('Engineering', 'Michael Chen', 'Building B', 2000000),
                ('Sales', 'Emily Davis', 'Building C', 1500000),
                ('Marketing', 'David Wilson', 'Building A', 800000),
                ('Finance', 'Jessica Brown', 'Building D', 1000000)
            ]
            self.cursor.executemany(
                'INSERT INTO departments (dept_name, dept_head, location, budget) VALUES (?, ?, ?, ?)',
                departments
            )
        
        self.conn.commit()
        
    def create_widgets(self):
        """Create all UI widgets"""
        # Title
        title = tk.Label(self.root, text="🏢 EMPLOYEE DATABASE MANAGEMENT SYSTEM", 
                        font=('Arial', 20, 'bold'), bg='#34495e', fg='white', pady=15)
        title.pack(fill='x')
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left panel - Input form
        left_frame = tk.Frame(main_frame, bg='#ecf0f1', relief='raised', borderwidth=2)
        left_frame.pack(side='left', fill='both', padx=(0, 5), pady=5)
        
        form_title = tk.Label(left_frame, text="Employee Details", 
                             font=('Arial', 14, 'bold'), bg='#3498db', fg='white', pady=10)
        form_title.pack(fill='x')
        
        # Form fields
        form_frame = tk.Frame(left_frame, bg='#ecf0f1')
        form_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        fields = [
            ('First Name:', 'first_name'),
            ('Last Name:', 'last_name'),
            ('Email:', 'email'),
            ('Phone:', 'phone'),
            ('Date of Birth (YYYY-MM-DD):', 'dob'),
            ('Hire Date (YYYY-MM-DD):', 'hire_date'),
            ('Job Title:', 'job_title'),
            ('Salary:', 'salary'),
            ('Address:', 'address'),
            ('City:', 'city'),
            ('State:', 'state'),
            ('Pincode:', 'pincode')
        ]
        
        self.entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(form_frame, text=label, bg='#ecf0f1', 
                    font=('Arial', 10), anchor='w').grid(row=i, column=0, sticky='w', pady=5)
            entry = tk.Entry(form_frame, font=('Arial', 10), width=25)
            entry.grid(row=i, column=1, pady=5, padx=5)
            self.entries[key] = entry
        
        # Department dropdown
        tk.Label(form_frame, text='Department:', bg='#ecf0f1', 
                font=('Arial', 10), anchor='w').grid(row=len(fields), column=0, sticky='w', pady=5)
        self.dept_var = tk.StringVar()
        self.dept_combo = ttk.Combobox(form_frame, textvariable=self.dept_var, 
                                       font=('Arial', 10), width=23, state='readonly')
        self.dept_combo.grid(row=len(fields), column=1, pady=5, padx=5)
        self.load_departments()
        
        # Status dropdown
        tk.Label(form_frame, text='Status:', bg='#ecf0f1', 
                font=('Arial', 10), anchor='w').grid(row=len(fields)+1, column=0, sticky='w', pady=5)
        self.status_var = tk.StringVar(value='Active')
        status_combo = ttk.Combobox(form_frame, textvariable=self.status_var, 
                                   values=['Active', 'Inactive', 'On Leave'], 
                                   font=('Arial', 10), width=23, state='readonly')
        status_combo.grid(row=len(fields)+1, column=1, pady=5, padx=5)
        
        # Buttons
        btn_frame = tk.Frame(left_frame, bg='#ecf0f1')
        btn_frame.pack(fill='x', padx=15, pady=15)
        
        buttons = [
            ('Add Employee', self.add_employee, '#27ae60'),
            ('Update Employee', self.update_employee, '#f39c12'),
            ('Delete Employee', self.delete_employee, '#e74c3c'),
            ('Clear Form', self.clear_form, '#95a5a6')
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(btn_frame, text=text, command=command, bg=color, 
                          fg='white', font=('Arial', 10, 'bold'), pady=8)
            btn.grid(row=i//2, column=i%2, padx=5, pady=5, sticky='ew')
            btn_frame.columnconfigure(i%2, weight=1)
        
        # Right panel - Table view
        right_frame = tk.Frame(main_frame, bg='#ecf0f1', relief='raised', borderwidth=2)
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 0), pady=5)
        
        table_title = tk.Label(right_frame, text="Employee Records", 
                              font=('Arial', 14, 'bold'), bg='#3498db', fg='white', pady=10)
        table_title.pack(fill='x')
        
        # Search bar
        search_frame = tk.Frame(right_frame, bg='#ecf0f1')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(search_frame, text="Search:", bg='#ecf0f1', 
                font=('Arial', 10)).pack(side='left', padx=5)
        self.search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.search_entry.pack(side='left', padx=5)
        tk.Button(search_frame, text="Search", command=self.search_employee, 
                 bg='#3498db', fg='white', font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        tk.Button(search_frame, text="Refresh", command=self.refresh_table, 
                 bg='#16a085', fg='white', font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        
        # Table
        table_frame = tk.Frame(right_frame, bg='#ecf0f1')
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        scroll_y = tk.Scrollbar(table_frame, orient='vertical')
        scroll_x = tk.Scrollbar(table_frame, orient='horizontal')
        
        self.tree = ttk.Treeview(table_frame, 
                                yscrollcommand=scroll_y.set, 
                                xscrollcommand=scroll_x.set,
                                selectmode='browse')
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')
        
        self.tree['columns'] = ('ID', 'Name', 'Email', 'Phone', 'Department', 
                               'Job Title', 'Salary', 'Hire Date', 'Status')
        
        self.tree.column('#0', width=0, stretch=False)
        
        # Add sorting functionality to columns
        self.sort_reverse = {}
        for col in self.tree['columns']:
            self.tree.column(col, anchor='center', width=100)
            self.tree.heading(col, text=col, anchor='center', 
                            command=lambda c=col: self.sort_column(c))
            self.sort_reverse[col] = False
        
        self.tree.pack(fill='both', expand=True)
        self.tree.bind('<ButtonRelease-1>', self.get_selected_row)
        
        # Status bar
        self.status_bar = tk.Label(self.root, text="Ready", 
                                   bg='#34495e', fg='white', 
                                   font=('Arial', 10), anchor='w', relief='sunken')
        self.status_bar.pack(side='bottom', fill='x')
        
    def load_departments(self):
        """Load departments into combobox"""
        self.cursor.execute("SELECT dept_id, dept_name FROM departments")
        depts = self.cursor.fetchall()
        self.dept_dict = {name: id for id, name in depts}
        self.dept_combo['values'] = list(self.dept_dict.keys())
        
    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
        
    def validate_date(self, date_str):
        """Validate date format"""
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False
            
    def add_employee(self):
        """Add new employee to database"""
        # Validate inputs
        if not all(self.entries[key].get().strip() for key in self.entries):
            messagebox.showerror("Error", "All fields are required!")
            return
            
        email = self.entries['email'].get().strip()
        if not self.validate_email(email):
            messagebox.showerror("Error", "Invalid email format!")
            return
            
        if not self.validate_date(self.entries['dob'].get().strip()):
            messagebox.showerror("Error", "Invalid date of birth format! Use YYYY-MM-DD")
            return
            
        if not self.validate_date(self.entries['hire_date'].get().strip()):
            messagebox.showerror("Error", "Invalid hire date format! Use YYYY-MM-DD")
            return
            
        try:
            salary = float(self.entries['salary'].get().strip())
        except ValueError:
            messagebox.showerror("Error", "Salary must be a number!")
            return
            
        if not self.dept_var.get():
            messagebox.showerror("Error", "Please select a department!")
            return
            
        try:
            dept_id = self.dept_dict[self.dept_var.get()]
            
            self.cursor.execute('''
                INSERT INTO employees (first_name, last_name, email, phone, date_of_birth,
                                     hire_date, department_id, job_title, salary, address,
                                     city, state, pincode, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.entries['first_name'].get().strip(),
                self.entries['last_name'].get().strip(),
                email,
                self.entries['phone'].get().strip(),
                self.entries['dob'].get().strip(),
                self.entries['hire_date'].get().strip(),
                dept_id,
                self.entries['job_title'].get().strip(),
                salary,
                self.entries['address'].get().strip(),
                self.entries['city'].get().strip(),
                self.entries['state'].get().strip(),
                self.entries['pincode'].get().strip(),
                self.status_var.get()
            ))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Employee added successfully!")
            self.clear_form()
            self.refresh_table()
            self.status_bar.config(text="Employee added successfully")
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Email already exists!")
        except Exception as e:
            messagebox.showerror("Error", f"Error adding employee: {str(e)}")
            
    def update_employee(self):
        """Update selected employee"""
        if not hasattr(self, 'selected_id'):
            messagebox.showerror("Error", "Please select an employee to update!")
            return
            
        if not all(self.entries[key].get().strip() for key in self.entries):
            messagebox.showerror("Error", "All fields are required!")
            return
            
        try:
            dept_id = self.dept_dict[self.dept_var.get()]
            salary = float(self.entries['salary'].get().strip())
            
            self.cursor.execute('''
                UPDATE employees SET first_name=?, last_name=?, email=?, phone=?,
                                   date_of_birth=?, hire_date=?, department_id=?,
                                   job_title=?, salary=?, address=?, city=?, state=?,
                                   pincode=?, status=?
                WHERE emp_id=?
            ''', (
                self.entries['first_name'].get().strip(),
                self.entries['last_name'].get().strip(),
                self.entries['email'].get().strip(),
                self.entries['phone'].get().strip(),
                self.entries['dob'].get().strip(),
                self.entries['hire_date'].get().strip(),
                dept_id,
                self.entries['job_title'].get().strip(),
                salary,
                self.entries['address'].get().strip(),
                self.entries['city'].get().strip(),
                self.entries['state'].get().strip(),
                self.entries['pincode'].get().strip(),
                self.status_var.get(),
                self.selected_id
            ))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Employee updated successfully!")
            self.clear_form()
            self.refresh_table()
            self.status_bar.config(text="Employee updated successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error updating employee: {str(e)}")
            
    def delete_employee(self):
        """Delete selected employee"""
        if not hasattr(self, 'selected_id'):
            messagebox.showerror("Error", "Please select an employee to delete!")
            return
            
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this employee?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM employees WHERE emp_id=?", (self.selected_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Employee deleted successfully!")
                self.clear_form()
                self.refresh_table()
                self.status_bar.config(text="Employee deleted successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting employee: {str(e)}")
                
    def clear_form(self):
        """Clear all form fields"""
        for entry in self.entries.values():
            entry.delete(0, 'end')
        self.dept_var.set('')
        self.status_var.set('Active')
        if hasattr(self, 'selected_id'):
            delattr(self, 'selected_id')
        self.status_bar.config(text="Form cleared")
        
    def get_selected_row(self, event):
        """Get selected row data"""
        try:
            selected = self.tree.focus()
            values = self.tree.item(selected, 'values')
            
            if values:
                self.selected_id = values[0]
                
                # Fetch full employee data
                self.cursor.execute('''
                    SELECT e.*, d.dept_name FROM employees e
                    JOIN departments d ON e.department_id = d.dept_id
                    WHERE emp_id=?
                ''', (self.selected_id,))
                
                data = self.cursor.fetchone()
                
                if data:
                    self.entries['first_name'].delete(0, 'end')
                    self.entries['first_name'].insert(0, data[1])
                    self.entries['last_name'].delete(0, 'end')
                    self.entries['last_name'].insert(0, data[2])
                    self.entries['email'].delete(0, 'end')
                    self.entries['email'].insert(0, data[3])
                    self.entries['phone'].delete(0, 'end')
                    self.entries['phone'].insert(0, data[4])
                    self.entries['dob'].delete(0, 'end')
                    self.entries['dob'].insert(0, data[5])
                    self.entries['hire_date'].delete(0, 'end')
                    self.entries['hire_date'].insert(0, data[6])
                    self.entries['job_title'].delete(0, 'end')
                    self.entries['job_title'].insert(0, data[8])
                    self.entries['salary'].delete(0, 'end')
                    self.entries['salary'].insert(0, data[9])
                    self.entries['address'].delete(0, 'end')
                    self.entries['address'].insert(0, data[11] or '')
                    self.entries['city'].delete(0, 'end')
                    self.entries['city'].insert(0, data[12] or '')
                    self.entries['state'].delete(0, 'end')
                    self.entries['state'].insert(0, data[13] or '')
                    self.entries['pincode'].delete(0, 'end')
                    self.entries['pincode'].insert(0, data[14] or '')
                    self.dept_var.set(data[16])
                    self.status_var.set(data[15])
                    
                    self.status_bar.config(text=f"Selected: {data[1]} {data[2]}")
        except Exception as e:
            pass
            
    def search_employee(self):
        """Search employee by name, email, or phone"""
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.refresh_table()
            return
            
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.cursor.execute('''
            SELECT e.emp_id, e.first_name || ' ' || e.last_name, e.email, e.phone,
                   d.dept_name, e.job_title, e.salary, e.hire_date, e.status
            FROM employees e
            JOIN departments d ON e.department_id = d.dept_id
            WHERE e.first_name LIKE ? OR e.last_name LIKE ? OR 
                  e.email LIKE ? OR e.phone LIKE ?
        ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
        
        rows = self.cursor.fetchall()
        for row in rows:
            self.tree.insert('', 'end', values=row)
            
        self.status_bar.config(text=f"Found {len(rows)} employee(s)")
        
    def refresh_table(self):
        """Refresh employee table"""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.cursor.execute('''
            SELECT e.emp_id, e.first_name || ' ' || e.last_name, e.email, e.phone,
                   d.dept_name, e.job_title, e.salary, e.hire_date, e.status
            FROM employees e
            JOIN departments d ON e.department_id = d.dept_id
            ORDER BY e.emp_id DESC
        ''')
        
        rows = self.cursor.fetchall()
        for row in rows:
            self.tree.insert('', 'end', values=row)
            
        self.status_bar.config(text=f"Total employees: {len(rows)}")
    
    def sort_column(self, col):
        """Sort table by column"""
        # Get all data from the tree
        data = [(self.tree.set(child, col), child) for child in self.tree.get_children('')]
        
        # Determine sort order
        reverse = self.sort_reverse[col]
        
        # Sort data based on column type
        if col in ('ID', 'Salary'):
            # Numeric sorting
            data.sort(key=lambda t: float(t[0]) if t[0] else 0, reverse=reverse)
        elif col == 'Hire Date':
            # Date sorting
            data.sort(key=lambda t: t[0] if t[0] else '', reverse=reverse)
        else:
            # Text sorting
            data.sort(key=lambda t: t[0].lower() if t[0] else '', reverse=reverse)
        
        # Rearrange items in sorted positions
        for index, (val, child) in enumerate(data):
            self.tree.move(child, '', index)
        
        # Toggle sort order for next click
        self.sort_reverse[col] = not reverse
        
        # Update heading to show sort direction
        for column in self.tree['columns']:
            if column == col:
                arrow = ' ▼' if reverse else ' ▲'
                self.tree.heading(column, text=column + arrow)
            else:
                self.tree.heading(column, text=column)
        
    def __del__(self):
        """Close database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = EmployeeDBMS(root)
    root.mainloop()