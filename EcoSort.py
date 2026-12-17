
# ============================================================
# STUDENT 1: RECYCLING DATABASE AND SEARCH SYSTEM
# EcoSort Recycling Application
# ============================================================


# ------------------------------------------------------------
# 1. RECYCLING DATABASE
# ------------------------------------------------------------

# Each item contains its category, recycling instructions,
# and ECO Points.
# This structure is compatible with Student 2.

recycling_database = {

    "Plastic Bottle": {
        "category": "Plastic",
        "instructions": "Rinse the bottle and place it in the plastic recycling bin.",
        "points": 10
    },

    "Newspaper": {
        "category": "Paper",
        "instructions": "Keep the newspaper dry and place it in the paper recycling bin.",
        "points": 5
    },

    "Aluminium Can": {
        "category": "Metal",
        "instructions": "Empty and rinse the can before recycling.",
        "points": 15
    },

    "Glass Bottle": {
        "category": "Glass",
        "instructions": "Rinse the bottle and place it in the designated glass recycling bin.",
        "points": 15
    },

    "Cardboard Box": {
        "category": "Paper",
        "instructions": "Flatten the cardboard box before recycling.",
        "points": 10
    },

    "Plastic Bag": {
        "category": "Plastic",
        "instructions": "Take clean plastic bags to a suitable plastic film collection point.",
        "points": 5
    },

    "Steel Can": {
        "category": "Metal",
        "instructions": "Empty and rinse the can before recycling.",
        "points": 10
    },

    "Old Magazine": {
        "category": "Paper",
        "instructions": "Place clean magazines in the paper recycling bin.",
        "points": 5
    },

    "Glass Jar": {
        "category": "Glass",
        "instructions": "Rinse the jar and place it in the glass recycling bin.",
        "points": 10
    },

    "Plastic Container": {
        "category": "Plastic",
        "instructions": "Clean the container and check whether it is accepted locally.",
        "points": 10
    }

}


# ------------------------------------------------------------
# 2. SEARCH FOR A RECYCLING ITEM
# ------------------------------------------------------------

def search_item():

    print("\n========== SEARCH RECYCLING ITEM ==========")

    item_name = input("Enter the item name: ").strip()

    found_item = None

    # Search without case sensitivity.
    for item in recycling_database:

        if item.lower() == item_name.lower():

            found_item = item
            break

    if found_item is not None:

        display_item(found_item)

    else:

        print("\nSorry! This item is not in our database.")

        suggest_item(item_name)


# ------------------------------------------------------------
# 3. DISPLAY ITEM INFORMATION
# ------------------------------------------------------------

def display_item(item_name):

    if item_name in recycling_database:

        details = recycling_database[item_name]

        print("\n========== RECYCLING INFORMATION ==========")

        print("Item:", item_name)

        print("Category:", details["category"])

        print("Instructions:", details["instructions"])

        print("ECO Points:", details["points"])

    else:

        print("Item information not found.")


# ------------------------------------------------------------
# 4. DISPLAY ALL RECYCLING ITEMS
# ------------------------------------------------------------

def show_recycling_guide():

    print("\n========== ECOSORT RECYCLING GUIDE ==========")

    for item, details in recycling_database.items():

        print("\nItem:", item)

        print("Category:", details["category"])

        print("Instructions:", details["instructions"])

        print("ECO Points:", details["points"])

        print("--------------------------------------")


# ------------------------------------------------------------
# 5. SUGGEST A MISSING ITEM
# ------------------------------------------------------------

suggested_items = []


def suggest_item(item_name):

    print("\n========== SUGGEST A NEW ITEM ==========")

    if item_name.strip() == "":

        print("Please enter a valid item name.")
        return

    # Check whether the item has already been suggested.
    for suggestion in suggested_items:

        if suggestion.lower() == item_name.lower():

            print("This item has already been suggested.")
            return

    suggested_items.append(item_name)

    print("Thank you for your suggestion!")

    print("Suggested item:", item_name)

    print("Our team can review it for future database updates.")


# ------------------------------------------------------------
# 6. DISPLAY ALL AVAILABLE ITEMS
# ------------------------------------------------------------

def display_all_items():

    print("\n========== AVAILABLE RECYCLING ITEMS ==========")

    for number, item in enumerate(recycling_database, start=1):

        print(number, ".", item)


# ============================================================
# END OF STUDENT 1 SECTION
# ============================================================

# ============================================================
# STUDENT 2: ECO POINTS SYSTEM
# EcoSort Recycling Application
# ============================================================

