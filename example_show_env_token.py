import os
from dotenv import load_dotenv

load_dotenv()
print("MOODLE_TOKEN from env is:")
print(repr(os.getenv("MOODLE_TOKEN")))