import math
import random
from decimal import Decimal
from fractions import Fraction
import itertools
import datetime
import string
import collections
import statistics
import engine.corpus

def pluralize(word, count):
    if count == 1:
        return word
    # Handle some common irregulars and endings
    if word.endswith("y") and not word[-2] in "aeiou":
        return word[:-1] + "ies"
    if word.endswith(("ch", "sh", "x", "s", "z")):
        return word + "es"
    if word.endswith("f"):
        return word[:-1] + "ves"
    if word.endswith("fe"):
        return word[:-2] + "ves"
    if word.endswith("man"):
        return word[:-3] + "men"
    if word.lower() in {"bottle", "table", "chair", "bag", "book", "car", "truck", "pillow", "pen", "fan"}:
        return word + "s"
    return word + "s"

def item_display_name(item_name, qty):
    # For items where a unit is needed, e.g., "pair of shoes"
    if item_name.lower().startswith("pair of"):
        return f"{qty} {item_name}"
    if item_name.lower() in {"shoes", "scissors", "trousers", "pants"}:
        return f"{qty} {item_name}"
    return f"{qty} {pluralize(item_name, qty)}"

def singularize_item(item_name):
    if item_name.lower().startswith("pair of"):
        return item_name
    if item_name.endswith("ies"):
        return item_name[:-3] + "y"
    if item_name.endswith("es"):
        return item_name[:-2]
    if item_name.endswith("s"):
        return item_name[:-1]
    return item_name

def format_currency(value, currency, decimals=2):
    try:
        value = float(value)
    except Exception:
        value = Decimal(str(value))
    if int(value) == value or decimals == 0:
        return f"{currency} {int(value)}"
    else:
        return f"{currency} {value:.2f}"

# 1. Arithmetic / Multi-Step Shopping
def gen_shopping_total_change(rng: random.Random):
    ITEMS = engine.corpus.ITEMS_WITH_PRICES
    CURRENCIES = engine.corpus.CURRENCIES
    PEOPLE = engine.corpus.PEOPLE
    person = rng.choice(PEOPLE)
    currency = rng.choice(CURRENCIES)
    # Get item names and prices
    item1 = rng.choice(ITEMS)
    item2 = rng.choice(ITEMS)
    while item2[0] == item1[0]:
        item2 = rng.choice(ITEMS)
    name1 = item1[0]
    price1 = item1[1]
    name2 = item2[0]
    price2 = item2[1]
    qty1 = rng.randint(1, 4)
    qty2 = rng.randint(1, 3)
    total_cost = price1 * qty1 + price2 * qty2
    paid = total_cost + rng.randint(10, 50)
    change = paid - total_cost

    display1 = item_display_name(name1, qty1)
    display2 = item_display_name(name2, qty2)

    distractors = engine.corpus.numeric_distractors(
        correct=change,
        rng=rng,
        mistake_candidates=[
            paid - (price1 * (qty1+1) + price2 * qty2),
            paid - (price1 * qty1 + price2 * (qty2+1)),
            paid - (price1 * (qty1-1 if qty1>1 else qty1) + price2 * qty2),
            paid - (price1 * qty1 + price2 * (qty2-1 if qty2>1 else qty2)),
        ],
        allow_negative=False,
        prefix=f"{currency} ",
        decimals=0,
        min_value=0,
    )
    question = (
        f"{person} buys {display1} and {display2}."
        f" Each {singularize_item(name1)} costs {format_currency(price1, currency, 0)}, "
        f"and each {singularize_item(name2)} costs {format_currency(price2, currency, 0)}."
        f" {person} pays {format_currency(paid, currency, 0)}."
        f" How much change does {person} get?"
    )
    explanation = (
        f"Total cost = {qty1} × {format_currency(price1, currency, 0)} + {qty2} × {format_currency(price2, currency, 0)} = "
        f"{format_currency(price1*qty1, currency, 0)} + {format_currency(price2*qty2, currency, 0)} = {format_currency(total_cost, currency, 0)}.\n"
        f"Change = Paid - Total cost = {format_currency(paid, currency, 0)} - {format_currency(total_cost, currency, 0)} = {format_currency(change, currency, 0)}."
    )
    return engine.corpus.build_question(
        topic="Arithmetic",
        subtopic="Multi-Step Shopping",
        question=question,
        correct_answer=format_currency(change, currency, 0),
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(28, 45),
    )

