"""Evergreen Easy logic & math generators (10 rich archetypes)."""

from __future__ import annotations

import random
from typing import Callable, Dict, List

from ..corpus import (
    CATEGORY_DISPLAY_NAMES,
    EMOJI_CATEGORIES,
    ITEMS_WITH_PRICES,
    PEOPLE,
    SHAPE_FACTS,
    VERBAL_ANALOGIES,
    build_question,
    format_time_12h,
    numeric_distractors,
    sample_distinct,
    time_12h_distractors,
)


def gen_multi_pattern(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    pool = sample_distinct(EMOJI_CATEGORIES[cat_key], 5, rng)
    a, b, c = pool[0], pool[1], pool[2]
    pattern_type = rng.choice(["ABC", "ABBC", "ABAC", "AABC"])
    if pattern_type == "ABC":
        seq = f"{a}  {b}  {c}  {a}  {b}  ___"
        ans = c
        exp = f"Repeating block is ({a}, {b}, {c}), so {c} comes next."
    elif pattern_type == "ABBC":
        seq = f"{a}  {b}  {b}  {c}  {a}  {b}  {b}  ___"
        ans = c
        exp = f"Repeating block is ({a}, {b}, {b}, {c}), so {c} comes next."
    elif pattern_type == "ABAC":
        seq = f"{a}  {b}  {a}  {c}  {a}  {b}  {a}  ___"
        ans = c
        exp = f"Every odd spot is {a}; the even spots alternate {b} and {c}."
    else:
        seq = f"{a}  {a}  {b}  {c}  {a}  {a}  {b}  ___"
        ans = c
        exp = f"Repeating block is ({a}, {a}, {b}, {c}), so {c} comes next."
    distractors = [x for x in pool[:4] if x != ans]
    return build_question(
        topic="Visual Patterns",
        subtopic=f"{pattern_type} Sequence",
        question=f"What comes next in the pattern?\n\n{seq}",
        correct_answer=ans,
        distractors=distractors,
        explanation=exp,
        rng=rng,
        estimated_seconds=16,
    )


def gen_skip_sequence(rng: random.Random) -> Dict:
    step = rng.choice([2, 3, 4, 5, 6, 10])
    direction = rng.choice([1, -1])
    if direction == 1:
        start = rng.randint(2, 25)
    else:
        start = rng.randint(step * 6 + 2, step * 6 + 30)
    seq = [start + i * step * direction for i in range(5)]
    hide_idx = rng.choice([2, 3, 4])
    ans = seq[hide_idx]
    shown = "  ".join("___" if i == hide_idx else str(v) for i, v in enumerate(seq))
    verb = "increases" if direction == 1 else "decreases"
    return build_question(
        topic="Number Series",
        subtopic="Skip Counting",
        question=f"Find the missing number:\n\n{shown}",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[ans + step, ans - step, ans + 1], min_value=0),
        explanation=f"Each number {verb} by {step}, so the missing value is {ans}.",
        rng=rng,
        estimated_seconds=18,
    )


def gen_addition_word(rng: random.Random) -> Dict:
    person = rng.choice(PEOPLE)
    item = rng.choice(ITEMS_WITH_PRICES)[0]
    a = rng.randint(12, 49)
    b = rng.randint(11, 45)
    ans = a + b
    return build_question(
        topic="Arithmetic",
        subtopic="Addition Word Problem",
        question=f"{person} has {a} stickers and collects {b} more {item} stamps.\nHow many items does {person} have in total?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[a + b + 10, a + b - 10, abs(a - b)], min_value=1),
        explanation=f"{a} + {b} = {ans}.",
        rng=rng,
        estimated_seconds=18,
    )


def gen_subtraction_word(rng: random.Random) -> Dict:
    person = rng.choice(PEOPLE)
    a = rng.randint(28, 95)
    b = rng.randint(11, a - 6)
    ans = a - b
    return build_question(
        topic="Arithmetic",
        subtopic="Subtraction Word Problem",
        question=f"A jar holds {a} marbles. {person} takes out {b} marbles.\nHow many marbles remain in the jar?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[ans + 10, max(0, ans - 10), ans + 2], min_value=0),
        explanation=f"{a} − {b} = {ans} marbles remain.",
        rng=rng,
        estimated_seconds=18,
    )


