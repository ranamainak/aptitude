import math
import random
import fractions
import itertools
from decimal import Decimal
from collections import Counter
from datetime import timedelta
import engine.corpus as corpus

def gen_relative_speed_trains_platform(rng: random.Random):
    # Two trains crossing a platform, one overtakes, other crosses in different times
    train_names = corpus.sample_distinct(corpus.VEHICLES_TEXT, 2, rng)
    city = rng.choice(corpus.CITIES)
    platform_length = rng.randint(80, 200) * 1  # meters
    train1_length = rng.randint(100, 300)
    train2_length = rng.randint(140, 320)
    v1 = rng.randint(36, 60)  # km/h
    v2 = v1 + rng.choice([6, 8, 10, 12, 14])  # ensure v2 > v1

    # Train 1 crosses platform in t1 seconds
    t1 = ((platform_length + train1_length) * 18) / (5 * v1)
    # Train 2 overtakes Train 1 (both in same direction), takes t2 seconds
    t2 = ((train2_length + train1_length) * 18) / (5 * (v2 - v1))

    question = (
        f"At {city} station, a {train_names[0]} of length {train1_length} m crosses a platform in "
        f"{round(t1)} seconds at {v1} km/h. A {train_names[1]} of length {train2_length} m overtakes "
        f"the {train_names[0]} (same direction) in {round(t2)} seconds at {v2} km/h. "
        f"What is the length of the platform in meters?"
    )

    correct = platform_length
    distractor_nums = corpus.numeric_distractors(
        correct,
        rng,
        mistake_candidates=[
            train1_length, train2_length, correct + rng.randint(10, 40), abs(correct - rng.randint(10, 30))
        ],
        allow_negative=False,
        min_value=50,
        max_value=350
    )
    distractors = []
    for d in distractor_nums:
        # Ensure not to pass a string to format_number
        try:
            distractors.append(corpus.format_number(d, 0, suffix=" m"))
        except Exception:
            continue
    explanation = (
        f"Train crosses platform: Time = (Length of train + platform)/speed. "
        f"t1 = ({train1_length} + P) / (v1 * 5/18) ⇒ P = t1 * v1 * 5/18 - {train1_length} = "
        f"{round(t1)} * {v1} * 5/18 - {train1_length} = {platform_length} m. "
        f"Overtaking check: Relative speed = {v2-v1} km/h ⇒ t2 = ({train1_length}+{train2_length})/(rel.speed) = ok."
    )
    # Remove any accidental duplicate of correct answer
    distractors = [d for d in distractors if d != corpus.format_number(correct, 0, suffix=" m")]
    # Ensure 3 distractors
    while len(distractors) < 3:
        fake = platform_length + rng.randint(5, 50)
        fstr = corpus.format_number(fake, 0, suffix=" m")
        if fstr not in distractors and fstr != corpus.format_number(correct, 0, suffix=" m"):
            distractors.append(fstr)
    distractors = distractors[:3]
    return corpus.build_question(
        topic="Motion",
        subtopic="Relative Speed - Trains & Platform",
        question=question,
        correct_answer=corpus.format_number(correct, 0, suffix=" m"),
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(55, 80)
    )

def gen_syllogism_two_premise_logic(rng: random.Random):
    # All/Some/No/Some not syllogism with programmatic check
    categories = corpus.sample_distinct(corpus.CATEGORY_DISPLAY_NAMES, 4, rng)
    A, B, C, D = categories
    chain_type = rng.choices(
        ["all_all", "all_no", "some_all", "no_some"],
        weights=[3, 2, 2, 1],
    )[0]
    if chain_type == "all_all":
        premise1 = f"All {A} are {B}."
        premise2 = f"All {B} are {C}."
        conclusion = f"All {A} are {C}."
        answer = "True"
        explanation = (
            f"All {A} ⊆ {B}, All {B} ⊆ {C} ⇒ All {A} ⊆ {C}. So, the conclusion follows."
        )
        distractors = ["False", "Cannot be determined", f"Only some {A} are {C}."]
    elif chain_type == "all_no":
        premise1 = f"All {A} are {B}."
        premise2 = f"No {B} is {C}."
        conclusion = f"No {A} is {C}."
        answer = "True"
        explanation = (
            f"All {A} ⊆ {B}, No {B} ∩ {C} ⇒ No {A} ∩ {C}. So, the conclusion follows."
        )
        distractors = ["False", "Cannot be determined", f"Some {A} are {C}."]
    elif chain_type == "some_all":
        premise1 = f"Some {A} are {B}."
        premise2 = f"All {B} are {C}."
        conclusion = f"Some {A} are {C}."
        answer = "True"
        explanation = (
            f"Some {A} ⊆ {B}, All {B} ⊆ {C} ⇒ Those {A} are in {C}. So, true."
        )
        distractors = ["False", "Cannot be determined", f"All {A} are {C}."]
    else:
        premise1 = f"No {A} is {B}."
        premise2 = f"Some {B} are {C}."
        conclusion = f"Some {A} are {C}."
        answer = "False"
        explanation = (
            f"No {A} ∩ {B}, Some {B} ⊆ {C} ⇒ {A} and {C} may or may not overlap. "
            f"No support for conclusion."
        )
        distractors = ["True", "Cannot be determined", f"No {A} is {C}."]
    question = (
        f"Premises:\n1. {premise1}\n2. {premise2}\nConclusion: {conclusion}\n"
        f"Does the conclusion logically follow?"
    )
    options = [answer] + [d for d in distractors if d != answer]
    rng.shuffle(options)
    return corpus.build_question(
        topic="Syllogisms",
        subtopic="Two-Premise Logic",
        question=question,
        correct_answer=answer,
        distractors=[o for o in options if o != answer][:3],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(35, 55)
    )

