from moodle_client import MoodleClient


def main():
    client = MoodleClient()

    # Change this to the real ID of student1 from Browse list of users
    student_id = 3

    courses = client.get_courses_for_user(student_id)
    print(f"Found {len(courses)} course(s) for user id={student_id}.\n")

    for c in courses:
        print(f"- {c.get('id')}: {c.get('fullname')} ({c.get('shortname')})")


if __name__ == "__main__":
    main()