# Shared data structures
# These dictionaries should be shared with the other sections.

# Stores each user's total ECO Points.
# Example: {"Ali": 50, "Sara": 80}
user_points = {}

# Stores the recycling history of each user.
# Example: {"Ali": ["Plastic Bottle", "Paper"]}
recycling_history = {}

# Stores submission IDs to prevent duplicate submissions.
# Each submission ID should be unique.
submitted_items = set()


# ------------------------------------------------------------
# 1. CALCULATE POINTS
# ------------------------------------------------------------

def calculate_points(item_name):
    """
    Calculates the ECO Points earned for a recycled item.
    Uses the recycling database created by Student 1.
    """

    if item_name in recycling_database:
        points = recycling_database[item_name]["points"]
        return points

    else:
        print("Item not found in the recycling database.")
        return 0


# ------------------------------------------------------------
# 2. ADD POINTS
# ------------------------------------------------------------

def add_points(username, points):
    """
    Adds earned ECO Points to a user's total.
    """

    # Create a points record if the user does not exist.
    if username not in user_points:
        user_points[username] = 0

    # Add the new points.
    user_points[username] += points

    print("\nECO Points added successfully!")
    print("Points earned:", points)
    print("Total ECO Points:", user_points[username])


# ------------------------------------------------------------
# 3. RECYCLE ITEM
# ------------------------------------------------------------

def recycle_item(username, item_name):
    """
    Confirms recycling, records the recycled item,
    awards points, and prevents duplicate submissions.
    """

    # Check whether the item exists.
    if item_name not in recycling_database:
        print("Sorry, this item is not in the recycling database.")
        return

    # Generate a unique submission ID.
    submission_id = username.lower() + "_" + item_name.lower()

    # Check for duplicate submissions.
    if submission_id in submitted_items:
        print("\nThis item has already been submitted!")
        print("Duplicate recycling submissions are not allowed.")
        return

    # Ask the user to confirm recycling.
    print("\n========== RECYCLING CONFIRMATION ==========")
    print("Username:", username)
    print("Item:", item_name)

    points = calculate_points(item_name)

    print("Points available:", points)

    confirmation = input(
        "Have you recycled this item? (yes/no): "
    ).strip().lower()

    if confirmation == "yes":

        # Record the submission.
        submitted_items.add(submission_id)

        # Record the recycled item in the user's history.
        if username not in recycling_history:
            recycling_history[username] = []

        recycling_history[username].append(item_name)

        # Award ECO Points.
        add_points(username, points)

        print("\nRecycling successfully recorded!")
        print("Thank you for helping the environment!")

    elif confirmation == "no":
        print("\nRecycling cancelled.")
        print("No points have been awarded.")

    else:
        print("\nInvalid input.")
        print("Please enter yes or no.")


# ------------------------------------------------------------
# 4. CALCULATE TOTAL POINTS
# ------------------------------------------------------------

def calculate_total(username):
    """
    Returns the total ECO Points earned by a user.
    """

    if username in user_points:
        total = user_points[username]

    else:
        total = 0

    print("\n========== ECO POINTS SUMMARY ==========")
    print("Username:", username)
    print("Total ECO Points:", total)

    return total


# ============================================================
# END OF STUDENT 2 SECTION
# ============================================================

# ============================================================
# STUDENT 3: ANIMAL BADGES AND ACHIEVEMENTS
# EcoSort Recycling Application
# ============================================================

import random
from datetime import date

# ------------------------------------------------------------
# 1. CREATE NINE ANIMAL BADGES
# ------------------------------------------------------------

animal_badges = {
    "Turtle": {
        "points": 10,
        "rarity": "Common",
        "description": "A great start to recycling!"
    },

    "Rabbit": {
        "points": 25,
        "rarity": "Common",
        "description": "You are building good habits!"
    },

    "Bee": {
        "points": 50,
        "rarity": "Uncommon",
        "description": "You are helping the environment!"
    },

    "Dolphin": {
        "points": 100,
        "rarity": "Uncommon",
        "description": "You are making a difference!"
    },

    "Fox": {
        "points": 200,
        "rarity": "Rare",
        "description": "You are becoming an eco expert!"
    },

    "Panda": {
        "points": 350,
        "rarity": "Rare",
        "description": "You are protecting nature!"
    },

    "Elephant": {
        "points": 500,
        "rarity": "Epic",
        "description": "You are an environmental champion!"
    },

    "Tiger": {
        "points": 750,
        "rarity": "Epic",
        "description": "Your recycling efforts are amazing!"
    },

    "Lion": {
        "points": 1000,
        "rarity": "Legendary",
        "description": "You are an EcoSort legend!"
    }
}


