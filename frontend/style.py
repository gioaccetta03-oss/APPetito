# -*- coding: utf-8 -*-
"""Names, labels, emojis -- no logic. Change the look of the app from here."""

APP_NAME = "APPetito"
TAGLINE = "A data-driven matching platform that measures its environmental impact."

KIND_EMOJI = {"food": "🍱", "meal": "🍽️"}
KIND_LABEL = {"food": "Food", "meal": "Meal"}

DIET_EMOJI = {
    "gluten_free": "🌾",
    "vegan": "🌱",
    "vegetarian": "🥦",
    "lactose_free": "🥛",
    "halal": "☪️",
    "nut_free": "🥜",
    "egg_free": "🥚",
}

DIET_LABEL = {
    "gluten_free": "Gluten-free",
    "vegan": "Vegan",
    "vegetarian": "Vegetarian",
    "lactose_free": "Lactose-free",
    "halal": "Halal",
    "nut_free": "Nut-free",
    "egg_free": "Egg-free",
}

# Settings -> Location: a short list of real places around Rennes the demo
# user can pick as "where I am" (item 13). Keys double as `users.location_name`.
LOCATIONS = {
    "Rennes centre": (48.1173, -1.6778),
    "Campus Ker Lann (Bruz)": (48.0496, -1.7355),
    "Villejean": (48.1295, -1.6895),
}
DEFAULT_LOCATION = "Rennes centre"
