import os
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv

# Load MOODLE_URL and MOODLE_TOKEN from .env
load_dotenv()


class MoodleClient:
    def __init__(self, base_url: str | None = None, token: str | None = None):
        self.base_url = (base_url or os.getenv("MOODLE_URL") or "").rstrip("/")
        self.token = token or os.getenv("MOODLE_TOKEN")
        if not self.base_url or not self.token:
            raise ValueError("MOODLE_URL and MOODLE_TOKEN must be set (env or arguments).")

        self.endpoint = f"{self.base_url}/webservice/rest/server.php"

    def _call(self, wsfunction: str, **params) -> Any:
        """
        Low-level wrapper around Moodle REST API.
        """
        data: Dict[str, Any] = {
            "wstoken": self.token,
            "wsfunction": wsfunction,
            "moodlewsrestformat": "json",
        }

        # Add all provided params
        for k, v in params.items():
            data[k] = v

        resp = requests.post(self.endpoint, data=data)
        resp.raise_for_status()
        result = resp.json()

        # Moodle errors are returned as JSON too
        if isinstance(result, dict) and result.get("exception"):
            raise RuntimeError(f"Moodle error: {result.get('message')} ({result.get('errorcode')})")

        return result

    # --------- Convenience methods ---------

    def get_users_by_email_contains(self, substring: str) -> List[Dict[str, Any]]:
        """
        Use core_user_get_users to search by email substring.
        """
        result = self._call(
            "core_user_get_users",
            **{
                "criteria[0][key]": "email",
                "criteria[0][value]": substring,
            },
        )
        # core_user_get_users returns {"users": [...]}
        return result.get("users", []) if isinstance(result, dict) else []

    def get_user_by_email(self, email: str) -> Dict[str, Any] | None:
        """
        Return a single user object by exact email, or None.
        Uses core_user_get_users_by_field.
        """
        users = self._call(
            "core_user_get_users_by_field",
            field="email",
            **{"values[0]": email},
        )
        if not users:
            return None
        return users[0]

    def get_user_by_id(self, userid: int) -> Dict[str, Any] | None:
        """
        Get a user by id using core_user_get_users_by_field.
        """
        users = self._call(
            "core_user_get_users_by_field",
            field="id",
            **{"values[0]": userid},
        )
        if not users:
            return None
        return users[0]

    def get_all_users(self):
        """
        Simple example to fetch 'all' users by matching email '@'.
        For your small local Moodle, this is fine.
        """
        return self.get_users_by_email_contains("@")
    
    def get_courses_for_user(self, userid: int):
        """
        Returns a list of courses for the given user id using core_enrol_get_users_courses.
        NOTE: When using a *student* token, you can just pass their own id.
        """
        result = self._call(
            "core_enrol_get_users_courses",
            userid=userid,
        )
        # This function usually returns a list already
        return result

    def get_courses_for_current_user(self):
        """
        Convenience helper when you only have a token for that user.
        We first get the current user via core_webservice_get_site_info,
        then call core_enrol_get_users_courses with that id.
        """
        info = self._call("core_webservice_get_site_info")
        userid = info.get("userid")
        if not userid:
            raise RuntimeError("Unable to determine current user id from site info.")
        return self.get_courses_for_user(userid)

    def get_course_contents(self, course_id: int):
        """
        Get all course contents (sections + activities) using core_course_get_contents.
        """
        result = self._call(
            "core_course_get_contents",
            courseid=course_id,
        )
        return result
    
    def get_my_enrolled_courses(self, classification: str = "all"):
        """
        Returns courses for the *current* user (the token owner)
        using core_course_get_enrolled_courses_by_timeline_classification.

        classification can be: 'all', 'inprogress', 'past', 'future'.
        """
        result = self._call(
            "core_course_get_enrolled_courses_by_timeline_classification",
            classification=classification,
            limit=0,   # 0 = no limit
            offset=0,
            sort="fullname"
        )
        # This function returns a dict like {"courses": [...], "nextoffset": ...}
        if isinstance(result, dict):
            return result.get("courses", [])
        return result