# Stores badges unlocked by each user.
# Example:
# user_badges["Ali"] = ["Turtle", "Rabbit"]

user_badges = {}


# ------------------------------------------------------------
# 2. UNLOCK BADGE
# ------------------------------------------------------------

def unlock_badge(username, badge_name):

    if username not in user_badges:
        user_badges[username] = []

    # Prevent duplicate badges.
    if badge_name not in user_badges[username]:

        user_badges[username].append(badge_name)

        unlock_date = date.today().isoformat()

        print("\nCongratulations!")
        print("You unlocked the", badge_name, "badge!")
        print("Unlock date:", unlock_date)


# ------------------------------------------------------------
# 3. CHECK BADGES
# ------------------------------------------------------------

def check_badges(username):

    # Get the user's total ECO Points.
    total_points = user_points.get(username, 0)

    print("\n========== BADGE CHECK ==========")
    print("Username:", username)
    print("Total ECO Points:", total_points)

    # Check every badge.
    for badge_name, details in animal_badges.items():

        required_points = details["points"]

        if total_points >= required_points:

            if username not in user_badges:
                user_badges[username] = []

            if badge_name not in user_badges[username]:

                unlock_badge(username, badge_name)


# ------------------------------------------------------------
# 4. DISPLAY BADGES
# ------------------------------------------------------------

def display_badges(username):

    print("\n========== ANIMAL BADGES ==========")
    print("Username:", username)

    # Check whether the user has unlocked any badges.
    if username not in user_badges or len(user_badges[username]) == 0:

        print("You have not unlocked any badges yet.")
        print("Recycle more items to earn badges!")

    else:

        print("\nYour unlocked badges:")

        for badge_name in user_badges[username]:

            details = animal_badges[badge_name]

            print("\nAnimal:", badge_name)
            print("Required Points:", details["points"])
            print("Rarity:", details["rarity"])
            print("Description:", details["description"])


# ------------------------------------------------------------
# 5. RANDOM ENVIRONMENTAL FACTS AND TIPS
# ------------------------------------------------------------

environmental_tips = [

    "Recycling paper helps save trees.",

    "Plastic can take hundreds of years to break down.",

    "Recycling aluminium saves energy.",

    "Using reusable bags helps reduce plastic waste.",

    "Recycling helps reduce the amount of waste sent to landfills.",

    "Saving water helps protect the environment.",

    "Reusing materials helps conserve natural resources.",

    "Separating waste makes recycling easier.",

    "Small environmental actions can make a big difference."

]


def show_random_tip():

    print("\n========== ECO FACT OF THE DAY ==========")

    tip = random.choice(environmental_tips)

    print(tip)


# ============================================================
# END OF STUDENT 3 SECTION
# ============================================================

# ============================================================
# STUDENT 4: USER PROFILES AND LEADERBOARD
# EcoSort Recycling Application
# ============================================================

# Stores registered user information.
# Example:
# user_profiles["Ali"] = {
#     "username": "Ali",
#     "recycled_items": 0
# }

user_profiles = {}


# ------------------------------------------------------------
# 1. REGISTER USER
# ------------------------------------------------------------

def register_user():

    print("\n========== USER REGISTRATION ==========")

    username = input("Enter your username: ").strip()

    # Check for an empty username.
    if username == "":
        print("Username cannot be empty.")
        return

    # Prevent duplicate usernames (case-insensitive).
    for existing_user in user_profiles:

        if existing_user.lower() == username.lower():

            print("This username is already registered.")
            return

    # Register the new user.
    user_profiles[username] = {
        "username": username,
        "recycled_items": 0
    }

    # Create shared records for the new user.
    user_points[username] = 0
    recycling_history[username] = []

    print("\nRegistration successful!")
    print("Welcome to EcoSort,", username)


# ------------------------------------------------------------
# 2. VIEW USER PROFILE
# ------------------------------------------------------------

def view_profile():

    print("\n========== USER PROFILE ==========")

    username = input("Enter your username: ").strip()

    # Check whether the user exists.
    if username not in user_profiles:

        print("User not found. Please register first.")
        return

    # Get user information.
    profile = user_profiles[username]

    total_points = user_points.get(username, 0)

    recycled_items = recycling_history.get(username, [])

    print("\nUsername:", profile["username"])

    print("Total ECO Points:", total_points)

    print("Number of Recycled Items:", len(recycled_items))

    # Display recycled items.
    print("\n========== RECYCLING HISTORY ==========")

    if len(recycled_items) == 0:

        print("No recycled items recorded yet.")

    else:

        for item in recycled_items:

            print("-", item)

    # Display animal badges.
    print("\n========== ACHIEVEMENTS ==========")

    if username in user_badges and len(user_badges[username]) > 0:

        for badge in user_badges[username]:

            print("-", badge)

    else:

        print("No badges unlocked yet.")


