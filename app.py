import os
import io
import sqlite3
import secrets

from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session, flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_item
from badges import BADGES, get_environmental_fact
from ai_recognition import recognize_waste


app = Flask(__name__)

app.secret_key = (
    os.environ.get("SECRET_KEY") or secrets.token_hex(32)
)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

DB_PATH = os.environ.get(
    "ECOSORT_DB",
    os.path.join(app.instance_path, "ecosort.sqlite3")
)

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


# ==========================================
# POINTS
# ==========================================

POINTS = {
    "Plastic": 10,
    "Paper & Cardboard": 15,
    "Glass": 25,
    "Metal": 40,
    "Batteries & Special Waste": 55,
    "Organic": 10,
    "Textiles": 15
}


# ==========================================
# AI RECOGNITION CATEGORIES
# ==========================================

AI_LABELS = {
    "battery": {
        "category": "Batteries & Special Waste",
        "recyclable": True
    },

    "biological": {
        "category": "Organic",
        "recyclable": True
    },

    "brown-glass": {
        "category": "Glass",
        "recyclable": True
    },

    "green-glass": {
        "category": "Glass",
        "recyclable": True
    },

    "white-glass": {
        "category": "Glass",
        "recyclable": True
    },

    "cardboard": {
        "category": "Paper & Cardboard",
        "recyclable": True
    },

    "paper": {
        "category": "Paper & Cardboard",
        "recyclable": True
    },

    "clothes": {
        "category": "Textiles",
        "recyclable": True
    },

    "shoes": {
        "category": "Textiles",
        "recyclable": True
    },

    "metal": {
        "category": "Metal",
        "recyclable": True
    },

    "plastic": {
        "category": "Plastic",
        "recyclable": True
    },

    "trash": {
        "category": "General Waste",
        "recyclable": False
    }
}


AI_INSTRUCTIONS = {
    "Plastic": "Check that the item is accepted locally. Empty and rinse containers.",
    "Paper & Cardboard": "Keep paper and cardboard clean and dry.",
    "Glass": "Rinse glass containers and use an appropriate glass collection point.",
    "Metal": "Empty and rinse metal containers before recycling.",
    "Batteries & Special Waste": "Take batteries to a designated collection point.",
    "Organic": "Use an organic waste or compost collection service.",
    "Textiles": "Donate wearable items or use a textile collection point.",
    "General Waste": "This item was classified as general waste. Check local disposal guidance."
}


# ==========================================
# DATABASE CONNECTION
# ==========================================

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():

    with db() as c:

        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE COLLATE NOCASE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS submissions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item TEXT NOT NULL,
            category TEXT NOT NULL,
            points INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)


init_db()


# ==========================================
# LOGIN SYSTEM
# ==========================================

def login_required(fn):

    @wraps(fn)
    def wrapped(*a, **kw):

        if "user_id" not in session:

            if request.path.startswith("/api/") or request.path in (
                "/dashboard",
                "/recycle",
                "/search",
                "/history",
                "/badges",
                "/eco-fact",
                "/recognize-image"
            ):

                return jsonify(
                    success=False,
                    message="Please log in first."
                ), 401

            return redirect(url_for("auth"))

        return fn(*a, **kw)

    return wrapped


def current_user():

    with db() as c:

        return c.execute(
            "SELECT id, username FROM users WHERE id=?",
            (session.get("user_id"),)
        ).fetchone()


# ==========================================
# POINTS AND HISTORY
# ==========================================

def points_for(uid):

    with db() as c:

        return c.execute(
            """
            SELECT COALESCE(SUM(points), 0)
            FROM submissions
            WHERE user_id=?
            """,
            (uid,)
        ).fetchone()[0]


def history_for(uid):

    with db() as c:

        rows = c.execute(
            """
            SELECT item, category, points, created_at
            FROM submissions
            WHERE user_id=?
            ORDER BY id
            """,
            (uid,)
        ).fetchall()

    return [
        {
            "item": r["item"],
            "category": r["category"],
            "points": r["points"],
            "date": r["created_at"]
        }
        for r in rows
    ]


# ==========================================
# BADGES
# ==========================================

