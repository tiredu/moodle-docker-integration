from moodle_client import MoodleClient


def main():
    client = MoodleClient()

    courses = client.get_my_enrolled_courses(classification="all")

    print(f"Found {len(courses)} course(s) for this user.\n")
    for course in courses:
        cid = course.get("id")
        fullname = course.get("fullname")
        shortname = course.get("shortname")
        print(f"- Course ID {cid}: {fullname} ({shortname})")


if __name__ == "__main__":
    main()