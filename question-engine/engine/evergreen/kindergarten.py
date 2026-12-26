"""Evergreen Kindergarten visual logic generators (8 rich archetypes)."""

from __future__ import annotations

import random
from typing import Dict, List

from ..corpus import (
    CATEGORY_DISPLAY_NAMES,
    EMOJI_CATEGORIES,
    SHAPE_FACTS,
    VISUAL_ASSOCIATIONS,
    build_question,
    numeric_distractors,
    sample_distinct,
)


def gen_visual_pattern(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    pool = sample_distinct(EMOJI_CATEGORIES[cat_key], 4, rng)
    a, b, c, d = pool
    rule = rng.choice(["AB", "AAB", "ABB", "ABC"])
    if rule == "AB":
        seq = f"{a}  {b}  {a}  {b}  {a}  ___"
        ans = b
        exp = f"The pattern alternates {a} then {b}, so {b} comes next."
    elif rule == "AAB":
        seq = f"{a}  {a}  {b}  {a}  {a}  ___"
        ans = b
        exp = f"The pattern repeats ({a}, {a}, {b}), so {b} completes it."
    elif rule == "ABB":
        seq = f"{a}  {b}  {b}  {a}  {b}  ___"
        ans = b
        exp = f"The pattern repeats ({a}, {b}, {b}), so the next icon is {b}."
    else:
        seq = f"{a}  {b}  {c}  {a}  {b}  ___"
        ans = c
        exp = f"The pattern repeats ({a}, {b}, {c}), so {c} comes next."
    distractors = [x for x in pool if x != ans]
    return build_question(
        topic="Visual Patterns",
        subtopic=f"{rule} Repeat",
        question=f"What comes next?\n\n{seq}",
        correct_answer=ans,
        distractors=distractors,
        explanation=exp,
        rng=rng,
        estimated_seconds=10,
    )


def gen_simple_counting(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    icon = rng.choice(EMOJI_CATEGORIES[cat_key])
    count = rng.randint(3, 9)
    row = "  ".join([icon] * count)
    return build_question(
        topic="Counting",
        subtopic="Count Objects",
        question=f"Count the items:\n\n{row}",
        correct_answer=str(count),
        distractors=numeric_distractors(count, rng, min_value=1, max_value=12),
        explanation=f"Counting one by one, there are {count} {icon} icons.",
        rng=rng,
        estimated_seconds=10,
    )


def gen_specific_counting(rng: random.Random) -> Dict:
    cat_keys = sample_distinct(list(EMOJI_CATEGORIES.keys()), 2, rng)
    target_icon = rng.choice(EMOJI_CATEGORIES[cat_keys[0]])
    other_icons = sample_distinct(EMOJI_CATEGORIES[cat_keys[1]], 3, rng)
    target_count = rng.randint(2, 5)
    noise_count = rng.randint(3, 5)
    items = [target_icon] * target_count + [rng.choice(other_icons) for _ in range(noise_count)]
    rng.shuffle(items)
    display = "  ".join(items)
    return build_question(
        topic="Counting",
        subtopic="Count Specific Item",
        question=f"Count ONLY the {target_icon}:\n\n{display}",
        correct_answer=str(target_count),
        distractors=numeric_distractors(target_count, rng, min_value=0, max_value=10),
        explanation=f"Ignore the other icons. The exact count of {target_icon} is {target_count}.",
        rng=rng,
        estimated_seconds=14,
    )


def gen_odd_one_out(rng: random.Random) -> Dict:
    main_cat, odd_cat = sample_distinct(list(EMOJI_CATEGORIES.keys()), 2, rng)
    common_items = sample_distinct(EMOJI_CATEGORIES[main_cat], 3, rng)
    odd_item = rng.choice(EMOJI_CATEGORIES[odd_cat])
    items = common_items + [odd_item]
    rng.shuffle(items)
    display = "   ".join(items)
    main_name = CATEGORY_DISPLAY_NAMES[main_cat]
    odd_name = CATEGORY_DISPLAY_NAMES[odd_cat]
    return build_question(
        topic="Classification",
        subtopic="Odd One Out",
        question=f"Find the Odd One Out:\n\n{display}",
        correct_answer=odd_item,
        distractors=common_items,
        explanation=f"Three items are {main_name.lower()}, while {odd_item} belongs to {odd_name.lower()}.",
        rng=rng,
        estimated_seconds=12,
    )


def gen_group_comparison(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    icon = rng.choice(EMOJI_CATEGORIES[cat_key])
    small = rng.randint(2, 5)
    large = small + rng.randint(1, 4)
    ask_more = rng.choice([True, False])
    a_larger = rng.choice([True, False])
    count_a, count_b = (large, small) if a_larger else (small, large)
    str_a = " ".join([icon] * count_a)
    str_b = " ".join([icon] * count_b)
    word = "MORE" if ask_more else "FEWER"
    ans = "Group A" if (a_larger == ask_more) else "Group B"
    distractors = ["Group B" if ans == "Group A" else "Group A", "Both equal", "Cannot tell"]
    return build_question(
        topic="Comparison",
        subtopic="More or Less",
        question=f"Which group has {word}?\n\nA: {str_a}\nB: {str_b}",
        correct_answer=ans,
        distractors=distractors,
        explanation=f"Group A has {count_a} and Group B has {count_b}, so {ans} has {word.lower()}.",
        rng=rng,
        estimated_seconds=12,
    )


def gen_picture_addition(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    icon = rng.choice(EMOJI_CATEGORIES[cat_key])
    a = rng.randint(1, 5)
    b = rng.randint(1, 5)
    total = a + b
    left = " ".join([icon] * a)
    right = " ".join([icon] * b)
    return build_question(
        topic="Early Math",
        subtopic="Picture Addition",
        question=f"Add them together:\n\n{left}   +   {right}   =   ?",
        correct_answer=str(total),
        distractors=numeric_distractors(total, rng, mistake_candidates=[abs(a - b), total + 1, total - 1], min_value=1),
        explanation=f"{a} {icon} plus {b} {icon} equals {total} {icon}.",
        rng=rng,
        estimated_seconds=12,
    )


def gen_visual_association(rng: random.Random) -> Dict:
    pair = rng.choice(VISUAL_ASSOCIATIONS)
    prompt_icon, answer_icon, reason = pair
    others = [p[1] for p in VISUAL_ASSOCIATIONS if p[1] != answer_icon]
    distractors = sample_distinct(others, 3, rng)
    return build_question(
        topic="Logic",
        subtopic="Visual Associations",
        question=f"What goes best with {prompt_icon}?",
        correct_answer=answer_icon,
        distractors=distractors,
        explanation=f"{reason}.",
        rng=rng,
        estimated_seconds=10,
    )


def gen_shape_recognition(rng: random.Random) -> Dict:
    icon, name, sides = rng.choice(SHAPE_FACTS)
    mode = rng.choice(["name", "sides", "find_icon", "corners"])
    name_prompts = [
        f"What shape is this?\n\n{icon}",
        f"Name this shape:\n\n{icon}",
        f"Look closely! Which shape matches {icon}?",
    ]
    if mode == "name":
        others = [s[1] for s in SHAPE_FACTS if s[1] != name]
        return build_question(
            topic="Shapes",
            subtopic="Shape Naming",
            question=rng.choice(name_prompts),
            correct_answer=name,
            distractors=sample_distinct(others, 3, rng),
            explanation=f"{icon} is a {name} ({sides} straight sides).",
            rng=rng,
            estimated_seconds=10,
        )
    if mode == "find_icon":
        others = [s[0] for s in SHAPE_FACTS if s[0] != icon]
        prompt = rng.choice([
            f"Tap the {name}!",
            f"Which picture shows a {name}?",
            f"Find the {name} shape:",
        ])
        return build_question(
            topic="Shapes",
            subtopic="Find the Shape",
            question=prompt,
            correct_answer=icon,
            distractors=sample_distinct(others, 3, rng),
            explanation=f"The {name} is shown by {icon}.",
            rng=rng,
            estimated_seconds=10,
        )
    if mode == "corners":
        prompt = rng.choice([
            f"How many corners does a {name} ({icon}) have?",
            f"Count the corners on this {name}:\n\n{icon}",
        ])
        return build_question(
            topic="Shapes",
            subtopic="Counting Corners",
            question=prompt,
            correct_answer=str(sides),
            distractors=numeric_distractors(sides, rng, min_value=0, max_value=8),
            explanation=f"A {name} has {sides} corners (and {sides} straight sides).",
            rng=rng,
            estimated_seconds=12,
        )
    return build_question(
        topic="Shapes",
        subtopic="Counting Sides",
        question=rng.choice([
            f"How many straight sides does a {name} ({icon}) have?",
            f"Count the straight sides of {icon} ({name}):",
        ]),
        correct_answer=str(sides),
        distractors=numeric_distractors(sides, rng, min_value=0, max_value=8),
        explanation=f"A {name} has {sides} straight sides.",
        rng=rng,
        estimated_seconds=12,
    )


def gen_picture_analogy(rng: random.Random) -> Dict:
    pair1, pair2 = sample_distinct(VISUAL_ASSOCIATIONS, 2, rng)
    a, b, r1 = pair1
    c, ans, r2 = pair2
    others = [p[1] for p in VISUAL_ASSOCIATIONS if p[1] not in (b, ans)]
    distractors = sample_distinct(others, 3, rng)
    return build_question(
        topic="Logic",
        subtopic="Picture Analogies",
        question=f"{a}  →  {b}\n{c}  →  ___ ?",
        correct_answer=ans,
        distractors=distractors,
        explanation=f"{r1}. In the same way, {r2}.",
        rng=rng,
        estimated_seconds=12,
    )


def gen_visual_matrix_2x2(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    pool = sample_distinct(EMOJI_CATEGORIES[cat_key], 4, rng)
    a, b, c, d = pool
    rule = rng.choice(["double", "triple", "swap_pair", "grow_one"])
    if rule == "double":
        q = f"Complete the 2×2 puzzle:\n\n[ {a}  →  {a} {a} ]\n[ {b}  →  ___ ]"
        ans = f"{b} {b}"
        dists = [b, f"{b} {b} {b}", f"{a} {b}"]
        exp = f"The top row doubles {a} into {a} {a}, so {b} doubles into {b} {b}."
    elif rule == "triple":
        q = f"Complete the 2×2 puzzle:\n\n[ {a}  →  {a} {a} {a} ]\n[ {b}  →  ___ ]"
        ans = f"{b} {b} {b}"
        dists = [f"{b} {b}", b, f"{b} {a} {b}"]
        exp = f"The top row makes 3 copies, so {b} becomes {b} {b} {b}."
    elif rule == "swap_pair":
        q = f"Complete the 2×2 puzzle:\n\n[ {a} {c}  →  {c} {a} ]\n[ {b} {d}  →  ___ ]"
        ans = f"{d} {b}"
        dists = [f"{b} {d}", f"{b} {b}", f"{d} {d}"]
        exp = f"The top row swaps the two icons, so {b} {d} becomes {d} {b}."
    else:
        q = f"Complete the 2×2 puzzle:\n\n[ {a}  →  {a} {a} ]\n[ {b} {b}  →  ___ ]"
        ans = f"{b} {b} {b}"
        dists = [f"{b} {b}", b, f"{b} {b} {b} {b}"]
        exp = f"The top row adds 1 more icon, so 2 {b} becomes 3 {b}."
    return build_question(
        topic="Visual Patterns",
        subtopic="2x2 Visual Matrix",
        question=q,
        correct_answer=ans,
        distractors=dists,
        explanation=exp,
        rng=rng,
        estimated_seconds=14,
    )


def gen_picture_takeaway(rng: random.Random) -> Dict:
    cat_key = rng.choice(["fruits", "food", "objects", "animals"])
    icon = rng.choice(EMOJI_CATEGORIES[cat_key])
    start = rng.randint(5, 9)
    take = rng.randint(1, start - 2)
    left = start - take
    row = " ".join([icon] * start)
    verb = rng.choice(["taken away", "given to a friend", "hidden"])
    return build_question(
        topic="Early Math",
        subtopic="Picture Takeaway",
        question=f"There are {start} items:\n{row}\n\n{take} are {verb}. How many are left?",
        correct_answer=str(left),
        distractors=numeric_distractors(left, rng, mistake_candidates=[start, take, left + 1], min_value=0, max_value=10),
        explanation=f"{start} − {take} = {left} {icon} left.",
        rng=rng,
        estimated_seconds=12,
    )


def gen_following_directions(rng: random.Random) -> Dict:
    cat_key = rng.choice(list(EMOJI_CATEGORIES.keys()))
    items = sample_distinct(EMOJI_CATEGORIES[cat_key], 5, rng)
    side = rng.choice(["left", "right"])
    pos = rng.randint(1, 4)
    ordinals = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}
    idx = (pos - 1) if side == "left" else (5 - pos)
    ans = items[idx]
    distractors = [x for x in items if x != ans][:3]
    return build_question(
        topic="Directions",
        subtopic="Following Directions",
        question=f"Look at the row:\n\n{'   '.join(items)}\n\nWhich item is {ordinals[pos]} from the {side.upper()}?",
        correct_answer=ans,
        distractors=distractors,
        explanation=f"Counting {pos} spot(s) from the {side} leads directly to {ans}.",
        rng=rng,
        estimated_seconds=12,
    )


GENERATORS: List[Callable[[random.Random], Dict]] = [
    gen_visual_pattern,
    gen_simple_counting,
    gen_specific_counting,
    gen_odd_one_out,
    gen_group_comparison,
    gen_picture_addition,
    gen_visual_association,
    gen_shape_recognition,
    gen_picture_analogy,
    gen_visual_matrix_2x2,
    gen_picture_takeaway,
    gen_following_directions,
]
