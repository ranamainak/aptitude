import math
import random
import datetime
import itertools
from fractions import Fraction
from engine.corpus import (
    PEOPLE, CITIES, VENUES, PROFESSIONS, COMPANIES, DEPARTMENTS, VEHICLES_TEXT,
    MONTHS, DAYS_OF_WEEK, ITEMS_WITH_PRICES, CURRENCIES, EMOJI_CATEGORIES, CATEGORY_DISPLAY_NAMES,
    SHAPE_FACTS, VISUAL_ASSOCIATIONS, VERBAL_ANALOGIES, ODD_ONE_OUT_GROUPS,
    sample_distinct, format_number, numeric_distractors, ratio_distractors,
    fraction_distractors, format_time_12h, time_12h_distractors,
    build_question
)

def _ensure_4_options(correct, distractors, format_fn, rng, min_value=None, max_value=None, as_fraction=False):
    """
    Ensures that 4 strictly distinct, non-empty formatted options are produced, with correct always included.
    """
    options_set = set()
    options_list = []
    # Add correct
    correct_fmt = format_fn(correct) if not as_fraction else f"{correct.numerator}/{correct.denominator}"
    options_set.add(correct_fmt)
    options_list.append(correct_fmt)
    # Add distractors
    for d in distractors:
        if as_fraction:
            fmt = f"{d.numerator}/{d.denominator}"
        else:
            fmt = format_fn(d)
        if fmt not in options_set and fmt != "" and (not as_fraction or "/" in fmt):
            options_set.add(fmt)
            options_list.append(fmt)
        if len(options_list) == 4:
            break
    # If not enough, generate more distractors
    tries = 0
    while len(options_list) < 4 and tries < 50:
        tries += 1
        if as_fraction:
            # Random fraction close to correct
            delta = rng.choice([-2, -1, 1, 2])
            cand_num = max(1, correct.numerator + delta)
            cand_den = max(cand_num + 1, correct.denominator + rng.choice([-2, -1, 1, 2]))
            cand = Fraction(cand_num, cand_den)
            fmt = f"{cand.numerator}/{cand.denominator}"
            if fmt not in options_set and cand != correct:
                options_set.add(fmt)
                options_list.append(fmt)
        else:
            # Integer distractors
            if min_value is not None and max_value is not None:
                cand = rng.randint(min_value, max_value)
            else:
                cand = correct + rng.choice([-3, -2, -1, 1, 2, 3, 4, 5])
            if cand != correct and (min_value is None or cand >= min_value) and (max_value is None or cand <= max_value):
                fmt = format_fn(cand)
                if fmt not in options_set and fmt != "":
                    options_set.add(fmt)
                    options_list.append(fmt)
    # If still not enough, pad with more distinct numbers/fractions
    while len(options_list) < 4:
        if as_fraction:
            cand = Fraction(rng.randint(1, 10), rng.randint(2, 15))
            fmt = f"{cand.numerator}/{cand.denominator}"
            if fmt not in options_set and cand != correct:
                options_set.add(fmt)
                options_list.append(fmt)
        else:
            cand = (correct + rng.randint(2, 20))
            fmt = format_fn(cand)
            if fmt not in options_set and fmt != "":
                options_set.add(fmt)
                options_list.append(fmt)
    rng.shuffle(options_list)
    return options_list

