import math
import random
import fractions
import decimal
import itertools
from datetime import datetime
import string
import collections
import statistics
import engine.corpus

# --- Generator 1: Clinical Reasoning / Medical Dosage & Rates ---
def gen_clinical_dosage_calculation(rng: random.Random):
    patient = rng.choice(engine.corpus.PEOPLE)
    drug = rng.choice(engine.corpus.ITEMS_WITH_PRICES)
    weight = rng.randint(30, 90)  # kg
    dosage_per_kg = rng.choice([5, 10, 15, 20, 25, 30])
    total_dose = weight * dosage_per_kg
    hours = rng.choice([4, 6, 8, 12])
    rate = total_dose / hours
    correct = engine.corpus.format_number(rate, decimals=1, suffix=" mg/hr")
    distractors = engine.corpus.numeric_distractors(
        correct=rate,
        rng=rng,
        mistake_candidates=[
            total_dose,
            total_dose / (hours + 2),
            total_dose / (hours - 2) if hours > 4 else total_dose / (hours + 1),
            rate * 1.1,
        ],
        decimals=1,
        min_value=1,
        max_value=300,
        suffix=" mg/hr",
    )
    question = (
        f"{patient} is prescribed {dosage_per_kg} mg/kg of {drug} intravenously. "
        f"If {patient} weighs {weight} kg and the total dose is to be given equally over {hours} hours, "
        f"what should be the infusion rate in mg/hr?"
    )
    explanation = (
        f"Total dose = weight × dosage/kg = {weight} × {dosage_per_kg} = {total_dose} mg. "
        f"Infusion rate = total dose ÷ hours = {total_dose} ÷ {hours} = {engine.corpus.format_number(rate, 1)} mg/hr."
    )
    return engine.corpus.build_question(
        topic="Clinical Reasoning",
        subtopic="Medical Dosage & IV Rate",
        question=question,
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(45, 75)
    )

# --- Generator 2: Logical Deduction / Circular Seating ---
def gen_circular_seating_deduction(rng: random.Random):
    friends = engine.corpus.sample_distinct(engine.corpus.PEOPLE, 6, rng)
    rng.shuffle(friends)
    arrangement = friends[:]
    idx = rng.randint(0, 5)
    X = arrangement[idx]
    Y = arrangement[(idx - 1) % 6]
    Z = arrangement[(idx + 1) % 6]
    W = arrangement[(idx + 3) % 6]
    V = arrangement[idx]
    U = arrangement[(idx + 2) % 6]
    clues = [
        f"{X} sits between {Y} and {Z}.",
        f"{W} sits directly opposite {V}.",
        f"{U} sits to the immediate right of {Z}.",
    ]
    left = arrangement[(idx - 1) % 6]
    correct = left
    other_options = [f for f in arrangement if f != left and f != X]
    distractors = rng.sample(other_options, 3)
    options = [correct] + distractors
    rng.shuffle(options)
    question = (
        f"Six friends ({', '.join(friends)}) are seated around a circular table facing the center. "
        f"Clues:\n - {clues[0]}\n - {clues[1]}\n - {clues[2]}\n"
        f"Who sits to the immediate left of {X}?"
    )
    explanation = (
        f"Arrange friends per clues: {X} between {Y} and {Z}, {W} opposite {V}, {U} right of {Z}. "
        f"In the arrangement, {left} is to the immediate left of {X}."
    )
    return engine.corpus.build_question(
        topic="Logical Deduction",
        subtopic="Circular Seating",
        question=question,
        correct_answer=correct,
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(55, 90)
    )