def gen_probability_exact_fraction(rng: random.Random):
    # Probability: Balls drawn from a bag, exact reduced fraction
    color1, color2 = corpus.sample_distinct(['red', 'blue', 'green', 'yellow', 'white', 'black'], 2, rng)
    n1 = rng.randint(3, 8)
    n2 = rng.randint(2, 7)
    total = n1 + n2
    drawn = rng.randint(2, min(4, total - 1))
    bag_owner = rng.choice(corpus.PEOPLE)
    ways = math.comb(n1, 1) * math.comb(n2, drawn - 1)
    total_ways = math.comb(total, drawn)
    prob = fractions.Fraction(ways, total_ways)
    question = (
        f"{bag_owner} has a bag with {n1} {color1} and {n2} {color2} balls. "
        f"If {drawn} balls are drawn at random without replacement, what is the probability that exactly one is {color1}?"
    )
    distractor1 = fractions.Fraction(n1, total)  # probability of one color1 in one draw
    distractor2 = fractions.Fraction(n1, drawn) / total  # wrong denominator
    distractor3 = fractions.Fraction(n1, total_ways)  # wrong denominator
    options = [prob, distractor1, distractor2, distractor3]
    wrong_num = rng.randint(1, total - 1)
    wrong_den = total_ways
    while fractions.Fraction(wrong_num, wrong_den) in options or wrong_num == prob.numerator:
        wrong_num = rng.randint(1, total - 1)
    options.append(fractions.Fraction(wrong_num, wrong_den))
    options = list(dict.fromkeys(options))  # remove duplicates
    rng.shuffle(options)
    formatted_options = [f"{f.numerator}/{f.denominator}" for f in options[:4]]
    correct_str = f"{prob.numerator}/{prob.denominator}"
    explanation = (
        f"Exactly one {color1}: Pick 1 {color1} from {n1} and {drawn-1} {color2} from {n2}."
        f" Ways = C({n1},1)*C({n2},{drawn-1}) = {ways}. Total ways = C({total},{drawn}) = {total_ways}."
        f" Probability = {ways}/{total_ways} = {prob}."
    )
    return corpus.build_question(
        topic="Probability",
        subtopic="Balls/Combinatorics (Exact Fraction)",
        question=question,
        correct_answer=correct_str,
        distractors=[o for o in formatted_options if o != correct_str][:3],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(45, 65)
    )

