import random
from engine import corpus

def gen_visual_matrix_double_or_swap(rng: random.Random):
    # 2x2 visual matrix: row 2 follows same doubling or swap rule as row 1
    # Pick an emoji category, get 2 distinct emojis
    cat = rng.choice(list(corpus.EMOJI_CATEGORIES.keys()))
    emojis = corpus.sample_distinct(corpus.EMOJI_CATEGORIES[cat], 2, rng)
    rule_type = rng.choice(["double", "swap"])
    grid = [[None, None], [None, None]]
    # Row 1: [A, A] or [A, B]
    if rule_type == "double":
        grid[0][0] = emojis[0]
        grid[0][1] = emojis[0]
        grid[1][0] = emojis[1]
        grid[1][1] = emojis[1]
        correct = emojis[1]
        explanation = (
            f"Top row shows {emojis[0]} twice. So, bottom row shows {emojis[1]} twice. "
            f"The missing one is {emojis[1]}."
        )
    else:  # swap
        grid[0][0] = emojis[0]
        grid[0][1] = emojis[1]
        grid[1][0] = emojis[1]
        grid[1][1] = None  # missing
        correct = emojis[0]
        explanation = (
            f"Top row is {emojis[0]}, {emojis[1]}. Bottom starts with {emojis[1]}, so next is {emojis[0]}. "
            f"Pattern swaps order."
        )
    # Build visual matrix string
    matrix = (
        f"{grid[0][0]} {grid[0][1]}\n"
        f"{grid[1][0]} [ ? ]"
    )
    # Distractors: must be unique, not correct
    all_emojis = [e for e in corpus.EMOJI_CATEGORIES[cat] if e != correct]
    distractors = corpus.sample_distinct(all_emojis, 3, rng)
    options = rng.sample([correct] + distractors, 4)
    return corpus.build_question(
        topic="Visual Patterns",
        subtopic="2x2 Visual Matrix",
        question=f"Fill in the missing box:\n{matrix}",
        correct_answer=correct,
        distractors=[o for o in options if o != correct],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(10, 18),
    )

def gen_count_objects(rng: random.Random):
    # Count 3-9 identical emojis
    cat = rng.choice(list(corpus.EMOJI_CATEGORIES.keys()))
    emoji = rng.choice(corpus.EMOJI_CATEGORIES[cat])
    count = rng.randint(3, 9)
    display = " ".join([emoji]*count)
    correct = str(count)
    # Distractors: off-by-one, off-by-two, random plausible
    candidates = set(range(2, 11)) - {count}
    distractors = rng.sample(list(candidates), 3)
    options = rng.sample([correct] + [str(d) for d in distractors], 4)
    explanation = f"There are {count} {emoji}. Count each one to check."
    return corpus.build_question(
        topic="Counting",
        subtopic="Count Objects",
        question=f"How many {emoji} do you see?\n{display}",
        correct_answer=correct,
        distractors=[o for o in options if o != correct],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(8, 13),
    )

def gen_picture_addition(rng: random.Random):
    # Add two groups (sum <= 10)
    cat = rng.choice(list(corpus.EMOJI_CATEGORIES.keys()))
    emoji = rng.choice(corpus.EMOJI_CATEGORIES[cat])
    a = rng.randint(1, 5)
    b = rng.randint(1, 5)
    while a + b > 10:
        a = rng.randint(1, 5)
        b = rng.randint(1, 5)
    display = " ".join([emoji]*a) + "  +  " + " ".join([emoji]*b)
    correct = str(a + b)
    distractors = corpus.numeric_distractors(
        correct=int(correct),
        rng=rng,
        mistake_candidates=[a, b, abs(a - b), a + b + 1, a + b - 1],
        allow_negative=False,
        min_value=2,
        max_value=10,
    )
    explanation = (
        f"Count all {emoji}: {a} + {b} = {a + b}."
    )
    return corpus.build_question(
        topic="Early Math",
        subtopic="Picture Addition",
        question=f"How many {emoji} in total?\n{display}",
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(10, 16),
    )

def gen_following_directions_positional(rng: random.Random):
    # Positional: e.g. Which is 2nd from the right?
    cat = rng.choice(list(corpus.EMOJI_CATEGORIES.keys()))
    emojis = corpus.sample_distinct(corpus.EMOJI_CATEGORIES[cat], 4, rng)
    rng.shuffle(emojis)
    positions = [
        "first from the left",
        "second from the left",
        "third from the left",
        "first from the right",
        "second from the right",
        "third from the right",
    ]
    pos_idx = rng.randint(0, 2)
    left_or_right = rng.choice(["left", "right"])
    # Map to index
    if left_or_right == "left":
        idx = pos_idx
        qpos = positions[pos_idx]
    else:
        idx = -(pos_idx + 1)
        qpos = positions[3 + pos_idx]
    display = "   ".join(emojis)
    correct = emojis[idx]
    explanation = (
        f"From the {left_or_right}, count {pos_idx + 1} over. "
        f"That emoji is {correct}."
    )
    distractors = [e for e in emojis if e != correct]
    rng.shuffle(distractors)
    options = rng.sample([correct] + distractors, 4)
    return corpus.build_question(
        topic="Directions",
        subtopic="Following Directions",
        question=f"Which is the {qpos}?\n{display}",
        correct_answer=correct,
        distractors=[o for o in options if o != correct],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(10, 15),
    )

GENERATORS = [
    gen_visual_matrix_double_or_swap,
    gen_count_objects,
    gen_picture_addition,
    gen_following_directions_positional,
]
