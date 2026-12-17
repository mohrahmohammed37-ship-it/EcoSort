recycling_database = {
    "plastic bottle": {
        "category": "Plastic",
        "recyclable": True,
        "instructions": "Empty, rinse, and place in the plastic recycling bin.",
        "points": 10
    },
    "newspaper": {
        "category": "Paper & Cardboard",
        "recyclable": True,
        "instructions": "Keep dry and place in the paper recycling bin.",
        "points": 15
    },
    "cardboard": {
        "category": "Paper & Cardboard",
        "recyclable": True,
        "instructions": "Flatten the cardboard before recycling.",
        "points": 15
    },
    "glass bottle": {
        "category": "Glass",
        "recyclable": True,
        "instructions": "Rinse the bottle and place it in the glass recycling bin.",
        "points": 25
    },
    "aluminum can": {
        "category": "Metal",
        "recyclable": True,
        "instructions": "Empty and rinse before recycling.",
        "points": 40
    },
    "battery": {
        "category": "Batteries & Special Waste",
        "recyclable": True,
        "instructions": "Take it to a designated battery collection point.",
        "points": 55
    },
    "food waste": {
        "category": "Organic",
        "recyclable": True,
        "instructions": "Place in an organic waste or compost collection bin.",
        "points": 10
    },
    "clothes": {
        "category": "Textiles",
        "recyclable": True,
        "instructions": "Donate wearable clothes or use a textile collection point.",
        "points": 15
    },
    "electronic waste": {
        "category": "Electronics",
        "recyclable": True,
        "instructions": "Take electronics to an approved e-waste collection point.",
        "points": 30
    }
}


def get_item(item_name):
    if not item_name:
        return None

    return recycling_database.get(item_name.strip().lower())