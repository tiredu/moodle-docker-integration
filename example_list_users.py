from moodle_client import MoodleClient


def main():
    client = MoodleClient()
    users = client.get_all_users()

    print(f"Found {len(users)} users:\n")
    for u in users:
        print(
            f"- ID: {u.get('id')}, "
            f"username: {u.get('username')}, "
            f"email: {u.get('email')}"
        )


if __name__ == "__main__":
    main()
