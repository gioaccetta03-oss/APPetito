# -*- coding: utf-8 -*-
"""Shared constants: table names, statuses, columns. No logic here, just names."""

# --- table names (kept plural so we never type the reserved words "user"/"match") ---
USERS = "users"
INGREDIENTS = "ingredients"
POSTS = "posts"
FOOD = "food"
MEALS = "meals"
POST_INGREDIENT = "post_ingredient"
MATCHES = "matches"
REVIEWS = "reviews"
VIEWS = "views"
CONVERSATIONS = "conversations"
MESSAGES = "messages"
REVIEW_LIKES = "review_likes"
FOLLOWS = "follows"
POST_PHOTOS = "post_photos"

ALL_TABLES = [
    USERS, INGREDIENTS, POSTS, FOOD, MEALS,
    POST_INGREDIENT, MATCHES, REVIEWS, VIEWS, CONVERSATIONS, MESSAGES,
    REVIEW_LIKES, FOLLOWS, POST_PHOTOS,
]

# tables that use a simple auto-incrementing "id" column (others use a
# natural key such as post_id, or no key at all like `views`)
ID_TABLES = [USERS, INGREDIENTS, POSTS, MATCHES, REVIEWS, CONVERSATIONS, MESSAGES]

# --- posts ---
KIND_FOOD = "food"
KIND_MEAL = "meal"
KINDS = [KIND_FOOD, KIND_MEAL]

STATUS_OPEN = "open"
STATUS_MATCHED = "matched"
STATUS_CLOSED = "closed"
POST_STATUSES = [STATUS_OPEN, STATUS_MATCHED, STATUS_CLOSED]

# --- matches ---
MATCH_REQUESTED = "requested"
MATCH_ACCEPTED = "accepted"
MATCH_REJECTED = "rejected"
MATCH_DONE = "done"
MATCH_STATUSES = [MATCH_REQUESTED, MATCH_ACCEPTED, MATCH_REJECTED, MATCH_DONE]

# --- simulated payments: generic method names only, nothing is ever charged ---
PAY_CASH = "cash"
PAY_TRANSFER = "transfer"
PAY_CARD_DEMO = "card_demo"
PAYMENT_METHODS = [PAY_CASH, PAY_TRANSFER, PAY_CARD_DEMO]

# --- diet columns, shared by `ingredients` (1 = safe) and `users` (1 = needed) ---
# On `ingredients`: 1 means "safe for this diet".
# On `users`: 1 means "this user needs this diet".
DIET_COLUMNS = [
    "gluten_free",
    "vegan",
    "vegetarian",
    "lactose_free",
    "halal",
    "nut_free",
    "egg_free",
]
