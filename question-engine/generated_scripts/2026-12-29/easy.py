import random
import math
import string
from engine.corpus import (
    PEOPLE,
    CITIES,
    ITEMS_WITH_PRICES,
    MONTHS,
    DAYS_OF_WEEK,
    sample_distinct,
    format_number,
    numeric_distractors,
    format_time_12h,
    time_12h_distractors,
    SHAPE_FACTS,
    build_question,
    CATEGORY_DISPLAY_NAMES,
    VERBAL_ANALOGIES,
    ODD_ONE_OUT_GROUPS,
    EMOJI_CATEGORIES,
)

# 1. Visual Patterns / ABC & ABBC Patterns: Multi-element repeating emoji patterns
def gen_visual_pattern_emoji(rng: random.Random):
    # Build a short emoji pattern, e.g., 🦄🐶🦄🐶🦄🐶...
    emoji_cats = sample_distinct(EMOJI_CATEGORIES, 3, rng)
    # Pick 3 emojis (category display names)
    em1 = CATEGORY_DISPLAY_NAMES[emoji_cats[0]]
    em2 = CATEGORY_DISPLAY_NAMES[emoji_cats[1]]
    em3 = CATEGORY_DISPLAY_NAMES[emoji_cats[2]]
    # Choose pattern: ABCABC... or ABBCABBC...
    pattern_type = rng.choice(["ABC", "ABBC"])
    length = rng.randint(7, 10)
    pattern = []
    if pattern_type == "ABC":
        base = [em1, em2, em3]
        for i in range(length):
            pattern.append(base[i % 3])
        missing_idx = rng.randint(2, length - 1)
    else:
        base = [em1, em2, em2, em3]
        for i in range(length):
            pattern.append(base[i % 4])
        missing_idx = rng.randint(3, length - 1)
    correct_answer = pattern[missing_idx]
    # Replace one element with a blank
    shown_pattern = pattern.copy()
    shown_pattern[missing_idx] = "___"
    question = (
        f"Look at the pattern: {' '.join(shown_pattern)}\n"
        f"What comes in the blank?"
    )
    # Fix: rng.choice(list(...)) instead of dict_values
    all_emojis = list(CATEGORY_DISPLAY_NAMES.values())
    distractor_pool = [em1, em2, em3]
    while len(distractor_pool) < 4:
        candidate = rng.choice(all_emojis)
        if candidate not in distractor_pool:
            distractor_pool.append(candidate)
    options = sample_distinct(distractor_pool, 4, rng)
    if correct_answer not in options:
        options[rng.randint(0, 3)] = correct_answer
    explanation = (
        f"This is a repeating {'ABC' if pattern_type=='ABC' else 'ABBC'} pattern. "
        f"Each {pattern_type} block has {em1}, {em2}, {em3}. "
        f"The blank is position {missing_idx+1}, so the answer is {correct_answer}."
    )
    return build_question(
        topic="Visual Patterns",
        subtopic="ABC & ABBC Patterns",
        question=question,
        correct_answer=correct_answer,
        distractors=[opt for opt in options if opt != correct_answer],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(12, 22),
    )

# 2. Arithmetic / Addition Word Problem: Short relatable story with 2-digit addition
def gen_addition_story(rng: random.Random):
    name1, name2 = sample_distinct(PEOPLE, 2, rng)
    city = rng.choice(CITIES)
    # Fix: Use only item names, not unpacking
    item = rng.choice([item[0] for item in ITEMS_WITH_PRICES if isinstance(item, (list, tuple)) and len(item) > 0])
    a = rng.randint(10, 49)
    b = rng.randint(10, 49)
    total = a + b
    question = (
        f"{name1} and {name2} went to {city} and bought {item}s. "
        f"{name1} bought {a}, {name2} bought {b}. "
        f"How many {item}s did they buy together?"
    )
    options = numeric_distractors(total, rng, mistake_candidates=[a, b, total-1, total+1], allow_negative=False, decimals=0, min_value=1, max_value=99)
    explanation = (
        f"Add the numbers: {a} + {b} = {total}. "
        f"Total {item}s bought = {total}."
    )
    return build_question(
        topic="Arithmetic",
        subtopic="Addition Word Problem",
        question=question,
        correct_answer=str(total),
        distractors=[str(o) for o in options if o != total],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(14, 28),
    )

