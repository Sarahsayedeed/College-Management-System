
from abc import ABC, abstractmethod
from database import Database


# ==================== Abstract Base Class ====================

class Person(ABC):
  
    def __init__(self, person_id, name, email, phone, db):
        self.__person_id = person_id
        self.__name = name
        self.__email = email
        self.__phone = phone
        self.__db = db
    
    # ==================== ENCAPSULATION: Getters ====================
    
    def get_person_id(self):
        return self.__person_id
    
    def get_name(self):
        return self.__name
    
    def get_email(self):
        return self.__email
    
    def get_phone(self):
        return self.__phone
    
    # ==================== ENCAPSULATION: Setters with Validation ====================
    
    def set_name(self, name):
        """check validation and database update"""
        if name and len(name) > 2:
            self.__name = name
            '''update in database'''
            self.__db.update_person(self.__person_id, name=name)
            self.add_activity(f"Name updated to {name}")
        else:
            raise ValueError("Name must be at least 3 characters")
    
    def set_email(self, email):
        """check validation and database update"""
        if email and '@' in email:
            self.__email = email
            self.__db.update_person(self.__person_id, email=email)
            self.add_activity(f"Email updated to {email}")
        else:
            raise ValueError("Invalid email format")
    
    def set_phone(self, phone):
        """check validation and database update"""
        if phone and len(phone) >= 10:
            self.__phone = phone
            self.__db.update_person(self.__person_id, phone=phone)
            self.add_activity(f"Phone updated")
        else:
            raise ValueError("Phone must be at least 10 digits")
    
    # ==================== details ====================
    
    def add_activity(self, description):
        """Add activity to database log"""
        self.__db.add_activity(self.__person_id, description)
    
    def get_activities(self, limit=10):
        """Get recent activities from database"""
        activities = self.__db.get_activities(self.__person_id, limit)
        return [f"{row['activity_date']} - {row['activity_description']}" for row in activities]
           #click student or professor or staff to see details
    def get_info(self):
        """Get basic information as dictionary"""
        return {
            'person_id': self.__person_id,
            'name': self.__name,
            'email': self.__email,
            'phone': self.__phone,
            'role': self.get_role()
        } 
    
    # ====================  Abstract Methods ====================
    
    @abstractmethod
    def get_role(self):
        """Abstract method - must be implemented by child classes"""
        pass
    
    @abstractmethod
    def get_details(self):
        """Abstract method - must be implemented by child classes"""
        pass


# ==================== INHERITANCE + POLYMORPHISM====================

class Student(Person):
    def __init__(self, person_id, name, email, phone, major, year, gpa, db):
        super().__init__(person_id, name, email, phone, db)
        self.__major = major
        self.__year = year
        self.__gpa = gpa
        self.__db = db
    
    # ==================== POLYMORPHISM====================
    
    def get_role(self):
        return "Student"
    
    def get_details(self):
        return {
            **self.get_info(),
            'major': self.__major,
            'year': self.__year,
            'gpa': self.__gpa
        }
    
    # ==================== Student-specific Methods ====================
    
    def get_major(self):
        return self.__major
    
    def get_year(self):
        return self.__year
    
    def get_gpa(self):
        return self.__gpa
    
    def set_major(self, major):
        """Change major with database update"""
        self.__major = major
        self.__db.update_student_major(self.get_person_id(), major)
        self.add_activity(f"Changed major to {major}")
    
    def enroll_course(self, course_id, course_name):
        """Enroll student in a course"""
        success = self.__db.enroll_student(self.get_person_id(), course_id)
        if success:
            self.add_activity(f"Enrolled in {course_name}")
        return success
    
    def set_grade(self, course_id, grade):
        """Set grade for a course"""
        self.__db.set_grade(self.get_person_id(), course_id, grade)
        self.calculate_gpa()
        self.add_activity(f"Received grade {grade}")
    
    def calculate_gpa(self):
        """Calculate GPA from all grades in database"""
        grades = self.__db.get_student_grades(self.get_person_id())
        
        if not grades:
            self.__gpa = 0.0
            return
        
        grade_points = {
            'A': 4.0, 'A-': 3.7, 
            'B+': 3.3, 'B': 3.0, 'B-': 2.7,
            'C+': 2.3, 'C': 2.0, 
            'D': 1.0, 'F': 0.0
        }
        
        total_points = sum(grade_points.get(row['grade'], 0) for row in grades)
        self.__gpa = round(total_points / len(grades), 2)
        
        # Update GPA in database
        self.__db.update_student_gpa(self.get_person_id(), self.__gpa)
    
    def get_courses(self):
        """Get all enrolled courses"""
        return self.__db.get_student_courses(self.get_person_id())


# ====================  Professor Class ====================

