import os

import mysql.connector
from dotenv import load_dotenv

from moodle_client import MoodleClient

load_dotenv()


def get_db_connection():
    """
    Open a new MySQL connection.
    We use autocommit so we don't have to call conn.commit() manually.
    """
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        autocommit=True,
    )


# ---------- Helper functions that open/close their own connection ----------


def upsert_student(user: dict):
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    sql = """
        INSERT INTO students (moodle_user_id, username, email, first_name, last_name)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            username = VALUES(username),
            email = VALUES(email),
            first_name = VALUES(first_name),
            last_name = VALUES(last_name);
    """
    cur.execute(
        sql,
        (
            user.get("id"),
            user.get("username"),
            user.get("email"),
            user.get("firstname"),
            user.get("lastname"),
        ),
    )

    cur.close()
    conn.close()


def get_student_db_id(moodle_user_id: int) -> int | None:
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    cur.execute("SELECT id FROM students WHERE moodle_user_id = %s", (moodle_user_id,))
    row = cur.fetchone()

    cur.close()
    conn.close()

    return row[0] if row else None


def upsert_course(course: dict):
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    sql = """
        INSERT INTO courses (moodle_course_id, shortname, fullname, summary)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            shortname = VALUES(shortname),
            fullname = VALUES(fullname),
            summary = VALUES(summary);
    """
    cur.execute(
        sql,
        (
            course.get("id"),
            course.get("shortname"),
            course.get("fullname"),
            course.get("summary"),
        ),
    )

    cur.close()
    conn.close()


def get_course_db_id(moodle_course_id: int) -> int | None:
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    cur.execute(
        "SELECT id FROM courses WHERE moodle_course_id = %s",
        (moodle_course_id,),
    )
    row = cur.fetchone()

    cur.close()
    conn.close()

    return row[0] if row else None


def upsert_enrolment(student_id: int, course_id: int):
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    sql = """
        INSERT INTO enrolments (student_id, course_id)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE student_id = student_id;  -- no-op, just keep unique
    """
    cur.execute(sql, (student_id, course_id))

    cur.close()
    conn.close()


def upsert_section(course_db_id: int, section: dict) -> int | None:
    """
    Insert/update a section, then return its local DB id.
    """
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    sql = """
        INSERT INTO sections (moodle_section_id, course_id, name, section_num)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            name = VALUES(name),
            section_num = VALUES(section_num);
    """
    cur.execute(
        sql,
        (
            section.get("id"),          # Moodle section id
            course_db_id,
            section.get("name") or "",
            section.get("section") or 0,
        ),
    )

    # Get the local id for this section
    cur.execute(
        "SELECT id FROM sections WHERE course_id = %s AND moodle_section_id = %s",
        (course_db_id, section.get("id")),
    )
    row = cur.fetchone()

    cur.close()
    conn.close()

    return row[0] if row else None


def upsert_activity(course_db_id: int, section_db_id: int | None, module: dict):
    conn = get_db_connection()
    cur = conn.cursor(buffered=True)

    sql = """
        INSERT INTO activities (moodle_module_id, course_id, section_id, type, name, url)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            course_id = VALUES(course_id),
            section_id = VALUES(section_id),
            type = VALUES(type),
            name = VALUES(name),
            url = VALUES(url);
    """
    cur.execute(
        sql,
        (
            module.get("id"),
            course_db_id,
            section_db_id,
            module.get("modname"),
            module.get("name"),
            module.get("url"),
        ),
    )

    cur.close()
    conn.close()


# ---------- Main sync logic ----------


def main():
    # Use the token from .env (student or admin)
    client = MoodleClient()

    # Who is this token?
    info = client._call("core_webservice_get_site_info")
    moodle_user_id = info.get("userid")
    username = info.get("username")
    print(f"Syncing data for Moodle user id={moodle_user_id} ({username})")

    # Simple user object from site info
    user = {
        "id": moodle_user_id,
        "username": info.get("username"),
        "email": info.get("username"),  # or replace with real email if you have it
        "firstname": info.get("firstname"),
        "lastname": info.get("lastname"),
    }

    # 1) Upsert student
    upsert_student(user)
    student_db_id = get_student_db_id(moodle_user_id)
    print(f"Stored student in DB with id={student_db_id}")

    # 2) Get this user's courses from Moodle
    courses = client.get_my_enrolled_courses(classification="all")
    print(f"User is enrolled in {len(courses)} course(s).")

    for course in courses:
        moodle_course_id = course.get("id")
        print(f"- Syncing course {moodle_course_id}: {course.get('fullname')}")

        # 2a) Upsert course
        upsert_course(course)
        course_db_id = get_course_db_id(moodle_course_id)
        print(f"  -> Stored course in DB with id={course_db_id}")

        # 2b) Upsert enrolment
        upsert_enrolment(student_db_id, course_db_id)

        # 2c) Sections + activities
        contents = client.get_course_contents(moodle_course_id)
        for section in contents:
            section_db_id = upsert_section(course_db_id, section)

            for module in section.get("modules", []):
                upsert_activity(course_db_id, section_db_id, module)

    print("Sync completed.")


if __name__ == "__main__":
    main()