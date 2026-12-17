from datetime import datetime
import random
from storage import load_data, save_data

BADGES = {
    "Bee": {"points": 25, "rarity": "Common", "emoji": "🐝"},
    "Rabbit": {"points": 50, "rarity": "Common", "emoji": "🐰"},
    "Fox": {"points": 75, "rarity": "Uncommon", "emoji": "🦊"},
    "Deer": {"points": 100, "rarity": "Uncommon", "emoji": "🦌"},
    "Dolphin": {"points": 150, "rarity": "Rare", "emoji": "🐬"},
    "Owl": {"points": 200, "rarity": "Rare", "emoji": "🦉"},
    "Panda": {"points": 300, "rarity": "Epic", "emoji": "🐼"},
    "Sea Turtle": {"points": 500, "rarity": "Epic", "emoji": "🐢"},
    "Tiger": {"points": 1000, "rarity": "Legendary", "emoji": "🐯"}
}

ENVIRONMENTAL_FACTS = [
    "Recycling helps reduce landfill waste.",
    "Reusable items can help conserve resources.",
    "Proper battery disposal helps protect the environment.",
    "Recycling aluminum can save energy.",
    "Reducing plastic waste can help protect marine wildlife."
]


def check_badges(username, total_points):

    data = load_data()

    if username not in data["user_badges"]:
        data["user_badges"][username] = {}

    newly_unlocked = []

    for badge_name, badge_info in BADGES.items():

        if total_points >= badge_info["points"]:

            if badge_name not in data["user_badges"][username]:

                data["user_badges"][username][badge_name] = {
                    "earned_date": datetime.now().strftime("%Y-%m-%d"),
                    "rarity": badge_info["rarity"]
                }

                newly_unlocked.append(badge_name)

    save_data(data)

    return newly_unlocked


def get_badge_collection(username):

    data = load_data()
    earned = data["user_badges"].get(username, {})
    collection = {}

    for name, info in BADGES.items():

        collection[name] = {
            "emoji": info["emoji"],
            "points_required": info["points"],
            "rarity": info["rarity"],
            "unlocked": name in earned,
            "earned_date": earned.get(name, {}).get("earned_date")
        }

    return collection


def count_badges(username):

    data = load_data()
    return len(data["user_badges"].get(username, {}))


def get_environmental_fact():

    return random.choice(ENVIRONMENTAL_FACTS)