def gen_alternating_work_realworld(rng: random.Random):
    profs = sample_distinct(PROFESSIONS, 2, rng)
    people = sample_distinct(PEOPLE, 2, rng)
    venue = rng.choice(VENUES)
    task = rng.choice([
        f"arrange chairs in {venue}",
        f"install decor at {venue}",
        f"set up lights in {venue}",
        f"prepare sound system at {venue}",
        f"organize tables in {venue}",
    ])
    a_rate = rng.randint(7, 15)
    b_rate = rng.randint(4, a_rate - 2)
    total_work = rng.randint(60, 120)
    name_a, name_b = people
    prof_a, prof_b = profs
    days = 0
    work_done = 0
    while work_done < total_work:
        if days % 2 == 0:
            work_done += a_rate
        else:
            work_done += b_rate
        days += 1
    correct = days
    minval = max(1, correct - 5)
    maxval = correct + 7
    # Mistake candidates: off-by-one, off-by-2, only A's days, only B's days
    mistake_candidates = [correct-1, correct+1, (total_work + a_rate - 1)//a_rate, (total_work + b_rate - 1)//b_rate]
    distractor_vals = [x for x in numeric_distractors(correct, rng,
        mistake_candidates=mistake_candidates,
        allow_negative=False, min_value=minval, max_value=maxval) if isinstance(x, int) and x != correct]
    options = _ensure_4_options(correct, distractor_vals, format_number, rng, min_value=minval, max_value=maxval)
    question = (
        f"{name_a} ({prof_a}) and {name_b} ({prof_b}) are tasked to {task}. "
        f"{name_a} can complete {format_number(a_rate)} units per day, while {name_b} can do {format_number(b_rate)} units per day. "
        f"They alternate days starting with {name_a}. If the total work is {format_number(total_work)} units, "
        f"in how many days will they finish the task?"
    )
    explanation = (
        f"Each 2-day cycle: {name_a} + {name_b} = {a_rate}+{b_rate} units. "
        f"Let cycles = total_work // (a_rate+b_rate), remainder = total_work % (a_rate+b_rate). "
        f"After cycles*2 days, check remainder: If remainder <= a_rate, {name_a} finishes in one more day; else, both need extra days. "
        f"Here, total work done day-wise: {work_done}. Thus, answer: {correct} days."
    )
    return build_question(
        topic="Time & Work / Alternating Rates",
        subtopic="Alternating Days Real-world",
        question=question,
        correct_answer=format_number(correct),
        distractors=[x for x in options if x != format_number(correct)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(60, 110)
    )

def gen_bayes_prob_urn_realworld(rng: random.Random):
    companies = sample_distinct(COMPANIES, 2, rng)
    dept = rng.choice(DEPARTMENTS)
    person = rng.choice(PEOPLE)
    blue_a = rng.randint(3, 6)
    red_a = rng.randint(1, 3)
    blue_b = rng.randint(1, 3)
    red_b = rng.randint(4, 7)
    p_urn = Fraction(1, 2)
    p_blue_given_a = Fraction(blue_a, blue_a + red_a)
    p_blue_given_b = Fraction(blue_b, blue_b + red_b)
    p_blue = p_urn * p_blue_given_a + p_urn * p_blue_given_b
    p_a_given_blue = (p_urn * p_blue_given_a) / p_blue
    correct = p_a_given_blue.limit_denominator()
    distractor_fracs = [
        f for f in fraction_distractors(correct.numerator, correct.denominator, rng)
        if isinstance(f, Fraction) and f != correct
    ]
    options = _ensure_4_options(correct, distractor_fracs, lambda f: f"{f.numerator}/{f.denominator}", rng, as_fraction=True)
    question = (
        f"{person} is hired by one of two companies: {companies[0]} or {companies[1]} (chosen at random). "
        f"In {companies[0]}'s {dept}, there are {blue_a} blue folders and {red_a} red folders. "
        f"In {companies[1]}'s {dept}, there are {blue_b} blue and {red_b} red folders. "
        f"A folder is randomly drawn from the chosen company, and it is blue. "
        f"What is the exact probability (as a fraction) that it came from {companies[0]}?"
    )
    explanation = (
        f"P(Company {companies[0]}) = 1/2. P(blue|{companies[0]}) = {blue_a}/({blue_a+red_a}) = {p_blue_given_a}. "
        f"P(blue|{companies[1]}) = {blue_b}/({blue_b+red_b}) = {p_blue_given_b}. "
        f"Total P(blue) = 1/2 * {p_blue_given_a} + 1/2 * {p_blue_given_b} = {p_blue}. "
        f"By Bayes: P({companies[0]}|blue) = (1/2 * {p_blue_given_a}) / {p_blue} = {correct}."
    )
    return build_question(
        topic="Probability / Conditional & Bayes",
        subtopic="Bayes Real-world",
        question=question,
        correct_answer=f"{correct.numerator}/{correct.denominator}",
        distractors=[x for x in options if x != f"{correct.numerator}/{correct.denominator}"],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(80, 120)
    )

def gen_stars_bars_distribution_realworld(rng: random.Random):
    n_items = rng.randint(7, 13)
    k_departments = rng.randint(3, 5)
    min_per_dept = rng.randint(1, 3)
    departments = sample_distinct(DEPARTMENTS, k_departments, rng)
    item = rng.choice([i[0] for i in ITEMS_WITH_PRICES])
    company = rng.choice(COMPANIES)
    remaining = n_items - k_departments * min_per_dept
    if remaining < 0:
        n_items = k_departments * min_per_dept + rng.randint(0, 5)
        remaining = n_items - k_departments * min_per_dept
    correct = math.comb(remaining + k_departments - 1, k_departments - 1)
    minval = max(1, correct - 7)
    maxval = correct + 10
    mistake_candidates = [correct+1, correct-1, correct+2, correct-2]
    distractor_vals = [x for x in numeric_distractors(correct, rng,
        mistake_candidates=mistake_candidates,
        allow_negative=False, min_value=minval, max_value=maxval) if isinstance(x, int) and x != correct]
    options = _ensure_4_options(correct, distractor_vals, format_number, rng, min_value=minval, max_value=maxval)
    question = (
        f"{company} needs to distribute {n_items} {item}s among {k_departments} departments: "
        f"{', '.join(departments)}. Each department must get at least {min_per_dept} {item}s. "
        f"How many distinct ways can the distribution be done, assuming {item}s are identical?"
    )
    explanation = (
        f"Subtract minimum: Each department gets {min_per_dept}, so distribute remaining {remaining} items. "
        f"Number of ways: C({remaining} + {k_departments} - 1, {k_departments} - 1) = {correct}."
    )
    return build_question(
        topic="Combinatorics / Stars & Bars",
        subtopic="Distribution with Minimums",
        question=question,
        correct_answer=format_number(correct),
        distractors=[x for x in options if x != format_number(correct)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(70, 110)
    )

def gen_second_order_series_quadratic_realworld(rng: random.Random):
    a = rng.randint(-7, 7)
    b = rng.randint(-15, 15)
    n0 = rng.randint(2, 5)
    length = rng.randint(5, 7)
    city = rng.choice(CITIES)
    scenario = rng.choice([
        f"annual expansion in {city}",
        f"parking slots added yearly in {city}",
        f"new members joining club in {city}",
        f"books added to library in {city}",
        f"trees planted in {city}",
    ])
    seq = []
    for i in range(n0, n0 + length):
        seq.append(i*i + a*i + b)
    correct = (n0 + length) ** 2 + a * (n0 + length) + b
    minval = correct - 15
    maxval = correct + 15
    mistake_candidates = [
        seq[-1] + (seq[-1] - seq[-2]),
        seq[-1] + (seq[-1] - seq[-2]) + 1,
        seq[-1] + (seq[-1] - seq[-2]) - 1,
    ]
    distractor_vals = [x for x in numeric_distractors(correct, rng,
        mistake_candidates=mistake_candidates,
        allow_negative=True, min_value=minval, max_value=maxval) if isinstance(x, int) and x != correct]
    options = _ensure_4_options(correct, distractor_vals, format_number, rng, min_value=minval, max_value=maxval)
    seq_str = ", ".join(format_number(x) for x in seq)
    question = (
        f"In a quadratic sequence representing {scenario}, the numbers are: {seq_str}. "
        f"What is the next number in the sequence?"
    )
    explanation = (
        f"The sequence is of the form n^2 + a*n + b, with n starting at {n0}. "
        f"Next term: (n+length)^2 + a*(n+length) + b = {correct}."
    )
    return build_question(
        topic="Number Series / Second-Order Differences",
        subtopic="Quadratic Sequence Next Term",
        question=question,
        correct_answer=format_number(correct),
        distractors=[x for x in options if x != format_number(correct)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(60, 100)
    )

def gen_modular_arithmetic_remainder_power_realworld(rng: random.Random):
    person = rng.choice(PEOPLE)
    city = rng.choice(CITIES)
    base = rng.randint(3, 9)
    exponent = rng.randint(11, 22)
    mod = rng.choice([7, 11, 13, 17, 19])
    task = rng.choice([
        f"calculating the remainder of {base}^{exponent} when divided by {mod}",
        f"finding leftover tickets after distributing {base}^{exponent} among groups of {mod}",
        f"determining the residue of {base}^{exponent} in {city}'s lottery system modulo {mod}",
        f"computing the balance after allocating {base}^{exponent} units in {city} with groups of {mod}",
    ])
    correct = pow(base, exponent, mod)
    minval = 0
    maxval = mod - 1
    mistake_candidates = [
        (correct+1)%mod, (correct-1)%mod,
        pow(base, exponent, mod+1), pow(base, exponent, mod-1)
    ]
    distractor_vals = [x for x in numeric_distractors(correct, rng,
        mistake_candidates=mistake_candidates,
        allow_negative=False, min_value=minval, max_value=maxval) if isinstance(x, int) and x != correct]
    options = _ensure_4_options(correct, distractor_vals, format_number, rng, min_value=minval, max_value=maxval)
    question = (
        f"{person} in {city} is {task}. What will be the remainder?"
    )
    explanation = (
        f"Compute {base}^{exponent} mod {mod}. "
        f"By modular exponentiation: pow({base}, {exponent}, {mod}) = {correct}."
    )
    return build_question(
        topic="Number Theory / Modular Arithmetic",
        subtopic="Remainder of Large Power",
        question=question,
        correct_answer=format_number(correct),
        distractors=[x for x in options if x != format_number(correct)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(70, 120)
    )

GENERATORS = [
    gen_alternating_work_realworld,
    gen_bayes_prob_urn_realworld,
    gen_stars_bars_distribution_realworld,
    gen_second_order_series_quadratic_realworld,
    gen_modular_arithmetic_remainder_power_realworld,
]