# 2. Percentages / Percent & Discount
def gen_percent_discount_sale_price(rng: random.Random):
    ITEMS = engine.corpus.ITEMS_WITH_PRICES
    CURRENCIES = engine.corpus.CURRENCIES
    item = rng.choice(ITEMS)
    item_name = item[0]
    price = item[1]
    currency = rng.choice(CURRENCIES)
    # For items that need units, add "pair of" if appropriate
    if item_name.lower() in {"shoes", "sandals", "sneakers", "gloves"}:
        item_label = f"a pair of {item_name}"
    elif item_name.lower() in {"trousers", "pants", "scissors"}:
        item_label = f"a pair of {item_name}"
    elif item_name.lower() in {"bottle", "box", "bag"}:
        item_label = f"a {item_name}"
    else:
        item_label = f"a {item_name}"

    discount_pct = rng.choice([10, 15, 20, 25, 30, 35, 40])
    price_decimal = Decimal(str(price))
    discount_amt = (price_decimal * Decimal(discount_pct) / Decimal(100)).quantize(Decimal("0.01"))
    sale_price = (price_decimal - discount_amt).quantize(Decimal("0.01"))
    distractors = engine.corpus.numeric_distractors(
        correct=float(sale_price),
        rng=rng,
        mistake_candidates=[
            float((price_decimal - (price_decimal * Decimal(discount_pct+5) / Decimal(100)).quantize(Decimal("0.01"))).quantize(Decimal("0.01"))),
            float((price_decimal - (price_decimal * Decimal(discount_pct-5) / Decimal(100)).quantize(Decimal("0.01"))).quantize(Decimal("0.01"))),
            float((price_decimal + discount_amt).quantize(Decimal("0.01"))),
            float((price_decimal * (Decimal(1) - Decimal(discount_pct)/Decimal(100))).quantize(Decimal("0.01"))),
        ],
        allow_negative=False,
        prefix=f"{currency} ",
        decimals=2,
        min_value=0,
    )
    question = (
        f"{item_label.capitalize()} is priced at {format_currency(price, currency, 2)}."
        f" If there is a {discount_pct}% discount, what is the sale price?"
    )
    explanation = (
        f"Discount = {discount_pct}% of {format_currency(price, currency, 2)} = "
        f"{format_currency(discount_amt, currency, 2)}.\n"
        f"Sale price = {format_currency(price, currency, 2)} - {format_currency(discount_amt, currency, 2)} = {format_currency(sale_price, currency, 2)}."
    )
    return engine.corpus.build_question(
        topic="Percentages",
        subtopic="Percent & Discount",
        question=question,
        correct_answer=format_currency(sale_price, currency, 2),
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(25, 45),
    )

# 3. Ratios / Ratio Sharing
def gen_ratio_sharing_total(rng: random.Random):
    PEOPLE = engine.corpus.PEOPLE
    CURRENCIES = engine.corpus.CURRENCIES
    person1, person2 = engine.corpus.sample_distinct(PEOPLE, 2, rng)
    currency = rng.choice(CURRENCIES)
    a = rng.randint(2, 7)
    b = rng.randint(2, 7)
    while a == b:
        b = rng.randint(2, 7)
    total = rng.randint(100, 400)
    total = total - (total % (a + b))
    share1 = total * a // (a + b)
    share2 = total - share1
    distractors = engine.corpus.numeric_distractors(
        correct=share1,
        rng=rng,
        mistake_candidates=[
            total * b // (a + b),
            total * a // (a + b + 1),
            total * (a+1) // (a + b),
            total * a // (a + b - 1) if (a + b - 1) > 0 else 1,
        ],
        allow_negative=False,
        prefix=currency+" ",
        decimals=0,
        min_value=0,
        max_value=total,
    )
    question = (
        f"{person1} and {person2} share {format_currency(total, currency, 0)} in the ratio {a}:{b}."
        f" How much does {person1} get?"
    )
    explanation = (
        f"Total parts = {a}+{b} = {a+b}.\n"
        f"{person1}'s share = (Total × {a}) / ({a+b}) = ({format_currency(total, currency, 0)} × {a}) / {a+b} = {format_currency(share1, currency, 0)}."
    )
    return engine.corpus.build_question(
        topic="Ratios",
        subtopic="Ratio Sharing",
        question=question,
        correct_answer=format_currency(share1, currency, 0),
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(26, 42),
    )