# --- Generator 3: Probability / Coins, Dice & Balls ---
def gen_probability_two_dice_sum(rng: random.Random):
    # To maximize diversity, vary dice type, number of dice, sum/query, and presentation
    # Choose dice type
    dice_types = [
        {"faces": 6, "desc": "standard six-faced"},
        {"faces": 8, "desc": "eight-faced"},
        {"faces": 10, "desc": "ten-faced"},
        {"faces": 12, "desc": "twelve-faced"}
    ]
    dice_info = rng.choice(dice_types)
    faces = dice_info["faces"]
    desc = dice_info["desc"]

    # Number of dice
    num_dice = rng.choice([2, 3])
    # Range of possible sums
    min_sum = num_dice * 1
    max_sum = num_dice * faces
    # Pick a sum that's not at the extreme
    possible_sums = list(range(min_sum+1, max_sum))
    sum_target = rng.choice(possible_sums)

    # Count favorable outcomes
    all_rolls = itertools.product(range(1, faces+1), repeat=num_dice)
    favorable = sum(1 for roll in all_rolls if sum(roll) == sum_target)
    total = faces ** num_dice
    prob = fractions.Fraction(favorable, total)
    correct = f"{prob.numerator}/{prob.denominator}"

    # Distractors: Off-by-one sum, wrong denominator, wrong numerator, etc.
    distractor_set = set()
    # Off-by-one sum
    for delta in [-1, 1]:
        other_sum = sum_target + delta
        if min_sum <= other_sum <= max_sum:
            count = sum(1 for roll in itertools.product(range(1, faces+1), repeat=num_dice) if sum(roll) == other_sum)
            d = f"{count}/{total}"
            if d != correct:
                distractor_set.add(d)
    # Wrong denominator
    if favorable != total:
        d = f"{favorable}/{faces * num_dice}"
        if d != correct:
            distractor_set.add(d)
    # Off-by-one numerator
    if favorable > 1:
        d = f"{favorable-1}/{total}"
        if d != correct:
            distractor_set.add(d)
    # Random plausible fractions
    for _ in range(10):
        n = rng.randint(1, min(total, 20))
        d = f"{n}/{total}"
        if d != correct:
            distractor_set.add(d)
        if len(distractor_set) >= 10:
            break
    # Ensure 3 distinct distractors
    distractor_list = list(distractor_set)
    while len(distractor_list) < 3:
        # Add random denominator
        num = rng.randint(1, faces**num_dice)
        den = rng.choice([faces, faces*num_dice, faces**num_dice])
        d = f"{num}/{den}"
        if d != correct and d not in distractor_list:
            distractor_list.append(d)
    distractor_list = rng.sample(distractor_list, 3)
    options = [correct] + distractor_list
    rng.shuffle(options)

    dice_word = "dice" if num_dice > 1 else "die"
    question = (
        f"{num_dice} {desc} {dice_word} are rolled together. "
        f"What is the probability that the sum of the numbers obtained is exactly {sum_target}?"
    )
    explanation = (
        f"Total outcomes = {faces}^{num_dice} = {total}. "
        f"Number of ways to get sum {sum_target} = {favorable}. "
        f"Probability = {favorable}/{total} = {correct}."
    )
    return engine.corpus.build_question(
        topic="Probability",
        subtopic="Dice Probability - Exact Sum",
        question=question,
        correct_answer=correct,
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(40, 60)
    )

# --- Generator 4: Assertion & Reason / NEET / CUET Format ---
def gen_assertion_reason_logic(rng: random.Random):
    item = rng.choice(engine.corpus.ITEMS_WITH_PRICES)
    company = rng.choice(engine.corpus.COMPANIES)
    department = rng.choice(engine.corpus.DEPARTMENTS)
    assertion_true = rng.choice([True, False])
    reason_true = assertion_true and rng.choice([True, False])
    causal_link = assertion_true and reason_true and rng.choice([True, False])
    assertion = (
        f"Assertion (A): {company}'s {department} increased monthly sales of {item} last quarter."
        if assertion_true else
        f"Assertion (A): {company}'s {department} decreased monthly sales of {item} last quarter."
    )
    reason = (
        f"Reason (R): The department launched a new digital marketing campaign."
        if reason_true else
        f"Reason (R): The department reduced advertising expenditure."
    )
    if assertion_true and reason_true and causal_link:
        correct = "Both A and R are true; R is the correct explanation of A."
    elif assertion_true and reason_true:
        correct = "Both A and R are true; R is NOT the correct explanation of A."
    elif assertion_true and not reason_true:
        correct = "A is true; R is false."
    elif not assertion_true and reason_true:
        correct = "A is false; R is true."
    else:
        correct = "Both A and R are false."
    all_options = [
        "Both A and R are true; R is the correct explanation of A.",
        "Both A and R are true; R is NOT the correct explanation of A.",
        "A is true; R is false.",
        "A is false; R is true.",
        "Both A and R are false."
    ]
    options = [correct] + [opt for opt in all_options if opt != correct]
    options = rng.sample(options, 4)
    question = (
        f"Assertion-Reason:\n{assertion}\n{reason}\n"
        f"Select the correct option:\n"
        f"A. Both A and R are true; R is the correct explanation of A.\n"
        f"B. Both A and R are true; R is NOT the correct explanation of A.\n"
        f"C. A is true; R is false.\n"
        f"D. A is false; R is true.\n"
        f"E. Both A and R are false."
    )
    explanation = (
        f"Analyze both statements:\n"
        f"- A: {assertion_true}\n"
        f"- R: {reason_true}\n"
        f"- Causal link: {causal_link}\n"
        f"Correct: {correct}"
    )
    return engine.corpus.build_question(
        topic="Assertion & Reason",
        subtopic="Logic Format",
        question=question,
        correct_answer=correct,
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(35, 60)
    )