# 3. Numbers / Even & Odd Counting: Count even or odd values in a small list
def gen_even_odd_count(rng: random.Random):
    count = rng.randint(6, 8)
    nums = [rng.randint(1, 30) for _ in range(count)]
    even_or_odd = rng.choice(["even", "odd"])
    if even_or_odd == "even":
        correct = sum(1 for n in nums if n % 2 == 0)
    else:
        correct = sum(1 for n in nums if n % 2 == 1)
    question = (
        f"Numbers: {', '.join(str(n) for n in nums)}\n"
        f"How many are {even_or_odd} numbers?"
    )
    # Distractors: close counts, possible confusion
    options = numeric_distractors(correct, rng, mistake_candidates=[correct-1, correct+1, count-correct], allow_negative=False, decimals=0, min_value=0, max_value=count)
    explanation = (
        f"Go through each number and check if it's {even_or_odd}.\n"
        f"Total {even_or_odd} numbers: {correct}."
    )
    return build_question(
        topic="Numbers",
        subtopic="Even & Odd Counting",
        question=question,
        correct_answer=str(correct),
        distractors=[str(o) for o in options if o != correct],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(12, 21),
    )

# 4. Calendar / Days & Months: Days of week forward/backward or days in a given non-Feb month
def gen_calendar_days_month(rng: random.Random):
    # Use both days in month and day-of-week forward/backward for diversity
    if rng.random() < 0.55:
        # Days in month (not February)
        month = rng.choice([m for m in MONTHS if m != "February"])
        # Days in month (assume non-leap year)
        days_in_month = {
            "January": 31,
            "March": 31,
            "April": 30,
            "May": 31,
            "June": 30,
            "July": 31,
            "August": 31,
            "September": 30,
            "October": 31,
            "November": 30,
            "December": 31,
        }
        correct = days_in_month[month]
        question = (
            f"How many days are there in the month of {month}?"
        )
        mistake_candidates = [28, 29, 30, 31]
        options = numeric_distractors(correct, rng, mistake_candidates=mistake_candidates, allow_negative=False, decimals=0, min_value=28, max_value=31)
        explanation = (
            f"{month} has {correct} days. Only February has 28 or 29 days."
        )
        est_sec = rng.randint(10, 16)
    else:
        # Days of week forward/backward
        days = list(DAYS_OF_WEEK)
        start_day = rng.choice(days)
        forward = rng.randint(1, 6)
        idx = days.index(start_day)
        new_idx = (idx + forward) % 7
        correct = days[new_idx]
        question = (
            f"If today is {start_day}, what day will it be {forward} days later?"
        )
        # Distractors: nearby days, wrap-around confusion
        distractor_idxs = [(new_idx + i) % 7 for i in [-1, 1, 2, -2] if (new_idx + i) % 7 != idx]
        distractor_pool = [days[i] for i in distractor_idxs if days[i] != correct]
        while len(distractor_pool) < 3:
            candidate = rng.choice(days)
            if candidate != correct and candidate not in distractor_pool:
                distractor_pool.append(candidate)
        options = sample_distinct([correct] + distractor_pool, 4, rng)
        explanation = (
            f"Move {forward} days forward from {start_day}: {start_day} → {days[(idx+1)%7]} → ... → {correct}."
        )
        est_sec = rng.randint(13, 23)
    return build_question(
        topic="Calendar",
        subtopic="Days & Months",
        question=question,
        correct_answer=str(correct),
        distractors=[str(o) for o in options if str(o) != str(correct)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=est_sec,
    )

GENERATORS = [
    gen_visual_pattern_emoji,
    gen_addition_story,
    gen_even_odd_count,
    gen_calendar_days_month,
]