def badges_for(total):

    return {
        name: {
            "emoji": info["emoji"],
            "points_required": info["points"],
            "rarity": info["rarity"],
            "unlocked": total >= info["points"],
            "earned_date": None
        }

        for name, info in BADGES.items()
    }


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():

    if session.get("user_id"):
        return render_template("index.html")

    return redirect(url_for("auth"))


# ==========================================
# AUTHENTICATION PAGE
# ==========================================

@app.route("/auth")
def auth():

    if session.get("user_id"):
        return redirect(url_for("home"))

    return render_template("auth.html")


# ==========================================
# REGISTER
# ==========================================

@app.route("/register", methods=["POST"])
def register():

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not (3 <= len(username) <= 20) or not username.replace("_", "").isalnum():

        flash(
            "Username must be 3–20 letters, numbers, or underscores."
        )

        return redirect(url_for("auth"))

    if len(password) < 8:

        flash("Password must be at least 8 characters.")

        return redirect(url_for("auth"))

    try:

        with db() as c:

            c.execute(
                """
                INSERT INTO users(
                    username,
                    password_hash,
                    created_at
                )
                VALUES (?, ?, ?)
                """,

                (
                    username,
                    generate_password_hash(password),
                    datetime.now().strftime("%Y-%m-%d %H:%M")
                )
            )

        flash("Account created! Please log in.")

    except sqlite3.IntegrityError:

        flash("That username is already taken.")

    return redirect(url_for("auth"))


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["POST"])
def login():

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    with db() as c:

        user = c.execute(
            """
            SELECT *
            FROM users
            WHERE username=? COLLATE NOCASE
            """,
            (username,)
        ).fetchone()

    if not user or not check_password_hash(
        user["password_hash"],
        password
    ):

        flash("Incorrect username or password.")

        return redirect(url_for("auth"))

    session.clear()

    session["user_id"] = user["id"]

    return redirect(url_for("home"))


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("auth"))


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/dashboard")
@login_required
def dashboard():

    u = current_user()

    total = points_for(u["id"])

    hist = history_for(u["id"])

    b = badges_for(total)

    return jsonify(
        username=u["username"],
        total_points=total,
        history=hist,
        badges=b,
        badge_count=sum(
            x["unlocked"] for x in b.values()
        ),
        environmental_fact=get_environmental_fact()
    )


# ==========================================
# SEARCH
# ==========================================

@app.route("/search", methods=["POST"])
@login_required
def search():

    data = request.get_json(silent=True) or {}

    name = data.get("item", "").strip()

    if not name:

        return jsonify(
            success=False,
            message="Enter an item."
        )

    item = get_item(name)

    if not item:

        return jsonify(
            success=False,
            message="Item not found in the recycling database."
        )

    return jsonify(
        success=True,
        item=name,
        category=item["category"],
        recyclable=item["recyclable"],
        instructions=item["instructions"]
    )


# ==========================================
# AI IMAGE RECOGNITION
# ==========================================

@app.route("/recognize-image", methods=["POST"])
@login_required
def recognize_image():

    if "image" not in request.files:

        return jsonify(
            success=False,
            error="Please upload an image."
        ), 400

    image = request.files["image"]

    if not image.filename:

        return jsonify(
            success=False,
            error="No image selected."
        ), 400

    if not image.mimetype.startswith("image/"):

        return jsonify(
            success=False,
            error="Please upload a valid image."
        ), 400

    image_bytes = image.read(5 * 1024 * 1024 + 1)

    if len(image_bytes) > 5 * 1024 * 1024:

        return jsonify(
            success=False,
            error="Image must be smaller than 5 MB."
        ), 400

    result = recognize_waste(image_bytes)

    if not result.get("success"):

        session.pop("ai_prediction", None)

        return jsonify(result)

    prediction = result.get("prediction", "").lower()

    if prediction not in AI_LABELS:

        session.pop("ai_prediction", None)

        return jsonify(
            success=False,
            error="Unsupported waste category."
        )

    category_info = AI_LABELS[prediction]

    session["ai_prediction"] = prediction

    return jsonify(
        success=True,
        item=prediction,
        prediction=prediction,
        category=category_info["category"],
        recyclable=category_info["recyclable"],
        instructions=AI_INSTRUCTIONS[category_info["category"]],
        confidence=result.get("confidence", 0),
        needs_confirmation=True
    )


