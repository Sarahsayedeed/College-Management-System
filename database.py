"""
Database Module for College Management System
File: database.py
This module handles all database operations using SQLite
"""

import sqlite3
from datetime import datetime


class Database:
    def __init__(self, db_name="college_system.db"):
        self.__db_name = db_name
        self.__connection = None
        self.initialize_database()



    def get_course_by_code(self, course_code):
        """Fetch a course using its code"""
        return self.fetch_one(
            "SELECT * FROM courses WHERE course_code = ?",
            (course_code,)
        )
    
    def get_connection(self):
        """Get database connection - Encapsulation"""
        if self.__connection is None:
            self.__connection = sqlite3.connect(self.__db_name)
            self.__connection.row_factory = sqlite3.Row  # Enable named column access
        return self.__connection
    
    def close_connection(self):
        """Close database connection"""
        if self.__connection:
            self.__connection.close()
            self.__connection = None
    
    def initialize_database(self):






        """
        Create all tables if they don't exist
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        #persons table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS persons (
                person_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Student', 'Professor', 'Staff')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        #students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                person_id INTEGER PRIMARY KEY,
                major TEXT NOT NULL,
                year INTEGER NOT NULL CHECK(year >= 1 AND year <= 4),
                gpa REAL DEFAULT 0.0 CHECK(gpa >= 0.0 AND gpa <= 4.0),
                FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE
            )
        ''')
        #professors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS professors (
                person_id INTEGER PRIMARY KEY,
                department TEXT NOT NULL,
                title TEXT NOT NULL,
                research_papers INTEGER DEFAULT 0,
                FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE
            )
        ''')
        #staff table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS staff (
                person_id INTEGER PRIMARY KEY,
                position TEXT NOT NULL,
                salary REAL NOT NULL CHECK(salary > 0),
                hire_date DATE DEFAULT CURRENT_DATE,
                FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE
            )
        ''')
        #courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT UNIQUE NOT NULL,
                course_name TEXT NOT NULL,
                professor_id INTEGER,
                credits INTEGER DEFAULT 3 CHECK(credits > 0),
                FOREIGN KEY (professor_id) REFERENCES professors(person_id) ON DELETE SET NULL
            )
        ''')
        #enrollments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                grade TEXT CHECK(grade IN ('A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'D', 'F', NULL)),
                enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(person_id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
                UNIQUE(student_id, course_id)
            )
        ''')
        
      #activity log table or details
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activities (
                activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_id INTEGER NOT NULL,
                activity_description TEXT NOT NULL,
                activity_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE
            )
        ''')
        
        conn.commit()
        print("✅ Database initialized successfully!")
    
    def execute_query(self, query, params=None):
       
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            conn.commit()
            return cursor
        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            raise
    
    def fetch_all(self, query, params=None):
        """Fetch all results from a SELECT query"""
        cursor = self.execute_query(query, params)
        return cursor.fetchall()
    
    def fetch_one(self, query, params=None):
        """Fetch one result from a SELECT query"""
        cursor = self.execute_query(query, params)
        return cursor.fetchone()
    
    def get_last_insert_id(self):
        """Get the ID of the last inserted row"""
        cursor = self.get_connection().cursor()
        return cursor.lastrowid
    
    # ==================== PERSON OPERATIONS ====================
    
    def add_person(self, name, email, phone, role):
        """Add new person to database"""
        cursor = self.execute_query(
            "INSERT INTO persons (name, email, phone, role) VALUES (?, ?, ?, ?)",
            (name, email, phone, role)
        )
        return cursor.lastrowid
    
    def get_person(self, person_id):
        """Get person by ID"""
        return self.fetch_one(
            "SELECT * FROM persons WHERE person_id = ?",
            (person_id,)
        )
    
    def get_all_persons(self, role=None):
        """Get all persons, optionally filtered by role"""
        if role:
            return self.fetch_all(
                "SELECT * FROM persons WHERE role = ? ORDER BY person_id DESC",
                (role,)
            )
        return self.fetch_all("SELECT * FROM persons ORDER BY person_id DESC")
    
    def update_person(self, person_id, name=None, email=None, phone=None):
        """Update person information"""
        if name:
            self.execute_query(
                "UPDATE persons SET name = ? WHERE person_id = ?",
                (name, person_id)
            )
        if email:
            self.execute_query(
                "UPDATE persons SET email = ? WHERE person_id = ?",
                (email, person_id)
            )
        if phone:
            self.execute_query(
                "UPDATE persons SET phone = ? WHERE person_id = ?",
                (phone, person_id)
            )
    
    def delete_person(self, person_id):
        """Delete person from database (cascade delete)"""
        self.execute_query(
            "DELETE FROM persons WHERE person_id = ?",
            (person_id,)
        )
    
    def search_persons(self, search_term, role=None):
        """Search persons by name, email, or ID"""
        search_pattern = f"%{search_term}%"
        if role:
            return self.fetch_all(
                """SELECT * FROM persons 
                   WHERE (name LIKE ? OR email LIKE ? OR CAST(person_id AS TEXT) LIKE ?)
                   AND role = ?
                   ORDER BY person_id DESC""",
                (search_pattern, search_pattern, search_pattern, role)
            )
        return self.fetch_all(
            """SELECT * FROM persons 
               WHERE name LIKE ? OR email LIKE ? OR CAST(person_id AS TEXT) LIKE ?
               ORDER BY person_id DESC""",
            (search_pattern, search_pattern, search_pattern)
        )
    
    # ==================== STUDENT OPERATIONS ====================
    
    def add_student(self, person_id, major, year):
        """Add student-specific data"""
        self.execute_query(
            "INSERT INTO students (person_id, major, year) VALUES (?, ?, ?)",
            (person_id, major, year)
        )
    
    def get_student(self, person_id):
        """Get student data"""
        return self.fetch_one(
            "SELECT * FROM students WHERE person_id = ?",
            (person_id,)
        )
    
    def update_student_gpa(self, person_id, gpa):
        """Update student GPA"""
        self.execute_query(
            "UPDATE students SET gpa = ? WHERE person_id = ?",
            (gpa, person_id)
        )
    
    def update_student_major(self, person_id, major):
        """Update student major"""
        self.execute_query(
            "UPDATE students SET major = ? WHERE person_id = ?",
            (major, person_id)
        )
    
    # ==================== PROFESSOR OPERATIONS ====================
    
    def add_professor(self, person_id, department, title):
        """Add professor-specific data"""
        self.execute_query(
            "INSERT INTO professors (person_id, department, title) VALUES (?, ?, ?)",
            (person_id, department, title)
        )
    
    def get_professor(self, person_id):
        """Get professor data"""
        return self.fetch_one(
            "SELECT * FROM professors WHERE person_id = ?",
            (person_id,)
        )
    
    def update_professor_title(self, person_id, title):
        """Update professor title"""
        self.execute_query(
            "UPDATE professors SET title = ? WHERE person_id = ?",
            (title, person_id)
        )
    
    def increment_research_papers(self, person_id):
        """Increment research papers count"""
        self.execute_query(
            "UPDATE professors SET research_papers = research_papers + 1 WHERE person_id = ?",
            (person_id,)
        )
    
    # ==================== STAFF OPERATIONS ====================
    
    def add_staff(self, person_id, position, salary):
        """Add staff-specific data"""
        self.execute_query(
            "INSERT INTO staff (person_id, position, salary) VALUES (?, ?, ?)",
            (person_id, position, salary)
        )
    
    def get_staff(self, person_id):
        """Get staff data"""
        return self.fetch_one(
            "SELECT * FROM staff WHERE person_id = ?",
            (person_id,)
        )
    
    def update_staff_salary(self, person_id, salary):
        """Update staff salary"""
        self.execute_query(
            "UPDATE staff SET salary = ? WHERE person_id = ?",
            (salary, person_id)
        )
    
    def update_staff_position(self, person_id, position):
        """Update staff position"""
        self.execute_query(
            "UPDATE staff SET position = ? WHERE person_id = ?",
            (position, person_id)
        )
    
    # ==================== COURSE OPERATIONS ====================
    
    def add_course(self, course_code, course_name, professor_id=None, credits=3):
        """Add new course"""
        cursor = self.execute_query(
            "INSERT INTO courses (course_code, course_name, professor_id, credits) VALUES (?, ?, ?, ?)",
            (course_code, course_name, professor_id, credits)
        )
        return cursor.lastrowid
    
    def get_course(self, course_id):
        """Get course by ID"""
        return self.fetch_one(
            "SELECT * FROM courses WHERE course_id = ?",
            (course_id,)
        )
    
    def get_all_courses(self):
        """Get all courses"""
        return self.fetch_all("SELECT * FROM courses ORDER BY course_code")
    
    def get_student_courses(self, student_id):
        """Get all courses enrolled by a student"""
        return self.fetch_all(
            """SELECT c.*, e.grade, e.enrollment_date 
               FROM courses c
               JOIN enrollments e ON c.course_id = e.course_id
               WHERE e.student_id = ?
               ORDER BY e.enrollment_date DESC""",
            (student_id,)
        )
    
    # ==================== ENROLLMENT OPERATIONS ====================
    
    def enroll_student(self, student_id, course_id):
        """Enroll student in a course"""
        try:
            self.execute_query(
                "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
                (student_id, course_id)
            )
            return True
        except sqlite3.IntegrityError:
            return False  # Already enrolled
    
    def set_grade(self, student_id, course_id, grade):
        """Set grade for a student in a course"""
        self.execute_query(
            "UPDATE enrollments SET grade = ? WHERE student_id = ? AND course_id = ?",
            (grade, student_id, course_id)
        )
    
    def get_student_grades(self, student_id):
        """Get all grades for a student"""
        return self.fetch_all(
            """SELECT c.course_code, c.course_name, e.grade
               FROM enrollments e
               JOIN courses c ON e.course_id = c.course_id
               WHERE e.student_id = ? AND e.grade IS NOT NULL""",
            (student_id,)
        )
    
    # ==================== ACTIVITY LOG OPERATIONS ====================
    
    def add_activity(self, person_id, description):
        """Add activity to log"""
        self.execute_query(
            "INSERT INTO activities (person_id, activity_description) VALUES (?, ?)",
            (person_id, description)
        )
    
    def get_activities(self, person_id, limit=10):
        """Get recent activities for a person"""
        return self.fetch_all(
            """SELECT activity_description, activity_date 
               FROM activities 
               WHERE person_id = ? 
               ORDER BY activity_date DESC 
               LIMIT ?""",
            (person_id, limit)
        )
    
    # ==================== STATISTICS ====================
    
    def get_statistics(self):
        """Get system statistics"""
        stats = {}
        
        # Count by role
        stats['total_students'] = self.fetch_one("SELECT COUNT(*) as count FROM persons WHERE role = 'Student'")['count']
        stats['total_professors'] = self.fetch_one("SELECT COUNT(*) as count FROM persons WHERE role = 'Professor'")['count']
        stats['total_staff'] = self.fetch_one("SELECT COUNT(*) as count FROM persons WHERE role = 'Staff'")['count']
        stats['total_courses'] = self.fetch_one("SELECT COUNT(*) as count FROM courses")['count']
        stats['total_enrollments'] = self.fetch_one("SELECT COUNT(*) as count FROM enrollments")['count']
        
        return stats
    
    def __del__(self):
        """Destructor - close connection when object is destroyed"""
        self.close_connection()