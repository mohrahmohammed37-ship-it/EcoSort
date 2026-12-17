import random
from datetime import datetime
from storage import load_data, save_data
from badges import check_badges

#HOW MANY FLIPPING POINTS
POINT_RANGES = {
#THE FLIPPING CATEGORIES
    "Plastic": (5, 10),
    "Paper & Cardboard": (10, 15),
    "Glass": (20, 25),
    "Metal": (35, 40),
    "Batteries & Special Waste": (50, 55)
}

#HOW TO FLIPPING CALCULATE THE POINTS
def calculate_points(category):
    #
    if category not in POINT_RANGES:
        return 0

    minimum, maximum = POINT_RANGES[category]
    return random.randint(minimum, maximum)


def add_points(username, points):
    data = load_data()

    if username not in data["user_points"]:
        data["user_points"][username] = 0

    data["user_points"][username] += points

    save_data(data)

    return data["user_points"][username]


def recycle_item(username, item_name, category, submission_id):

    data = load_data()

    if submission_id in data["submission_ids"]:
        return {
            "success": False,
            "message": "Duplicate submission."
        }

    if category not in POINT_RANGES:
        return {
            "success": False,
            "message": "Invalid category."
        }

    points = calculate_points(category)

    total = add_points(username, points)

    new_badges = check_badges(username, total)

    data = load_data()
    data["submission_ids"].append(submission_id)

    if username not in data["recycling_history"]:
        data["recycling_history"][username] = []

    data["recycling_history"][username].append({
        "item": item_name,
        "category": category,
        "points": points,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "submission_id": submission_id
    })

    save_data(data)

    return {
        "success": True,
        "points_earned": points,
        "total_points": total,
        "new_badges": new_badges
    }


def calculate_total(username):
    data = load_data()
    return data["user_points"].get(username, 0)


def get_recycling_history(username):
    data = load_data()
    return data["recycling_history"].get(username, [])


if __name__ == "__main__":
    result = recycle_item(
        "Mohrah",
        "Plastic Bottle",
        "Plastic",
        "SUB003"
    )

    print(result)