# --- Generator 5: Combinatorics / Permutations & Combinations ---
def gen_combinatorics_podium_arrangement(rng: random.Random):
    n = rng.randint(6, 10)
    r = rng.choice([3, 4, 5])
    participants = engine.corpus.sample_distinct(engine.corpus.PEOPLE, n, rng)
    answer = math.perm(n, r)
    correct = engine.corpus.format_number(answer)
    distractor_set = set()
    d1 = math.comb(n, r)
    if d1 != answer and d1 > 0:
        distractor_set.add(engine.corpus.format_number(d1))
    if n-1 >= r:
        d2 = math.perm(n-1, r)
        if d2 != answer and d2 > 0:
            distractor_set.add(engine.corpus.format_number(d2))
    if n+1 >= r:
        d3 = math.perm(n+1, r)
        if d3 != answer and d3 > 0:
            distractor_set.add(engine.corpus.format_number(d3))
    if r-1 > 0:
        d4 = math.perm(n, r-1)
        if d4 != answer and d4 > 0:
            distractor_set.add(engine.corpus.format_number(d4))
    if r+1 <= n:
        d5 = math.perm(n, r+1)
        if d5 != answer and d5 > 0:
            distractor_set.add(engine.corpus.format_number(d5))
    if answer // 2 > 0 and answer // 2 != answer:
        distractor_set.add(engine.corpus.format_number(answer // 2))
    if n-1 >= r:
        d6 = math.comb(n-1, r)
        if d6 != answer and d6 > 0:
            distractor_set.add(engine.corpus.format_number(d6))
    if n+1 >= r:
        d7 = math.comb(n+1, r)
        if d7 != answer and d7 > 0:
            distractor_set.add(engine.corpus.format_number(d7))
    if r-1 > 0:
        d8 = math.comb(n, r-1)
        if d8 != answer and d8 > 0:
            distractor_set.add(engine.corpus.format_number(d8))
    if r+1 <= n:
        d9 = math.comb(n, r+1)
        if d9 != answer and d9 > 0:
            distractor_set.add(engine.corpus.format_number(d9))
    for _ in range(10):
        val = rng.randint(1000, 100000)
        if val != answer:
            distractor_set.add(engine.corpus.format_number(val))
        if len(distractor_set) >= 10:
            break
    distractor_list = [d for d in distractor_set if d != correct]
    while len(distractor_list) < 3:
        val = rng.randint(1000, 100000)
        s = engine.corpus.format_number(val)
        if s != correct and s not in distractor_list:
            distractor_list.append(s)
    distractor_list = rng.sample(distractor_list, 3)
    options = [correct] + distractor_list
    rng.shuffle(options)
    question = (
        f"{n} participants ({', '.join(participants)}) compete for {r} podium positions. "
        f"In how many distinct ways can the podium be filled, if each position is unique?"
    )
    explanation = (
        f"Podium arrangement = nPr = n! / (n-r)! = {n}! / ({n}-{r})! = {answer} ways."
    )
    return engine.corpus.build_question(
        topic="Combinatorics",
        subtopic="Podium Arrangement (Permutation)",
        question=question,
        correct_answer=correct,
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(50, 80)
    )

GENERATORS = [
    gen_clinical_dosage_calculation,
    gen_circular_seating_deduction,
    gen_probability_two_dice_sum,
    gen_assertion_reason_logic,
    gen_combinatorics_podium_arrangement,
]