def gen_multiplication_groups(rng: random.Random) -> Dict:
    groups = rng.randint(3, 9)
    each = rng.randint(3, 9)
    icon = rng.choice(EMOJI_CATEGORIES[rng.choice(["fruits", "objects", "food", "sports"])])
    ans = groups * each
    return build_question(
        topic="Arithmetic",
        subtopic="Equal Groups",
        question=f"{icon} There are {groups} boxes with {each} items in each box.\nHow many items are there altogether?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[groups + each, ans + each, max(1, ans - groups)], min_value=1),
        explanation=f"{groups} × {each} = {ans} items.",
        rng=rng,
        estimated_seconds=18,
    )


def gen_frequency_grid(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    pool = sample_distinct(EMOJI_CATEGORIES[cat_key], 4, rng)
    target, o1, o2, o3 = pool
    items = [target] * 4 + [o1] * 2 + [o2] * 2 + [o3] * 1
    rng.shuffle(items)
    grid = "\n".join("   ".join(items[i : i + 3]) for i in range(0, 9, 3))
    ask_most = rng.choice([True, False])
    ans = target if ask_most else o3
    distractors = [x for x in pool if x != ans]
    label = "MOST" if ask_most else "LEAST"
    cnt = 4 if ask_most else 1
    return build_question(
        topic="Visual Logic",
        subtopic="Frequency Grid",
        question=f"Which symbol appears the {label}?\n\n{grid}",
        correct_answer=ans,
        distractors=distractors,
        explanation=f"{ans} appears {cnt} time(s), which is the {label.lower()} in the 3×3 grid.",
        rng=rng,
        estimated_seconds=20,
    )


def gen_even_odd_count(rng: random.Random) -> Dict:
    nums = sample_distinct(range(2, 40), 7, rng)
    ask_even = rng.choice([True, False])
    word = "EVEN" if ask_even else "ODD"
    matching = [n for n in nums if (n % 2 == 0) == ask_even]
    count = len(matching)
    display = ",  ".join(str(n) for n in nums)
    return build_question(
        topic="Numbers",
        subtopic="Even & Odd Counting",
        question=f"How many {word} numbers are in this list?\n\n{display}",
        correct_answer=str(count),
        distractors=numeric_distractors(count, rng, mistake_candidates=[len(nums) - count, count + 1, max(0, count - 1)], min_value=0, max_value=7),
        explanation=f"The {word.lower()} numbers are {matching}, so there are {count}.",
        rng=rng,
        estimated_seconds=20,
    )


def gen_shape_sides_sum(rng: random.Random) -> Dict:
    s1, s2 = sample_distinct(SHAPE_FACTS, 2, rng)
    total = s1[2] + s2[2]
    return build_question(
        topic="Geometry",
        subtopic="Polygon Sides",
        question=f"Add the straight sides together:\n\n{s1[1]} ({s1[0]})  +  {s2[1]} ({s2[0]})  =  ?",
        correct_answer=str(total),
        distractors=numeric_distractors(total, rng, min_value=1, max_value=15),
        explanation=f"A {s1[1]} has {s1[2]} sides and a {s2[1]} has {s2[2]} sides: {s1[2]} + {s2[2]} = {total}.",
        rng=rng,
        estimated_seconds=16,
    )


def gen_clock_math(rng: random.Random) -> Dict:
    start_h = rng.randint(1, 12)
    start_m = rng.choice([0, 15, 30, 45])
    delta_h = rng.randint(1, 5)
    delta_m = rng.choice([0, 30])
    direction = rng.choice([1, -1])
    total_delta_m = direction * (delta_h * 60 + delta_m)
    ans = format_time_12h(start_h, start_m + total_delta_m)
    end_total_m = ((start_h % 12) * 60 + start_m + total_delta_m) % 720
    end_h, end_m = end_total_m // 60 or 12, end_total_m % 60
    start_str = format_time_12h(start_h, start_m)
    dur_str = f"{delta_h} hour(s)" + (f" and {delta_m} minutes" if delta_m else "")
    q_word = "after" if direction == 1 else "before"
    return build_question(
        topic="Time",
        subtopic="12-Hour Clock",
        question=f"A clock shows {start_str}.\nWhat time is it {dur_str} {q_word}?",
        correct_answer=ans,
        distractors=time_12h_distractors(end_h, end_m, rng),
        explanation=f"Moving {dur_str} {'forward' if direction == 1 else 'backward'} from {start_str} gives {ans} on a 12-hour clock.",
        rng=rng,
        estimated_seconds=22,
    )


def gen_analogy_or_odd(rng: random.Random) -> Dict:
    if rng.random() < 0.55:
        a, b, c, ans, dists, reason = rng.choice(VERBAL_ANALOGIES)
        return build_question(
            topic="Verbal Logic",
            subtopic="Analogies",
            question=f"{a} is to {b}\nas\n{c} is to ___ ?",
            correct_answer=ans,
            distractors=list(dists),
            explanation=reason,
            rng=rng,
            estimated_seconds=20,
        )
    main_cat, odd_cat = sample_distinct(list(EMOJI_CATEGORIES.keys()), 2, rng)
    commons = sample_distinct(EMOJI_CATEGORIES[main_cat], 3, rng)
    odd = rng.choice(EMOJI_CATEGORIES[odd_cat])
    items = commons + [odd]
    rng.shuffle(items)
    return build_question(
        topic="Verbal Logic",
        subtopic="Odd One Out",
        question=f"Which item does NOT belong with the others?\n\n{'   '.join(items)}",
        correct_answer=odd,
        distractors=commons,
        explanation=f"The other three are {CATEGORY_DISPLAY_NAMES[main_cat].lower()}, while {odd} is from {CATEGORY_DISPLAY_NAMES[odd_cat].lower()}.",
        rng=rng,
        estimated_seconds=15,
    )


def gen_place_value(rng: random.Random) -> Dict:
    mode = rng.choice(["value", "largest", "smallest"])
    if mode == "value":
        h = rng.randint(1, 9)
        t = rng.randint(0, 9)
        o = rng.randint(0, 9)
        while len({h, t, o}) < 3:
            t = rng.randint(0, 9)
            o = rng.randint(0, 9)
        num = h * 100 + t * 10 + o
        place_name, digit, value = rng.choice([
            ("hundreds", h, h * 100),
            ("tens", t, t * 10),
            ("ones", o, o),
        ])
        return build_question(
            topic="Numbers",
            subtopic="Place Value (IMO)",
            question=f"What is the place value of the digit {digit} in the number {num}?",
            correct_answer=str(value),
            distractors=numeric_distractors(value, rng, mistake_candidates=[digit, digit * 10, digit * 100], min_value=0),
            explanation=f"In {num}, {digit} is in the {place_name} place, so its value is {value}.",
            rng=rng,
            estimated_seconds=16,
        )
    digits = sample_distinct(list(range(1, 10)), 3, rng)
    asc = sorted(digits)
    desc = sorted(digits, reverse=True)
    if mode == "largest":
        ans = desc[0] * 100 + desc[1] * 10 + desc[2]
        word = "LARGEST"
        exp = f"Arrange the digits descending ({desc}) to form {ans}."
    else:
        ans = asc[0] * 100 + asc[1] * 10 + asc[2]
        word = "SMALLEST"
        exp = f"Arrange the digits ascending ({asc}) to form {ans}."
    return build_question(
        topic="Numbers",
        subtopic="Forming Numbers",
        question=f"Using the digits {', '.join(str(d) for d in digits)} once each, what is the {word} 3-digit number?",
        correct_answer=str(ans),
        distractors=numeric_distractors(
            ans,
            rng,
            mistake_candidates=[
                asc[0] * 100 + asc[1] * 10 + asc[2],
                desc[0] * 100 + desc[1] * 10 + desc[2],
                digits[0] * 100 + digits[1] * 10 + digits[2],
                desc[0] * 100 + desc[2] * 10 + desc[1],
            ],
            min_value=100,
        ),
        explanation=exp,
        rng=rng,
        estimated_seconds=18,
    )


def gen_money_and_sharing(rng: random.Random) -> Dict:
    from ..corpus import CURRENCIES, with_article

    person = rng.choice(PEOPLE)
    cur = rng.choice(CURRENCIES)
    item = rng.choice(ITEMS_WITH_PRICES)[0]
    if rng.random() < 0.5:
        groups = rng.randint(2, 8)
        each = rng.randint(2, 12)
        total = groups * each
        return build_question(
            topic="Money & Sharing",
            subtopic="Equal Sharing",
            question=f"{person} shares {total} {item} items equally among {groups} friends.\nHow many does each friend get?",
            correct_answer=str(each),
            distractors=numeric_distractors(each, rng, mistake_candidates=[each + 1, max(1, each - 1), total - groups], min_value=1),
            explanation=f"{total} ÷ {groups} = {each} each.",
            rng=rng,
            estimated_seconds=18,
        )
    price = rng.randint(5, 25)
    paid = ((price // 10) + rng.choice([2, 3, 4])) * 10
    change = paid - price
    return build_question(
        topic="Money & Sharing",
        subtopic="Simple Change",
        question=f"{person} buys {with_article(item)} for {cur}{price} and pays with {cur}{paid}.\nHow much change should {person} get back?",
        correct_answer=f"{cur}{change}",
        distractors=numeric_distractors(change, rng, mistake_candidates=[change + 5, change + 10, max(1, change - 5)], prefix=cur, min_value=0),
        explanation=f"{cur}{paid} − {cur}{price} = {cur}{change}.",
        rng=rng,
        estimated_seconds=16,
    )


def gen_alphabet_pattern(rng: random.Random) -> Dict:
    step = rng.choice([1, 2, 3])
    start = rng.randint(0, 25 - 4 * step)
    if rng.random() < 0.5:
        letters = [chr(65 + start + i * step) for i in range(5)]
        ans = letters[4]
        shown = ",  ".join(letters[:4])
        dists = [chr(65 + ((ord(ans) - 65 + off) % 26)) for off in (-2, -1, 1, 2)]
        dists = [d for d in dict.fromkeys(dists) if d != ans][:3]
        return build_question(
            topic="Alphabet Series",
            subtopic="Letter Sequence",
            question=f"What letter comes next?\n\n{shown},  ___",
            correct_answer=ans,
            distractors=dists,
            explanation=f"Each letter jumps forward by {step} position(s) in the alphabet, so {ans} comes next.",
            rng=rng,
            estimated_seconds=16,
        )
    pair_start = rng.randint(0, 14)
    pairs = [f"{chr(65 + pair_start + i * 2)}{chr(66 + pair_start + i * 2)}" for i in range(4)]
    ans = pairs[3]
    shown = ",  ".join(pairs[:3])
    dists = [
        f"{chr(65 + pair_start + 5)}{chr(65 + pair_start + 6)}",
        f"{chr(65 + pair_start + 7)}{chr(65 + pair_start + 8)}",
        f"{chr(65 + pair_start + 4)}{chr(65 + pair_start + 6)}",
    ]
    return build_question(
        topic="Alphabet Series",
        subtopic="Letter Pairs",
        question=f"Complete the alphabet pattern:\n\n{shown},  ___",
        correct_answer=ans,
        distractors=dists,
        explanation=f"Consecutive pairs move forward in order: {shown}, {ans}.",
        rng=rng,
        estimated_seconds=18,
    )


def gen_calendar_basics(rng: random.Random) -> Dict:
    from ..corpus import DAYS_OF_WEEK

    if rng.random() < 0.65:
        start_idx = rng.randint(0, 6)
        delta = rng.randint(2, 12)
        ans_idx = (start_idx + delta) % 7
        ans = DAYS_OF_WEEK[ans_idx]
        dists = sample_distinct([d for d in DAYS_OF_WEEK if d != ans], 3, rng)
        return build_question(
            topic="Calendar",
            subtopic="Counting Days",
            question=f"If today is {DAYS_OF_WEEK[start_idx]}, what day of the week will it be {delta} days later?",
            correct_answer=ans,
            distractors=dists,
            explanation=f"{delta} mod 7 = {delta % 7} day(s) after {DAYS_OF_WEEK[start_idx]}, which is {ans}.",
            rng=rng,
            estimated_seconds=18,
        )
    month_days = [
        ("January", 31), ("March", 31), ("April", 30), ("May", 31), ("June", 30),
        ("July", 31), ("August", 31), ("September", 30), ("October", 31), ("November", 30), ("December", 31),
    ]
    m_name, days = rng.choice(month_days)
    dists = [str(d) for d in (28, 29, 30, 31) if d != days]
    return build_question(
        topic="Calendar",
        subtopic="Days in a Month",
        question=f"How many days are there in the month of {m_name}?",
        correct_answer=str(days),
        distractors=dists,
        explanation=f"{m_name} always has {days} days.",
        rng=rng,
        estimated_seconds=12,
    )


GENERATORS: List[Callable[[random.Random], Dict]] = [
    gen_multi_pattern,
    gen_skip_sequence,
    gen_addition_word,
    gen_subtraction_word,
    gen_multiplication_groups,
    gen_frequency_grid,
    gen_even_odd_count,
    gen_shape_sides_sum,
    gen_clock_math,
    gen_analogy_or_odd,
    gen_place_value,
    gen_money_and_sharing,
    gen_alphabet_pattern,
    gen_calendar_basics,
]
