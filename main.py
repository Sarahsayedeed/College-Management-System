"""
Main GUI Application for College Management System
File: main.py

This is the main file that runs the application
It imports database.py and oop.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from oop import CollegeSystem, Student, Professor, Staff


class CollegeGUI:
    """
    GUI for College Management System
    """
    def __init__(self, root):
        self.root = root
        self.root.title("College Management System")
        self.root.geometry("1100x700")
        self.root.configure(bg="#5A6157")
        
        # Initialize database and system
        self.db = Database()
        self.college_system = CollegeSystem(self.db)
        
        # Current filter
        #ely byzhr awl ma bd5ol
        self.current_filter = tk.StringVar(value=" none")
        
        # Setup styles
        self.setup_styles()
        
        # Create main interface
        self.create_widgets()
        
        # Add sample data if database is empty
        stats = self.db.get_statistics()
        if stats['total_students'] == 0:
            self.add_sample_data()
        
        # Refresh display
        self.refresh_persons()
    
    def setup_styles(self):
        style = ttk.Style()
        # the basic style 
        style.theme_use('clam')
        # in text college management system
        style.configure('Title.TLabel', 
                       background="#5A6157", 
                       foreground='#eee', 
                       font=('Arial', 22, 'bold'))
        
        style.configure('Treeview',
                       background='white',
                       fieldbackground='white',
                       foreground='black',
                       rowheight=25)
        
        style.configure('Treeview.Heading',
                       font=('Arial', 10, 'bold'))
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Title
        title_label = ttk.Label(self.root, 
                               text="🎓 College Management System", 
                               style='Title.TLabel')
        title_label.pack(pady=15)
        
        # spaces between buttons and treeview
        filter_frame = tk.Frame(self.root, bg="#5A6157")
        filter_frame.pack(pady=10)
        # text view
        tk.Label(filter_frame,
                text="View:",
                bg="#5A6157",
                fg='white',
                font=('Arial', 11, 'bold')).pack(side=tk.LEFT, padx=10)
        # button list
        filters = [
            (" All", "All"),
            (" Students", "Student"),
            (" Professors", "Professor"),
            (" Staff", "Staff")
        ]
        #values=("All", "Student", "Professor", "Staff")
        for text, value in filters:
            tk.Radiobutton(filter_frame,
                          text=text,
                          variable=self.current_filter,
                          value=value,
                          command=self.refresh_persons,
                          bg="#27330D",
                          fg='white',
                          selectcolor="#000000",
                          font=('Arial', 10, 'bold'),
                          cursor='hand2',
                          padx=15,
                          pady=5).pack(side=tk.LEFT, padx=5)
        
        # Main container
        main_frame = tk.Frame(self.root, bg="#5A6157")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Buttons
        left_panel = tk.Frame(main_frame, bg="#30382C", padx=10, pady=10)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        buttons = [
            (" Add Person", self.add_person_window, "#27330D"),
            (" View Details", self.view_person_details, "#39471A"),
            (" Edit Info", self.edit_person_window, "#4C5A2F"),
            (" Add courses", self.add_courses_window, "#545C41"),
            ("Manage Courses", self.manage_courses_window, "#5A6445"),
            (" Set Grades", self.set_grades_window, "#6C7752"),
            (" Delete", self.delete_person, "#707567"),
            (" Search", self.search_window, "#6D6F68"),
            (" Refresh", self.refresh_persons, "#90928C"),
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(left_panel, 
                          text=text, 
                          command=command,
                          bg=color,
                          fg='white',
                          font=('Arial', 10, 'bold'),
                          width=25,
                          cursor='hand2',
                          relief=tk.RAISED,
                          bd=3)
            btn.pack(pady=6, fill=tk.X)
        
        # Statistics button
        tk.Button(left_panel,
                 text="📈 Statistics",
                 command=self.show_statistics,
                 bg="#FFFFFF",
                 fg='black',
                 font=('Arial', 10, 'bold'),
                 width=18,
                 cursor='hand2',
                 relief=tk.RAISED,
                 bd=3).pack(pady=6, fill=tk.X)
        
        # Right panel - Person list
        right_panel = tk.Frame(main_frame, bg='#5A6157')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Search bar
        search_frame = tk.Frame(right_panel, bg='#5A6157')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, 
                text="Quick Search:", 
                bg='#5A6157', 
                fg='white',
                font=('Arial', 11, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, 
                               textvariable=self.search_var,
                               font=('Arial', 11),
                               bg='#eee')
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        tk.Button(search_frame,
                 text="🔍",
                 command=self.quick_search,
                 bg='#3f3d25',
                 fg='white',
                 font=('Arial', 12, 'bold'),
                 cursor='hand2').pack(side=tk.LEFT)
        
        # Treeview for persons
        tree_frame = tk.Frame(right_panel)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(tree_frame, 
                                yscrollcommand=scrollbar.set,
                                columns=('ID', 'Name', 'Role', 'Email', 'Info'),
                                show='headings',
                                height=20)
        
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Role', text='Role')
        self.tree.heading('Email', text='Email')
        self.tree.heading('Info', text='Additional Info')
        
        self.tree.column('ID', width=80)
        self.tree.column('Name', width=180)
        self.tree.column('Role', width=100)
        self.tree.column('Email', width=200)
        self.tree.column('Info', width=280)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Bind double-click
        self.tree.bind('<Double-1>', lambda e: self.view_person_details())
        
        # Status bar
        status_frame = tk.Frame(self.root, bg='#16213e')
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(status_frame,
                                     text="Ready",
                                     bg='#3f3d25',
                                     fg='white',
                                     font=('Arial', 9),
                                     anchor='w')
        self.status_label.pack(fill=tk.X, padx=10, pady=5)


        '''kan fe students hennaa'''
    
    
    def refresh_persons(self):
        """Refresh the person list based on current filter"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filtered persons
        filter_value = self.current_filter.get()
        if filter_value == "All":
            persons = self.college_system.get_all_persons()
        else:
            persons = self.college_system.get_all_persons(role=filter_value)
        
        # Add persons to tree
        for person in persons:
            if person is None:
                continue
                
            info = person.get_info()
            details = person.get_details()
            
            # Get role-specific info
            additional_info = ""
            if person.get_role() == "Student":
                additional_info = f"Major: {details['major']}, Year: {details['year']}, GPA: {details['gpa']}"
            elif person.get_role() == "Professor":
                additional_info = f"Dept: {details['department']}, Title: {details['title']}"
            elif person.get_role() == "Staff":
                additional_info = f"Position: {details['position']}, Salary: ${details['salary']}"
            
            self.tree.insert('', 'end', values=(
                info['person_id'],
                info['name'],
                info['role'],
                info['email'],
                additional_info
            ))
        
        # Update status
        count = len(persons)
        self.status_label.config(text=f"Showing {count} {filter_value}(s)")
    
    def quick_search(self):
        """Quick search from main window"""
        search_term = self.search_var.get()
        if not search_term:
            self.refresh_persons()
            return
        
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filter
        filter_value = self.current_filter.get()
        role = None if filter_value == "All" else filter_value
        
        # Show search results
        results = self.college_system.search_persons(search_term, role)
        
        for person in results:
            if person is None:
                continue
                
            info = person.get_info()
            details = person.get_details()
            
            additional_info = ""
            if person.get_role() == "Student":
                additional_info = f"Major: {details['major']}, Year: {details['year']}, GPA: {details['gpa']}"
            elif person.get_role() == "Professor":
                additional_info = f"Dept: {details['department']}, Title: {details['title']}"
            elif person.get_role() == "Staff":
                additional_info = f"Position: {details['position']}, Salary: ${details['salary']}"
            
            self.tree.insert('', 'end', values=(
                info['person_id'],
                info['name'],
                info['role'],
                info['email'],
                additional_info
            ))
        
        self.status_label.config(text=f"Found {len(results)} result(s)")
    
    def add_person_window(self):
        """Window to add new person"""
        window = tk.Toplevel(self.root)
        window.title("Add New Person")
        window.geometry("500x650")
        window.configure(bg='#ecf0f1')
        window.grab_set()  # Make modal


   
        # Title
        tk.Label(window, 
                text="➕ Add New Person",
                font=('Arial', 18, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        # Form
        form_frame = tk.Frame(window, bg='#ecf0f1')
        form_frame.pack(padx=30, fill=tk.BOTH, expand=True)
        
        # Role selection
        tk.Label(form_frame, text="Role:", bg='#ecf0f1', font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=10)
        role_var = tk.StringVar(value="Student")
        role_menu = ttk.Combobox(form_frame, 
                                textvariable=role_var,
                                values=["Student", "Professor", "Staff"],
                                state='readonly',
                                width=27)
        role_menu.grid(row=0, column=1, pady=10)
        
        # Common fields
        tk.Label(form_frame, text="Name:", bg='#ecf0f1').grid(row=1, column=0, sticky='w', pady=10)
        name_entry = tk.Entry(form_frame, width=30)
        name_entry.grid(row=1, column=1, pady=10)
        
        tk.Label(form_frame, text="Email:", bg='#ecf0f1').grid(row=2, column=0, sticky='w', pady=10)
        email_entry = tk.Entry(form_frame, width=30)
        email_entry.grid(row=2, column=1, pady=10)
        
        tk.Label(form_frame, text="Phone:", bg='#ecf0f1').grid(row=3, column=0, sticky='w', pady=10)
        phone_entry = tk.Entry(form_frame, width=30)
        phone_entry.grid(row=3, column=1, pady=10)
        
        # Dynamic fields frame
        dynamic_frame = tk.Frame(form_frame, bg='#ecf0f1')
        dynamic_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Storage for dynamic entries
        dynamic_entries = {}

  
            
        
        def update_form(*args):
            """Update form based on role selection"""
            for widget in dynamic_frame.winfo_children():
                widget.destroy()
            dynamic_entries.clear()
            
            role = role_var.get()
            
            if role == "Student":
                tk.Label(dynamic_frame, text="Major:", bg='#ecf0f1').grid(row=0, column=0, sticky='w', pady=10)
                dynamic_entries['major'] = tk.Entry(dynamic_frame, width=30)
                dynamic_entries['major'].grid(row=0, column=1, pady=10)
                
                tk.Label(dynamic_frame, text="Year:", bg='#ecf0f1').grid(row=1, column=0, sticky='w', pady=10)
                dynamic_entries['year'] = ttk.Combobox(dynamic_frame, 
                                                      values=["1", "2", "3", "4"],
                                                      state='readonly',
                                                      width=27)
                dynamic_entries['year'].set("1")
                dynamic_entries['year'].grid(row=1, column=1, pady=10)
            
            elif role == "Professor":
                tk.Label(dynamic_frame, text="Department:", bg='#ecf0f1').grid(row=0, column=0, sticky='w', pady=10)
                dynamic_entries['department'] = tk.Entry(dynamic_frame, width=30)
                dynamic_entries['department'].grid(row=0, column=1, pady=10)
                
                tk.Label(dynamic_frame, text="Title:", bg='#ecf0f1').grid(row=1, column=0, sticky='w', pady=10)
                dynamic_entries['title'] = ttk.Combobox(dynamic_frame,
                                                       values=["Assistant Professor", "Associate Professor", "Full Professor"],
                                                       state='readonly',
                                                       width=27)
                dynamic_entries['title'].set("Assistant Professor")
                dynamic_entries['title'].grid(row=1, column=1, pady=10)
            
            elif role == "Staff":
                tk.Label(dynamic_frame, text="Position:", bg='#ecf0f1').grid(row=0, column=0, sticky='w', pady=10)
                dynamic_entries['position'] = tk.Entry(dynamic_frame, width=30)
                dynamic_entries['position'].grid(row=0, column=1, pady=10)
                
                tk.Label(dynamic_frame, text="Salary:", bg='#ecf0f1').grid(row=1, column=0, sticky='w', pady=10)
                dynamic_entries['salary'] = tk.Entry(dynamic_frame, width=30)
                dynamic_entries['salary'].insert(0, "3000")
                dynamic_entries['salary'].grid(row=1, column=1, pady=10)
        
        role_var.trace('w', update_form)
        update_form()  # Initial form
        
        def save_person():
            try:
                name = name_entry.get().strip()
                email = email_entry.get().strip()
                phone = phone_entry.get().strip()
                role = role_var.get()
                
                if not all([name, email, phone]):
                    messagebox.showerror("Error", "Please fill all required fields")
                    return
                
                kwargs = {
                    'name': name,
                    'email': email,
                    'phone': phone
                }
                
                # Add role-specific fields
                if role == "Student":
                    major = dynamic_entries['major'].get().strip()
                    if not major:
                        messagebox.showerror("Error", "Please enter major")
                        return
                    kwargs['major'] = major
                    kwargs['year'] = int(dynamic_entries['year'].get())
                    
                elif role == "Professor":
                    dept = dynamic_entries['department'].get().strip()
                    if not dept:
                        messagebox.showerror("Error", "Please enter department")
                        return
                    kwargs['department'] = dept
                    kwargs['title'] = dynamic_entries['title'].get()
                    
                elif role == "Staff":
                    pos = dynamic_entries['position'].get().strip()
                    if not pos:
                        messagebox.showerror("Error", "Please enter position")
                        return
                    kwargs['position'] = pos
                    kwargs['salary'] = float(dynamic_entries['salary'].get())
                
                person = self.college_system.create_person(role, **kwargs)
                
                messagebox.showinfo("Success", 
                                  f"{role} added successfully!\nID: {person.get_person_id()}")
                self.refresh_persons()
                window.destroy()
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        # Buttons
        btn_frame = tk.Frame(window, bg='#ecf0f1')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, 
                 text="💾 Save",
                 command=save_person,
                 bg='#4CAF50',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=12,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame,
                 text="❌ Cancel",
                 command=window.destroy,
                 bg='#F44336',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=12,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
        
    def add_courses_window(self):
        """Window to add new course"""
        window = tk.Toplevel(self.root)
        window.title("Add New Course")
        window.geometry("450x350")
        window.configure(bg='#ecf0f1')
        window.grab_set()

        tk.Label(window,
                text="📘 Add New Course",
                font=('Arial', 18, 'bold'),
                bg='#ecf0f1').pack(pady=20)

        form = tk.Frame(window, bg='#ecf0f1')
        form.pack(padx=30, pady=10, fill=tk.BOTH, expand=True)

        # Course Name
        tk.Label(form, text="Course Name:", bg='#ecf0f1').grid(row=0, column=0, sticky='w', pady=10)
        name_entry = tk.Entry(form, width=30)
        name_entry.grid(row=0, column=1, pady=10)

        # Course Code
        tk.Label(form, text="Course Code:", bg='#ecf0f1').grid(row=1, column=0, sticky='w', pady=10)
        code_entry = tk.Entry(form, width=30)
        code_entry.grid(row=1, column=1, pady=10)

        def save_course():
            name = name_entry.get().strip()
            code = code_entry.get().strip().upper()

            if not name or not code:
                messagebox.showerror("Error", "Please fill all fields")
                return

            # Check duplicate course code
            existing = self.college_system._CollegeSystem__db.get_course_by_code(code)
            if existing:
                messagebox.showerror("Error", "Course code already exists!")
                return

            # Create in system
            course = self.college_system.create_course(name=name, code=code)
            messagebox.showinfo("Success", f"Course added!\nID: {course['course_id']}")
            self.refresh_courses()   # if you have a table/list to refresh
            window.destroy()

        # Buttons
        btn_frame = tk.Frame(window, bg='#ecf0f1')
        btn_frame.pack(pady=20)

        tk.Button(btn_frame,
                text="💾 Save",
                command=save_course,
                bg='#4CAF50', fg='white',
                font=('Arial', 11, 'bold'),
                width=12, cursor='hand2').pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame,
                text="❌ Cancel",
                command=window.destroy,
                bg='#F44336', fg='white',
                font=('Arial', 11, 'bold'),
                width=12, cursor='hand2').pack(side=tk.LEFT, padx=5)
    
    def view_person_details(self):
        """View detailed person information"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a person first")
            return
        
        person_id = int(self.tree.item(selected[0])['values'][0])
        person = self.college_system.get_person(person_id)
        
        if not person:
            messagebox.showerror("Error", "Person not found")
            return
        
        # Create details window
        window = tk.Toplevel(self.root)
        window.title(f"Person Details - ID: {person_id}")
        window.geometry("600x700")
        window.configure(bg='#ecf0f1')
        window.grab_set()
        
        # Header
        tk.Label(window,
                text=f"📋 {person.get_role()} Details",
                font=('Arial', 18, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        # Details frame
        details_frame = tk.Frame(window, bg='white', relief=tk.RAISED, borderwidth=2)
        details_frame.pack(padx=20, pady=10, fill=tk.BOTH)
        
        info = person.get_info()
        details = person.get_details()
        
        # Common details
        common_details = [
            ("ID:", info['person_id']),
            ("Name:", info['name']),
            ("Email:", info['email']),
            ("Phone:", info['phone']),
            ("Role:", info['role']),
        ]
        
        row = 0
        for label, value in common_details:
            tk.Label(details_frame,
                    text=label,
                    font=('Arial', 11, 'bold'),
                    bg='white',
                    anchor='w').grid(row=row, column=0, sticky='w', padx=20, pady=8)
            
            tk.Label(details_frame,
                    text=str(value),
                    font=('Arial', 11),
                    bg='white',
                    anchor='w').grid(row=row, column=1, sticky='w', padx=20, pady=8)
            row += 1
        
        # Role-specific details
        if person.get_role() == "Student":
            specific = [
                ("Major:", details['major']),
                ("Year:", details['year']),
                ("GPA:", f"{details['gpa']:.2f}"),
            ]
        elif person.get_role() == "Professor":
            specific = [
                ("Department:", details['department']),
                ("Title:", details['title']),
                ("Research Papers:", details['research_papers']),
            ]
        elif person.get_role() == "Staff":
            specific = [
                ("Position:", details['position']),
                ("Salary:", f"${details['salary']:.2f}"),
                ("Hire Date:", details['hire_date']),
            ]
        
        for label, value in specific:
            tk.Label(details_frame,
                    text=label,
                    font=('Arial', 11, 'bold'),
                    bg='white',
                    fg='#2196F3',
                    anchor='w').grid(row=row, column=0, sticky='w', padx=20, pady=8)
            
            tk.Label(details_frame,
                    text=str(value),
                    font=('Arial', 11),
                    bg='white',
                    anchor='w').grid(row=row, column=1, sticky='w', padx=20, pady=8)
            row += 1
        
        # Activity history
        tk.Label(window,
                text="📜 Recent Activities",
                font=('Arial', 14, 'bold'),
                bg='#ecf0f1').pack(pady=(20, 10))
        
        activity_frame = tk.Frame(window, bg='white', relief=tk.SUNKEN, borderwidth=2)
        activity_frame.pack(padx=20, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(activity_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        activity_text = tk.Text(activity_frame,
                               height=10,
                               yscrollcommand=scrollbar.set,
                               font=('Courier', 9),
                               wrap=tk.WORD)
        activity_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar.config(command=activity_text.yview)
        
        activities = person.get_activities(15)
        if activities:
            for activity in activities:
                activity_text.insert(tk.END, activity + '\n\n')
        else:
            activity_text.insert(tk.END, "No activities recorded yet.")
        
        activity_text.config(state=tk.DISABLED)
        
        tk.Button(window,
                 text="Close",
                 command=window.destroy,
                 bg='#607D8B',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(pady=20)
    
    def edit_person_window(self):
        """Window to edit person information"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a person first")
            return
        
        person_id = int(self.tree.item(selected[0])['values'][0])
        person = self.college_system.get_person(person_id)
        
        if not person:
            messagebox.showerror("Error", "Person not found")
            return
        
        window = tk.Toplevel(self.root)
        window.title("Edit Person")
        window.geometry("500x400")
        window.configure(bg='#ecf0f1')
        window.grab_set()
        
        tk.Label(window,
                text=f"Edit {person.get_role()}",
                font=('Arial', 18, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        form_frame = tk.Frame(window, bg='#ecf0f1')
        form_frame.pack(padx=40, fill=tk.BOTH, expand=True)
        
        # Common fields
        tk.Label(form_frame, text="Name:", bg='#ecf0f1', font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=10)
        name_entry = tk.Entry(form_frame, width=30)
        name_entry.insert(0, person.get_name())
        name_entry.grid(row=0, column=1, pady=10)
        
        tk.Label(form_frame, text="Email:", bg='#ecf0f1', font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', pady=10)
        email_entry = tk.Entry(form_frame, width=30)
        email_entry.insert(0, person.get_email())
        email_entry.grid(row=1, column=1, pady=10)
        
        tk.Label(form_frame, text="Phone:", bg='#ecf0f1', font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=10)
        phone_entry = tk.Entry(form_frame, width=30)
        phone_entry.insert(0, person.get_phone())
        phone_entry.grid(row=2, column=1, pady=10)
        
        def save_changes():
            try:
                new_name = name_entry.get().strip()
                new_email = email_entry.get().strip()
                new_phone = phone_entry.get().strip()
                
                if new_name and new_name != person.get_name():
                    person.set_name(new_name)
                
                if new_email and new_email != person.get_email():
                    person.set_email(new_email)
                
                if new_phone and new_phone != person.get_phone():
                    person.set_phone(new_phone)
                
                messagebox.showinfo("Success", "Information updated successfully!")
                self.refresh_persons()
                window.destroy()
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        btn_frame = tk.Frame(window, bg='#ecf0f1')
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame,
                 text=" Save Changes",
                 command=save_changes,
                 bg='#4CAF50',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame,
                 text=" Cancel",
                 command=window.destroy,
                 bg='#F44336',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
    
    def manage_courses_window(self):
        """Window to manage student courses"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student first")
            return
        
        person_id = int(self.tree.item(selected[0])['values'][0])
        person = self.college_system.get_person(person_id)
        
        if not person or person.get_role() != "Student":
            messagebox.showerror("Error", "Please select a student")
            return
        
        window = tk.Toplevel(self.root)
        window.title("Manage Courses")
        window.geometry("700x600")
        window.configure(bg='#ecf0f1')
        window.grab_set()
        
        tk.Label(window,
                text=f" Manage Courses - {person.get_name()}",
                font=('Arial', 16, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        # Student's current courses
        tk.Label(window,
                text="Enrolled Courses:",
                font=('Arial', 12, 'bold'),
                bg='#ecf0f1').pack(pady=(10, 5))
        
        courses_frame = tk.Frame(window, bg='white', relief=tk.SUNKEN, borderwidth=2)
        courses_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        # Treeview for enrolled courses
        scrollbar = ttk.Scrollbar(courses_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        courses_tree = ttk.Treeview(courses_frame,
                                   yscrollcommand=scrollbar.set,
                                   columns=('Code', 'Name', 'Grade'),
                                   show='headings',
                                   height=10)
        
        courses_tree.heading('Code', text='Course Code')
        courses_tree.heading('Name', text='Course Name')
        courses_tree.heading('Grade', text='Grade')
        
        courses_tree.column('Code', width=120)
        courses_tree.column('Name', width=350)
        courses_tree.column('Grade', width=100)
        
        courses_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=courses_tree.yview)
        
        def refresh_courses():
            """Refresh enrolled courses list"""
            for item in courses_tree.get_children():
                courses_tree.delete(item)
            
            enrolled = person.get_courses()
            for course in enrolled:
                grade = course['grade'] if course['grade'] else "Not Graded"
                courses_tree.insert('', 'end', values=(
                    course['course_code'],
                    course['course_name'],
                    grade
                ))
        
        refresh_courses()
        
        # Add course section
        add_frame = tk.Frame(window, bg='#ecf0f1')
        add_frame.pack(pady=10)
        
        tk.Label(add_frame,
                text="Available Courses:",
                bg='#ecf0f1',
                font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        # Get all available courses
        all_courses = self.college_system.get_all_courses()
        course_options = [f"{c['course_code']}: {c['course_name']}" for c in all_courses]
        
        course_var = tk.StringVar()
        if course_options:
            course_combo = ttk.Combobox(add_frame,
                                       textvariable=course_var,
                                       values=course_options,
                                       state='readonly',
                                       width=40)
            course_combo.pack(side=tk.LEFT, padx=5)
        else:
            tk.Label(add_frame,
                    text="No courses available",
                    bg='#ecf0f1',
                    fg='red').pack(side=tk.LEFT)
        
        def enroll_in_course():
            if not course_var.get():
                messagebox.showwarning("Warning", "Please select a course")
                return
            
            try:
                # Extract course code
                course_code = course_var.get().split(':')[0].strip()
                
                # Find course ID
                course_id = None
                course_name = None
                for c in all_courses:
                    if c['course_code'] == course_code:
                        course_id = c['course_id']
                        course_name = c['course_name']
                        break
                
                if course_id:
                    success = person.enroll_course(course_id, course_name)
                    if success:
                        messagebox.showinfo("Success", f"Enrolled in {course_name}")
                        refresh_courses()
                    else:
                        messagebox.showwarning("Already Enrolled", "Student is already enrolled in this course")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        if course_options:
            tk.Button(add_frame,
                     text="➕ Enroll",
                     command=enroll_in_course,
                     bg='#4CAF50',
                     fg='white',
                     font=('Arial', 10, 'bold'),
                     cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(window,
                 text="Close",
                 command=window.destroy,
                 bg='#607D8B',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(pady=20)
    
    def set_grades_window(self):
        """Window to set student grades"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student first")
            return
        
        person_id = int(self.tree.item(selected[0])['values'][0])
        person = self.college_system.get_person(person_id)
        
        if not person or person.get_role() != "Student":
            messagebox.showerror("Error", "Please select a student")
            return
        
        # Get student's courses
        courses = person.get_courses()
        if not courses:
            messagebox.showinfo("No Courses", "This student is not enrolled in any courses yet")
            return
        
        window = tk.Toplevel(self.root)
        window.title("Set Grades")
        window.geometry("600x500")
        window.configure(bg='#ecf0f1')
        window.grab_set()
        
        tk.Label(window,
                text=f"📊 Set Grades - {person.get_name()}",
                font=('Arial', 16, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        tk.Label(window,
                text=f"Current GPA: {person.get_gpa():.2f}",
                font=('Arial', 12, 'bold'),
                bg='#ecf0f1',
                fg='#2196F3').pack(pady=10)
        
        # Grade input section
        form_frame = tk.Frame(window, bg='#ecf0f1')
        form_frame.pack(padx=40, pady=20, fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame,
                text="Select Course:",
                bg='#ecf0f1',
                font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=10)
        
        course_options = [f"{c['course_code']}: {c['course_name']}" for c in courses]
        course_var = tk.StringVar()
        course_combo = ttk.Combobox(form_frame,
                                   textvariable=course_var,
                                   values=course_options,
                                   state='readonly',
                                   width=35)
        course_combo.grid(row=0, column=1, pady=5)
        
        tk.Label(form_frame,
                text="Grade:",
                bg='#ecf0f1',
                font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', pady=10)
        
        grade_var = tk.StringVar()
        grade_combo = ttk.Combobox(form_frame,
                                  textvariable=grade_var,
                                  values=['A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'D', 'F'],
                                  state='readonly',
                                  width=35)
        grade_combo.grid(row=1, column=1, pady=10)
        
        # Current grades display
        tk.Label(window,
                text="Current Grades:",
                font=('Arial', 12, 'bold'),
                bg='#ecf0f1').pack(pady=(20, 5))
        
        grades_frame = tk.Frame(window, bg='white', relief=tk.SUNKEN, borderwidth=2)
        grades_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        grades_text = tk.Text(grades_frame,
                             height=8,
                             font=('Courier', 10),
                             wrap=tk.WORD)
        grades_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        def refresh_grades_display():
            """Refresh grades display"""
            grades_text.config(state=tk.NORMAL)
            grades_text.delete(1.0, tk.END)
            
            for course in person.get_courses():
                grade = course['grade'] if course['grade'] else "Not Graded"
                grades_text.insert(tk.END, 
                    f"{course['course_code']:10} {course['course_name']:30} {grade}\n")
            
            grades_text.config(state=tk.DISABLED)
        
        refresh_grades_display()
        
        def save_grade():
            if not course_var.get() or not grade_var.get():
                messagebox.showwarning("Warning", "Please select course and grade")
                return
            
            try:
                # Extract course code
                course_code = course_var.get().split(':')[0].strip()
                
                # Find course ID
                course_id = None
                for c in courses:
                    if c['course_code'] == course_code:
                        course_id = c['course_id']
                        break
                
                if course_id:
                    grade = grade_var.get()
                    person.set_grade(course_id, grade)
                    messagebox.showinfo("Success", f"Grade {grade} set successfully!\nNew GPA: {person.get_gpa():.2f}")
                    refresh_grades_display()
                    self.refresh_persons()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        btn_frame = tk.Frame(window, bg='#ecf0f1')
        btn_frame.pack(pady=5)
        
        tk.Button(btn_frame,
                 text="💾 Save Grade",
                 command=save_grade,
                 bg='#4CAF50',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=20,
                
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
                 
                 
        
        tk.Button(btn_frame,
                 text="Close",
                 command=window.destroy,
                 bg='#607D8B',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 
                 width=20,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
    
    def delete_person(self):
        """Delete selected person"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a person first")
            return
        
        person_id = int(self.tree.item(selected[0])['values'][0])
        person = self.college_system.get_person(person_id)
        
        if not person:
            messagebox.showerror("Error", "Person not found")
            return
        
        # Confirmation dialog
        result = messagebox.askyesno("Confirm Deletion",
                                    f"Are you sure you want to delete this {person.get_role().lower()}?\n\n"
                                    f"ID: {person_id}\n"
                                    f"Name: {person.get_name()}\n"
                                    f"Email: {person.get_email()}\n\n"
                                    f"This action cannot be undone!")
        
        if result:
            try:
                self.college_system.delete_person(person_id)
                messagebox.showinfo("Success", f"{person.get_role()} deleted successfully!")
                self.refresh_persons()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete: {str(e)}")
    
    def search_window(self):
        """Advanced search window"""
        window = tk.Toplevel(self.root)
        window.title("Search")
        window.geometry("700x550")
        window.configure(bg='#ecf0f1')
        window.grab_set()
        
        tk.Label(window,
                text="🔍 Search People",
                font=('Arial', 18, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        search_frame = tk.Frame(window, bg='#ecf0f1')
        search_frame.pack(pady=10)
        
        tk.Label(search_frame,
                text="Search by Name, Email, or ID:",
                bg='#ecf0f1',
                font=('Arial', 10, 'bold')).pack()
        
        search_entry = tk.Entry(search_frame, width=50, font=('Arial', 11))
        search_entry.pack(pady=10)
        search_entry.focus()
        
        # Filter by role
        role_frame = tk.Frame(search_frame, bg='#ecf0f1')
        role_frame.pack(pady=10)
        
        tk.Label(role_frame,
                text="Filter by Role:",
                bg='#ecf0f1').pack(side=tk.LEFT, padx=5)
        
        role_filter_var = tk.StringVar(value="All")
        for role in ["All", "Student", "Professor", "Staff"]:
            tk.Radiobutton(role_frame,
                          text=role,
                          variable=role_filter_var,
                          value=role,
                          bg='#ecf0f1',
                          font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        # Results frame
        tk.Label(window,
                text="Search Results:",
                font=('Arial', 12, 'bold'),
                bg='#ecf0f1').pack(pady=(10, 5))
        
        results_frame = tk.Frame(window, bg='white', relief=tk.SUNKEN, borderwidth=2)
        results_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(results_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        results_tree = ttk.Treeview(results_frame,
                                   yscrollcommand=scrollbar.set,
                                   columns=('ID', 'Name', 'Role', 'Email'),
                                   show='headings')
        
        results_tree.heading('ID', text='ID')
        results_tree.heading('Name', text='Name')
        results_tree.heading('Role', text='Role')
        results_tree.heading('Email', text='Email')
        
        results_tree.column('ID', width=80)
        results_tree.column('Name', width=200)
        results_tree.column('Role', width=100)
        results_tree.column('Email', width=250)
        
        results_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=results_tree.yview)
        
        result_label = tk.Label(window,
                               text="Enter search term and click Search",
                               bg='#ecf0f1',
                               font=('Arial', 9),
                               fg='#666')
        result_label.pack(pady=5)
        
        def perform_search():
            # Clear previous results
            for item in results_tree.get_children():
                results_tree.delete(item)
            
            search_term = search_entry.get().strip()
            if not search_term:
                messagebox.showwarning("Warning", "Please enter a search term")
                return
            
            role_filter = role_filter_var.get()
            role = None if role_filter == "All" else role_filter
            
            results = self.college_system.search_persons(search_term, role)
            
            if not results:
                result_label.config(text="No results found", fg='red')
                return
            
            for person in results:
                if person:
                    info = person.get_info()
                    results_tree.insert('', 'end', values=(
                        info['person_id'],
                        info['name'],
                        info['role'],
                        info['email']
                    ))
            
            result_label.config(text=f"Found {len(results)} result(s)", fg='green')
        
        # Search button
        tk.Button(search_frame,
                 text="🔍 Search",
                 command=perform_search,
                 bg='#2196F3',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(pady=10)
        
        # Bind Enter key
        search_entry.bind('<Return>', lambda e: perform_search())
        
        tk.Button(window,
                 text="Close",
                 command=window.destroy,
                 bg='#607D8B',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(pady=20)
    
    def show_statistics(self):
        """Show system statistics"""
        stats = self.college_system.get_statistics()
        
        window = tk.Toplevel(self.root)
        window.title("System Statistics")
        window.geometry("500x450")
        window.configure(bg='#ecf0f1')
        window.grab_set()
        
        tk.Label(window,
                text="📈 System Statistics",
                font=('Arial', 18, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        stats_frame = tk.Frame(window, bg='white', relief=tk.RAISED, borderwidth=3)
        stats_frame.pack(padx=30, pady=20, fill=tk.BOTH, expand=True)
        
        statistics = [
            (" Total Students:", stats['total_students'], "#0E0F0E"),
            ("Total Professors:", stats['total_professors'], '#0E0F0E'),
            ("Total Staff:", stats['total_staff'], '#0E0F0E'),
            ("Total Courses:", stats['total_courses'], '#0E0F0E'),
            ("Total Enrollments:", stats['total_enrollments'], '#0E0F0E'),
            ("Total People:", 
             stats['total_students'] + stats['total_professors'] + stats['total_staff'], 
             '#0E0F0E'),
        ]
        
        for i, (label, value, color) in enumerate(statistics):
            frame = tk.Frame(stats_frame, bg='white')
            frame.pack(fill=tk.X, padx=20, pady=10)
            
            tk.Label(frame,
                    text=label,
                    font=('Arial', 12, 'bold'),
                    bg='white',
                    anchor='w').pack(side=tk.LEFT)
            
            tk.Label(frame,
                    text=str(value),
                    font=('Arial', 14, 'bold'),
                    bg='white',
                    fg=color,
                    anchor='e').pack(side=tk.RIGHT)
        
        tk.Button(window,
                 text="Close",
                 command=window.destroy,
                 bg='#607D8B',
                 fg='white',
                 font=('Arial', 11, 'bold'),
                 width=15,
                 cursor='hand2').pack(pady=20)
    
    def __del__(self):
        """Destructor - close database connection"""
        if hasattr(self, 'db'):
            self.db.close_connection()


# ==================== MAIN PROGRAM ====================

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = CollegeGUI(root)
        
        # Handle window close
        def on_closing():
            if messagebox.askokcancel("Quit", "Do you want to quit?"):
                root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        root.mainloop()
        
    except Exception as e:
        messagebox.showerror("Error", f"Application error: {str(e)}")
        print(f"Error: {e}")