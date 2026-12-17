#=============STORAGE==================
import json
import os

DATA_FILE = "ecosort_data.json"


def load_data():

    if not os.path.exists(DATA_FILE):
        return {
            "user_points": {},
            "recycling_history": {},
            "submission_ids": [],
            "user_badges": {}
        }

    with open(DATA_FILE, "r") as file:
        return json.load(file)


def save_data(data):

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)