# ------------------------------------------------------------
# 3. DISPLAY LEADERBOARD
# ------------------------------------------------------------

def display_leaderboard():

    print("\n========== ECOSORT LEADERBOARD ==========")

    # Check whether any users are registered.
    if len(user_profiles) == 0:

        print("No registered users yet.")
        return

    # Create a list of users and their points.
    leaderboard = []

    for username in user_profiles:

        points = user_points.get(username, 0)

        leaderboard.append((username, points))

    # Sort users from highest to lowest points.
    leaderboard.sort(key=lambda user: user[1], reverse=True)

    print("\nRank       Username          ECO Points")
    print("-----------------------------------------")

    # Display rankings.
    rank = 1

    for username, points in leaderboard:

        print(rank, "         ", username, "          ", points)

        rank += 1

    print("-----------------------------------------")


# ------------------------------------------------------------
# 4. FIND USER RANK
# ------------------------------------------------------------

def find_user_rank(username):

    # Check whether the user is registered.
    if username not in user_profiles:

        print("User not found.")
        return None

    # Create a sorted leaderboard.
    leaderboard = []

    for user in user_profiles:

        points = user_points.get(user, 0)

        leaderboard.append((user, points))

    leaderboard.sort(key=lambda user: user[1], reverse=True)

    # Find the user's position.
    rank = 1

    for user, points in leaderboard:

        if user == username:

            print("\n========== YOUR RANK ==========")
            print("Username:", username)
            print("ECO Points:", points)
            print("Your Rank:", rank)

            return rank

        rank += 1

    return None


# ============================================================
# END OF STUDENT 4 SECTION
# ============================================================

# ============================================================
# ECOSORT MAIN MENU
# Connects all four students' sections
# ============================================================

def main_menu():

    while True:

        print("\n")
        print("========================================")
        print("          WELCOME TO ECOSORT")
        print("       Recycle Today, Save Tomorrow!")
        print("========================================")

        print("\n1. Register New User")
        print("2. Search Recycling Item")
        print("3. View Recycling Guide")
        print("4. Recycle an Item")
        print("5. View ECO Points")
        print("6. View Animal Badges")
        print("7. View User Profile")
        print("8. View Leaderboard")
        print("9. Find My Rank")
        print("10. Random Environmental Tip")
        print("11. Display All Items")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        # 1. Register user
        if choice == "1":

            register_user()

        # 2. Search recycling item
        elif choice == "2":

            search_item()

        # 3. View recycling guide
        elif choice == "3":

            show_recycling_guide()

        # 4. Recycle an item
        elif choice == "4":

            username = input("Enter your username: ").strip()
            item_name = input("Enter item name: ").strip()

            if username not in user_profiles:
                print("Please register before recycling.")

            else:
                # Find the correct database item name.
                matched_item = None

                for item in recycling_database:

                    if item.lower() == item_name.lower():
                        matched_item = item
                        break

                if matched_item is None:
                    print("Item not found in the database.")

                else:
                    recycle_item(username, matched_item)

        # 5. View ECO Points
        elif choice == "5":

            username = input("Enter your username: ").strip()

            if username in user_profiles:
                calculate_total(username)
            else:
                print("User not found.")

        # 6. View animal badges
        elif choice == "6":

            username = input("Enter your username: ").strip()

            if username in user_profiles:
                check_badges(username)
                display_badges(username)
            else:
                print("User not found.")

        # 7. View user profile
        elif choice == "7":

            view_profile()

        # 8. View leaderboard
        elif choice == "8":

            display_leaderboard()

        # 9. Find user rank
        elif choice == "9":

            username = input("Enter your username: ").strip()

            find_user_rank(username)

        # 10. Environmental tip
        elif choice == "10":

            show_random_tip()

        # 11. Display all available items
        elif choice == "11":

            display_all_items()

        # 0. Exit application
        elif choice == "0":

            print("\nThank you for using EcoSort!")
            print("Keep recycling and protecting our planet!")
            print("Goodbye!")

            break

        else:

            print("\nInvalid choice. Please try again.")


# ============================================================
# START ECOSORT APPLICATION
# ============================================================

main_menu()
