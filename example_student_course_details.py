from pprint import pprint
from moodle_client import MoodleClient


def main():
    client = MoodleClient()

    # 1) Courses for this student (current token)
    courses = client.get_my_enrolled_courses(classification="all")
    print(f"Found {len(courses)} course(s) for this user.\n")

    for course in courses:
        cid = course.get("id")
        fullname = course.get("fullname")
        shortname = course.get("shortname")
        print("=" * 60)
        print(f"Course ID {cid}: {fullname} ({shortname})")
        print("=" * 60)

        # 2) Course contents: sections + activities
        contents = client.get_course_contents(cid)

        for section in contents:
            section_name = section.get("name") or "(No section name)"
            print(f"\nSection: {section_name}")

            modules = section.get("modules", [])
            if not modules:
                print("  (No activities in this section)")
                continue

            for mod in modules:
                mod_name = mod.get("name")
                mod_type = mod.get("modname")
                mod_id = mod.get("id")
                url = mod.get("url")

                print(f"  - Activity ID {mod_id}: [{mod_type}] {mod_name}")
                if url:
                    print(f"      URL: {url}")

        print("\n")  # blank line between courses


if __name__ == "__main__":
    main()