# 4. Motion / Speed Distance Time
def gen_speed_distance_time(rng: random.Random):
    VEHICLES = engine.corpus.VEHICLES_TEXT
    CITIES = engine.corpus.CITIES
    vehicle = rng.choice(VEHICLES)
    city1, city2 = engine.corpus.sample_distinct(CITIES, 2, rng)
    speed = rng.randint(30, 90)
    time_hr = rng.randint(2, 5)
    distance = speed * time_hr
    alt1 = (speed+10)*time_hr
    alt2 = speed*(time_hr+1)
    alt3 = abs(distance - rng.randint(10, 30))
    alt4 = distance + rng.randint(10, 30)
    candidate_nums = [alt1, alt2, alt3, alt4]
    distractors = engine.corpus.numeric_distractors(
        correct=distance,
        rng=rng,
        mistake_candidates=candidate_nums,
        allow_negative=False,
        decimals=0,
        min_value=0,
    )
    def add_km(option):
        if isinstance(option, str) and option.endswith("km"):
            return option
        return f"{int(float(option))} km"
    distractors = [add_km(opt) for opt in distractors]
    correct_answer = f"{distance} km"
    question = (
        f"A {vehicle} travels from {city1} to {city2} at {speed} km/h for {time_hr} hours."
        f" What is the total distance covered?"
    )
    explanation = (
        f"Distance = Speed × Time = {speed} km/h × {time_hr} h = {distance} km."
    )
    return engine.corpus.build_question(
        topic="Motion",
        subtopic="Speed Distance Time",
        question=question,
        correct_answer=correct_answer,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(25, 40),
    )

# 5. Statistics / Mean & Missing Value
def gen_mean_missing_score(rng: random.Random):
    PEOPLE = engine.corpus.PEOPLE
    SUBJECTS = ["Maths", "Science", "English", "History", "Geography"]
    person = rng.choice(PEOPLE)
    subject = rng.choice(SUBJECTS)
    n = rng.randint(4, 6)
    scores = [rng.randint(45, 98) for _ in range(n-1)]
    mean = rng.randint(60, 95)
    total = mean * n
    missing_score = total - sum(scores)
    if missing_score < 0 or missing_score > 100:
        mean = (sum(scores) + rng.randint(55, 95)) // n
        total = mean * n
        missing_score = total - sum(scores)
        if missing_score < 0 or missing_score > 100:
            missing_score = max(0, min(100, missing_score))
    distractors = engine.corpus.numeric_distractors(
        correct=missing_score,
        rng=rng,
        mistake_candidates=[
            mean * (n-1) - sum(scores),
            mean,
            sum(scores) // (n-1),
            missing_score + rng.choice([-5, 5]),
        ],
        allow_negative=False,
        decimals=0,
        min_value=0,
        max_value=100,
    )
    question = (
        f"{person} scored {', '.join(str(s) for s in scores)} in {subject} out of {n} tests."
        f" If the average score is {mean}, what was the score in the last test?"
    )
    explanation = (
        f"Total score = Average × Number of tests = {mean} × {n} = {total}.\n"
        f"Missing score = Total score - sum of given scores = {total} - {sum(scores)} = {missing_score}."
    )
    return engine.corpus.build_question(
        topic="Statistics",
        subtopic="Mean & Missing Value",
        question=question,
        correct_answer=str(missing_score),
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(30, 55),
    )

GENERATORS = [
    gen_shopping_total_change,
    gen_percent_discount_sale_price,
    gen_ratio_sharing_total,
    gen_speed_distance_time,
    gen_mean_missing_score,
]