def gen_coded_family_expression(rng: random.Random):
    # Coded blood relation: +, -, x, /, with programmatic tree
    names = corpus.sample_distinct(corpus.PEOPLE, 4, rng)
    operators = [('+', 'is the father of'), ('-', 'is the mother of'), ('x', 'is the brother of'), ('/', 'is the sister of')]
    expr_ops = rng.sample(operators, 3)
    op_dict = dict(operators)
    expr = f"{names[0]} {expr_ops[0][0]} {names[1]} {expr_ops[1][0]} {names[2]} {expr_ops[2][0]} {names[3]}"
    question = (
        f"In a certain code, '+' means 'father', '-' means 'mother', 'x' means 'brother', '/' means 'sister'. "
        f"What relation is {names[0]} to {names[3]} in the expression: {expr}?"
    )
    relation_tree = {n: {'father': None, 'mother': None, 'siblings': set()} for n in names}
    if expr_ops[0][0] == '+':  # father
        relation_tree[names[1]]['father'] = names[0]
        last = names[1]
    elif expr_ops[0][0] == '-':  # mother
        relation_tree[names[1]]['mother'] = names[0]
        last = names[1]
    elif expr_ops[0][0] == 'x':  # brother
        relation_tree[names[0]]['siblings'].add(names[1])
        relation_tree[names[1]]['siblings'].add(names[0])
        last = names[1]
    elif expr_ops[0][0] == '/':  # sister
        relation_tree[names[0]]['siblings'].add(names[1])
        relation_tree[names[1]]['siblings'].add(names[0])
        last = names[1]
    if expr_ops[1][0] == '+':  # father
        relation_tree[names[2]]['father'] = last
        last2 = names[2]
    elif expr_ops[1][0] == '-':  # mother
        relation_tree[names[2]]['mother'] = last
        last2 = names[2]
    elif expr_ops[1][0] == 'x':
        relation_tree[last]['siblings'].add(names[2])
        relation_tree[names[2]]['siblings'].add(last)
        last2 = names[2]
    elif expr_ops[1][0] == '/':
        relation_tree[last]['siblings'].add(names[2])
        relation_tree[names[2]]['siblings'].add(last)
        last2 = names[2]
    if expr_ops[2][0] == '+':  # father
        relation_tree[names[3]]['father'] = last2
        final = names[3]
    elif expr_ops[2][0] == '-':
        relation_tree[names[3]]['mother'] = last2
        final = names[3]
    elif expr_ops[2][0] == 'x':
        relation_tree[last2]['siblings'].add(names[3])
        relation_tree[names[3]]['siblings'].add(last2)
        final = names[3]
    elif expr_ops[2][0] == '/':
        relation_tree[last2]['siblings'].add(names[3])
        relation_tree[names[3]]['siblings'].add(last2)
        final = names[3]
    curr = names[3]
    rel = None
    for _ in range(3):
        if relation_tree[curr]['father'] == names[0]:
            rel = "father"
            break
        elif relation_tree[curr]['mother'] == names[0]:
            rel = "mother"
            break
        elif names[0] in relation_tree[curr]['siblings']:
            rel = "sibling"
            break
        parent = relation_tree[curr]['father'] or relation_tree[curr]['mother']
        if parent:
            curr = parent
        else:
            break
    if rel == "father":
        correct = f"Father"
    elif rel == "mother":
        correct = f"Mother"
    elif rel == "sibling":
        correct = f"Sibling"
    elif curr == names[0]:
        correct = "Self"
    else:
        curr = names[3]
        parent = relation_tree[curr]['father'] or relation_tree[curr]['mother']
        if parent:
            grandparent = relation_tree[parent]['father'] or relation_tree[parent]['mother']
            if grandparent == names[0]:
                correct = "Grandparent"
            else:
                correct = "No direct relation"
        else:
            correct = "No direct relation"
    distractor_pool = ["Father", "Mother", "Sibling", "Grandparent", "No direct relation"]
    distractors = [d for d in distractor_pool if d != correct]
    rng.shuffle(distractors)
    explanation = (
        f"Process left to right: Each operator denotes a relation. Build the tree. "
        f"Trace from {names[3]} up: if {names[0]} is father/mother/sibling/ancestor, pick that. "
        f"Here, {names[0]} is {correct} to {names[3]}."
    )
    return corpus.build_question(
        topic="Blood Relations",
        subtopic="Coded Family Expressions",
        question=question,
        correct_answer=correct,
        distractors=distractors[:3],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(40, 65)
    )

def gen_data_interpretation_compact_table(rng: random.Random):
    # 4-row table: Placement offers for departments in a company
    company = rng.choice(corpus.COMPANIES)
    departments = corpus.sample_distinct(corpus.DEPARTMENTS, 4, rng)
    years = [2023, 2024]
    offers = {}
    for dep in departments:
        offers[dep] = {
            years[0]: rng.randint(20, 60),
            years[1]: rng.randint(30, 80)
        }
    percent_increases = {
        dep: ((offers[dep][years[1]] - offers[dep][years[0]]) / offers[dep][years[0]]) * 100
        for dep in departments
    }
    correct_dep = max(percent_increases, key=percent_increases.get)
    table = "Dept      | 2023 | 2024\n"
    for dep in departments:
        table += f"{dep[:10]:10} | {offers[dep][2023]:4} | {offers[dep][2024]:4}\n"
    question = (
        f"Placement offers at {company}:\n{table}"
        f"Which department saw the highest percentage increase in offers from 2023 to 2024?"
    )
    distractors = [d for d in departments if d != correct_dep]
    rng.shuffle(distractors)
    explanation = (
        f"Calculate % increase for each: "
        + ", ".join([
            f"{dep}: (({offers[dep][2024]}-{offers[dep][2023]})/{offers[dep][2023]})*100 = {percent_increases[dep]:.1f}%"
            for dep in departments
        ])
        + f". {correct_dep} is highest."
    )
    return corpus.build_question(
        topic="Data Interpretation",
        subtopic="Compact Table Analysis",
        question=question,
        correct_answer=correct_dep,
        distractors=distractors[:3],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(50, 80)
    )

GENERATORS = [
    gen_relative_speed_trains_platform,
    gen_syllogism_two_premise_logic,
    gen_probability_exact_fraction,
    gen_coded_family_expression,
    gen_data_interpretation_compact_table
]
