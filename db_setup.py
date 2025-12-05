import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
    )


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    # Students table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            moodle_user_id INT UNIQUE,
            username VARCHAR(100),
            email VARCHAR(255),
            first_name VARCHAR(100),
            last_name VARCHAR(100)
        );
    """)

    # Courses table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            moodle_course_id INT UNIQUE,
            shortname VARCHAR(100),
            fullname VARCHAR(255),
            summary TEXT
        );
    """)

    # Enrolments table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS enrolments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT,
            course_id INT,
            UNIQUE KEY unique_enrol (student_id, course_id)
        );
    """)

    # Sections table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sections (
            id INT AUTO_INCREMENT PRIMARY KEY,
            moodle_section_id INT,
            course_id INT,
            name VARCHAR(255),
            section_num INT,
            UNIQUE KEY unique_section (course_id, moodle_section_id)
        );
    """)

    # Activities table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INT AUTO_INCREMENT PRIMARY KEY,
            moodle_module_id INT UNIQUE,
            course_id INT,
            section_id INT NULL,
            type VARCHAR(50),
            name VARCHAR(255),
            url TEXT
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("Tables created (or already existed).")


if __name__ == "__main__":
    create_tables()