"""
Database module for managing student data.
"""

import sqlite3
import pandas as pd
from typing import List, Dict, Any, Optional
from config.settings import DATABASE_PATH, STUDENTS_CSV_PATH
from utils.logger import logger


class StudentDatabase:
    """
    SQLite database for student records.
    """
    
    def __init__(self, db_path: str = str(DATABASE_PATH)):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self._connect()
        self._initialize_schema()
    
    def _connect(self):
        """Establish database connection."""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Access columns by name
            logger.info(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def _initialize_schema(self):
        """Create student table if it doesn't exist."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    student_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    cgpa REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.connection.commit()
            logger.info("Database schema initialized")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize schema: {e}")
            raise
    
    def insert_student(self, student_id: int, name: str, cgpa: float) -> bool:
        """
        Insert a student record.
        
        Args:
            student_id: Unique student ID
            name: Student name
            cgpa: CGPA score
            
        Returns:
            True if successful, False otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO students (student_id, name, cgpa)
                VALUES (?, ?, ?)
            """, (student_id, name, cgpa))
            self.connection.commit()
            logger.info(f"Inserted student: ID={student_id}, Name={name}")
            return True
        except sqlite3.IntegrityError as e:
            logger.warn(f"Student already exists or constraint violation: {e}")
            return False
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return False
    
    def get_student(self, student_id: int) -> Optional[Dict[str, Any]]:
        """
        Get student by ID.
        
        Args:
            student_id: Student ID
            
        Returns:
            Student record or None
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return None
    
    def get_student_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Get student by name (case-insensitive).
        
        Args:
            name: Student name
            
        Returns:
            Student record or None
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "SELECT * FROM students WHERE LOWER(name) = LOWER(?)",
                (name,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return None
    
    def get_all_students(self) -> List[Dict[str, Any]]:
        """
        Get all students.
        
        Returns:
            List of student records
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM students ORDER BY name")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return []
    
    def get_students_by_cgpa_range(self, min_cgpa: float, max_cgpa: float) -> List[Dict[str, Any]]:
        """
        Get students within a CGPA range.
        
        Args:
            min_cgpa: Minimum CGPA
            max_cgpa: Maximum CGPA
            
        Returns:
            List of student records
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT * FROM students 
                WHERE cgpa BETWEEN ? AND ?
                ORDER BY cgpa DESC
            """, (min_cgpa, max_cgpa))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return []
    
    def get_top_students(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get top students by CGPA.
        
        Args:
            limit: Number of students to return
            
        Returns:
            List of student records
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"""
                SELECT * FROM students 
                ORDER BY cgpa DESC 
                LIMIT {limit}
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return []
    
    def get_average_cgpa(self) -> Optional[float]:
        """
        Get average CGPA across all students.
        
        Returns:
            Average CGPA or None
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT AVG(cgpa) as avg_cgpa FROM students")
            row = cursor.fetchone()
            return row['avg_cgpa'] if row and row['avg_cgpa'] else None
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return None
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Execute a custom SQL query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result rows
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return []
    
    def load_from_csv(self, csv_path: str = str(STUDENTS_CSV_PATH)) -> bool:
        """
        Load student data from CSV file.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            df = pd.read_csv(csv_path)
            cursor = self.connection.cursor()
            
            for _, row in df.iterrows():
                cursor.execute("""
                    INSERT OR REPLACE INTO students (student_id, name, cgpa)
                    VALUES (?, ?, ?)
                """, (row['student_id'], row['name'], row['cgpa']))
            
            self.connection.commit()
            logger.info(f"Loaded {len(df)} students from CSV")
            return True
        except Exception as e:
            logger.error(f"Failed to load CSV: {e}")
            return False
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


# Global database instance
_db: Optional[StudentDatabase] = None


def get_database(db_path: str = str(DATABASE_PATH)) -> StudentDatabase:
    """
    Get or create global database instance.
    
    Args:
        db_path: Database path
        
    Returns:
        StudentDatabase instance
    """
    global _db
    
    if _db is None:
        _db = StudentDatabase(db_path)
    
    return _db


def close_database():
    """Close global database connection."""
    global _db
    if _db:
        _db.close()
        _db = None