class Professor(Person):
    def __init__(self, person_id, name, email, phone, department, title, research_papers, db):
        super().__init__(person_id, name, email, phone, db)
        self.__department = department
        self.__title = title
        self.__research_papers = research_papers
        self.__db = db
    
    def get_role(self):
        return "Professor"
    
    def get_details(self):
        return {
            **self.get_info(),
            'department': self.__department,
            'title': self.__title,
            'research_papers': self.__research_papers
        }
    # ==================== Professor-specific Methods ====================    
    def get_department(self):
        return self.__department
    
    def get_title(self):
        return self.__title
    
    def get_research_papers(self):
        return self.__research_papers
    
    def set_title(self, title):
        """Update professor title with database update"""
        self.__title = title
        self.__db.update_professor_title(self.get_person_id(), title)
        self.add_activity(f"Promoted to {title}")
    
    def add_research_paper(self):
        """Increment research papers count"""
        self.__research_papers += 1
        self.__db.increment_research_papers(self.get_person_id())
        self.add_activity(f"Published research paper #{self.__research_papers}")


# ==================== Staff Class ====================

class Staff(Person):
    def __init__(self, person_id, name, email, phone, position, salary, hire_date, db):
        super().__init__(person_id, name, email, phone, db)
        self.__position = position
        self.__salary = salary
        self.__hire_date = hire_date
        self.__db = db
        
    def get_role(self):
        return "Staff"
    
    def get_details(self):
        return {
            **self.get_info(),
            'position': self.__position,
            'salary': self.__salary,
            'hire_date': self.__hire_date
        }
        
    def get_position(self):
        return self.__position
    
    def get_salary(self):
        return self.__salary
    
    def get_hire_date(self):
        return self.__hire_date
    
    def set_salary(self, salary):
        """Update salary with validation and database update"""
        if salary > 0:
            old_salary = self.__salary
            self.__salary = salary
            self.__db.update_staff_salary(self.get_person_id(), salary)
            self.add_activity(f"Salary updated from ${old_salary} to ${salary}")
        else:
            raise ValueError("Salary must be positive")
    
    def set_position(self, position):
        """Update position with database update"""
        self.__position = position
        self.__db.update_staff_position(self.get_person_id(), position)
        self.add_activity(f"Position changed to {position}")


# ==================== COLLEGE SYSTEM CLASS ====================

class CollegeSystem:
    """
    Main college system to manage all persons
    """
    def __init__(self, database):
        self.__db = database  # ENCAPSULATION

    def create_course(self, name, code):
        """Create course with only name + code"""
        course_id = self.__db.add_course(
            course_code=code,
            course_name=name,
            professor_id=None,
            credits=3
        )
        return self.__db.get_course(course_id)



    
    def create_person(self, person_type, **kwargs):
        """
        POLYMORPHISM: Creates different types of persons
        """
        # Add to persons table first
        person_id = self.__db.add_person(
            kwargs['name'],
            kwargs['email'],
            kwargs['phone'],
            person_type
        )
        
        # Add role-specific data and create object - POLYMORPHISM
        if person_type == "Student":
            self.__db.add_student(person_id, kwargs['major'], kwargs['year'])
            self.__db.add_activity(person_id, "Student enrolled in college")
            return self.get_person(person_id)
        
        elif person_type == "Professor":
            self.__db.add_professor(person_id, kwargs['department'], kwargs['title'])
            self.__db.add_activity(person_id, "Professor joined the college")
            return self.get_person(person_id)
        
        elif person_type == "Staff":
            self.__db.add_staff(person_id, kwargs['position'], kwargs['salary'])
            self.__db.add_activity(person_id, "Staff member hired")
            return self.get_person(person_id)
        
        else:
            raise ValueError("Invalid person type")
    
    def get_person(self, person_id):
        """
        Get person object from database
        """
        person_row = self.__db.get_person(person_id)
        if not person_row:
            return None
        
        role = person_row['role']

  
        
        # Create appropriate object based on role
        if role == "Student":
            student_row = self.__db.get_student(person_id)
            return Student(
                person_row['person_id'],
                person_row['name'],
                person_row['email'],
                person_row['phone'],
                student_row['major'],
                student_row['year'],
                student_row['gpa'],
                self.__db
            )
        
        elif role == "Professor":
            prof_row = self.__db.get_professor(person_id)
            return Professor(
                person_row['person_id'],
                person_row['name'],
                person_row['email'],
                person_row['phone'],
                prof_row['department'],
                prof_row['title'],
                prof_row['research_papers'],
                self.__db
            )
        
        elif role == "Staff":
            staff_row = self.__db.get_staff(person_id)
            return Staff(
                person_row['person_id'],
                person_row['name'],
                person_row['email'],
                person_row['phone'],
                staff_row['position'],
                staff_row['salary'],
                staff_row['hire_date'],
                self.__db
            )
    
    def get_all_persons(self, role=None):
        """Get all persons as objects"""
        person_rows = self.__db.get_all_persons(role)
        return [self.get_person(row['person_id']) for row in person_rows]
    
    def delete_person(self, person_id):
        """Delete a person"""
        self.__db.delete_person(person_id)
    
    def search_persons(self, search_term, role=None):
        """Search persons and return as objects"""
        person_rows = self.__db.search_persons(search_term, role)
        return [self.get_person(row['person_id']) for row in person_rows]
    
    def get_all_courses(self):
        """Get all courses from database"""
        return self.__db.get_all_courses()
    
    def add_course(self, course_code, course_name, professor_id=None, credits=3):
        """Add new course (forwards credits to the database layer)"""
        return self.__db.add_course(course_code, course_name, professor_id, credits)
    
    def get_statistics(self):
        """Get system statistics"""
        return self.__db.get_statistics()