# ==========================================
# RECYCLE ITEM AND AWARD POINTS
# ==========================================

@app.route("/recycle", methods=["POST"])
@login_required
def recycle():

    data = request.get_json(silent=True) or {}

    name = data.get("item", "").strip()

    category = data.get("category", "").strip()

    if data.get("confirmed") is not True:

        return jsonify(
            success=False,
            message="Please confirm you actually recycled this item."
        ), 400

    if not name:

        return jsonify(
            success=False,
            message="Item name is required."
        ), 400

    # First check the normal recycling database.
    item = get_item(name)

    if item:

        if not item.get("recyclable") or item["category"] != category:

            return jsonify(
                success=False,
                message="Choose a supported recyclable item and its correct category."
            ), 400

        pts = POINTS.get(category)

        if pts is None:

            return jsonify(
                success=False,
                message="This category does not have a points value."
            ), 400

    else:

        # Otherwise, check whether this item was
        # recognized by the AI in the current session.
        prediction = session.get("ai_prediction")

        if not prediction or name.lower() != prediction:

            return jsonify(
                success=False,
                message="Please recognize the item again before submitting."
            ), 400

        category_info = AI_LABELS.get(prediction)

        if not category_info:

            return jsonify(
                success=False,
                message="Unsupported AI category."
            ), 400

        if not category_info["recyclable"]:

            return jsonify(
                success=False,
                message="General waste does not earn recycling points."
            ), 400

        if category_info["category"] != category:

            return jsonify(
                success=False,
                message="The selected category does not match the AI result."
            ), 400

        pts = POINTS.get(category)

        if pts is None:

            return jsonify(
                success=False,
                message="This category does not have a points value."
            ), 400

        name = prediction

        session.pop("ai_prediction", None)

    # Save the submission.
    uid = session["user_id"]

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with db() as c:

        c.execute(
            """
            INSERT INTO submissions(
                user_id,
                item,
                category,
                points,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,

            (uid, name, category, pts, now)
        )

    total = points_for(uid)

    badges = badges_for(total)

    new_badges = [
        n
        for n, x in badges.items()
        if x["points_required"] <= total
        and x["points_required"] > total - pts
    ]

    return jsonify(
        success=True,
        points_earned=pts,
        total_points=total,
        new_badges=new_badges,
        history=history_for(uid),
        badges=badges,
        badge_count=sum(
            x["unlocked"] for x in badges.values()
        )
    )


# ==========================================
# HISTORY
# ==========================================

@app.route("/history")
@login_required
def history():

    return jsonify(
        history=history_for(session["user_id"])
    )


# ==========================================
# BADGES
# ==========================================

@app.route("/badges")
@login_required
def badges():

    b = badges_for(
        points_for(session["user_id"])
    )

    return jsonify(
        badges=b,
        count=sum(
            x["unlocked"] for x in b.values()
        )
    )


# ==========================================
# ENVIRONMENTAL FACT
# ==========================================

@app.route("/eco-fact")
@login_required
def eco_fact():

    return jsonify(
        fact=get_environmental_fact()
    )


# ==========================================
# PROFILE
# ==========================================

@app.route("/profile")
@login_required
def profile():

    u = current_user()

    total = points_for(u["id"])

    return render_template(
        "profile.html",
        username=u["username"],
        total=total,
        history=history_for(u["id"])
    )


# ==========================================
# LEADERBOARD
# ==========================================

@app.route("/leaderboard")
@login_required
def leaderboard():

    with db() as c:

        rows = c.execute(
            """
            SELECT
                u.username,
                COALESCE(SUM(s.points), 0) points,
                COUNT(s.id) items

            FROM users u

            LEFT JOIN submissions s
                ON s.user_id = u.id

            GROUP BY u.id

            ORDER BY
                points DESC,
                u.username COLLATE NOCASE

            LIMIT 100
            """
        ).fetchall()

    return render_template(
        "leaderboard.html",
        rows=rows,
        username=current_user()["username"]
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)