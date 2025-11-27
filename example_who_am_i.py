from moodle_client import MoodleClient


def main():
    client = MoodleClient()
    info = client._call("core_webservice_get_site_info")

    print("Site info for current token:\n")
    for key in ("userid", "username", "firstname", "lastname", "fullname"):
        print(f"{key}: {info.get(key)}")


if __name__ == "__main__":
    main()