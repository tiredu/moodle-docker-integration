from pprint import pprint

from moodle_client import MoodleClient


def main():
    client = MoodleClient()

    # 1) Get all courses for the *current* user (based on the token in .env)
    courses = client.get_courses_for_current_user()

    print(f"Found {len(courses)} course(s) for this user.\n")
    for course in courses:
        cid = course.get("id")
        fullname = course.get("fullname")
        shortname = course.get("shortname")
        print(f"Course ID {cid}: {fullname} ({shortname})")

        # 2) For each course, get course contents (sections/activities)
        contents = client.get_course_contents(cid)
        print("  Sections and activities:")
        for section in contents:
            section_name = section.get("name") or "(No name)"
            print(f"  - Section: {section_name}")
            for mod in section.get("modules", []):
                mod_name = mod.get("name")
                mod_type = mod.get("modname")
                print(f"      * {mod_type}: {mod_name}")
        print()


if __name__ == "__main__":
    main()