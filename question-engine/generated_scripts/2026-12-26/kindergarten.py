import random
import math
from engine import corpus

# Generator 1: Counting / Count Specific Item
def gen_count_specific_item(rng: random.Random):
    # Choose a category and pick 1 emoji from it, and 3 from another category
    cat1, cat2 = corpus.sample_distinct(corpus.EMOJI_CATEGORIES, 2, rng)
    item1 = rng.choice(corpus.EMOJI_CATEGORIES[cat1])
    distract_items = corpus.sample_distinct([e for e in corpus.EMOJI_CATEGORIES[cat2]], 3, rng)
    # Compose a group with n copies of item1 and random distractor items
    n = rng.randint(3, 6)
    all_emojis = [item1]*n + distract_items
    rng.shuffle(all_emojis)
    display = ''.join(all_emojis)
    person = rng.choice(corpus.PEOPLE)
    question = f"{person} sees these: {display}. How many {corpus.CATEGORY_DISPLAY_NAMES[cat1]} are there?"
    correct = n
    # Build distractors ensuring 4 distinct options
    distractor_pool = list(range(1, 9))
    distractor_pool = [d for d in distractor_pool if d != correct]
    distractor_choices = rng.sample(distractor_pool, 3)
    options = [correct] + distractor_choices
    rng.shuffle(options)
    formatted_options = [corpus.format_number(o) for o in options]
    explanation = f"There are {n} {corpus.CATEGORY_DISPLAY_NAMES[cat1]} ({item1}) among the group."
    return corpus.build_question(
        topic="Counting",
        subtopic="Count Specific Item",
        question=question,
        correct_answer=corpus.format_number(correct),
        distractors=[o for o in formatted_options if o != corpus.format_number(correct)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(10, 18)
    )

# Generator 2: Visual Patterns / AB Repeat
def gen_visual_pattern_ab(rng: random.Random):
    cat = rng.choice(list(corpus.EMOJI_CATEGORIES.keys()))
    items = corpus.sample_distinct(corpus.EMOJI_CATEGORIES[cat], 2, rng)
    a, b = items
    # Generate a short ABABAB pattern, missing the last emoji
    length = rng.randint(5, 7)
    seq = [a if i%2==0 else b for i in range(length)]
    missing = seq[-1]
    seq_display = ''.join(seq[:-1]) + " ?"
    person = rng.choice(corpus.PEOPLE)
    question = f"{person} made a pattern: {seq_display}. What comes next?"
    # Distractors: swap, repeat, other in category, and correct
    wrongs = [b if missing==a else a]
    wrongs += corpus.sample_distinct([e for e in corpus.EMOJI_CATEGORIES[cat] if e not in items], 2, rng)
    options = [missing] + wrongs
    # Ensure 4 unique options
    options = list(dict.fromkeys(options))
    while len(options) < 4:
        # Fill with random emoji from category not in options
        extra_pool = [e for e in corpus.EMOJI_CATEGORIES[cat] if e not in options]
        if not extra_pool:
            break
        options.append(rng.choice(extra_pool))
    options = options[:4]
    rng.shuffle(options)
    explanation = f"The pattern alternates {a} and {b}. The next is {missing}."
    return corpus.build_question(
        topic="Visual Patterns",
        subtopic="AB Repeat",
        question=question,
        correct_answer=missing,
        distractors=[o for o in options if o != missing],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(9, 16)
    )

# Generator 3: Early Math / Picture Takeaway
def gen_picture_takeaway(rng: random.Random):
    cat = rng.choice(list(corpus.EMOJI_CATEGORIES.keys()))
    item = rng.choice(corpus.EMOJI_CATEGORIES[cat])
    start = rng.randint(4, 7)
    taken = rng.randint(1, start-1)
    remain = start - taken
    display = item * start
    person = rng.choice(corpus.PEOPLE)
    action = rng.choice(["ate", "gave away", "lost", "shared"])
    question = f"{person} had {display}. {person} {action} {taken}. How many are left?"
    # Build distractors ensuring 4 distinct options
    distractor_pool = [start, taken, remain+1, remain-1, 0, 1, 2, 3, 4, 5, 6, 7, 8]
    distractor_pool = [d for d in distractor_pool if d != remain and 0 <= d <= start]
    distractor_pool = list(dict.fromkeys(distractor_pool))
    # Remove duplicates and ensure enough distractors
    while len(distractor_pool) < 3:
        distractor_pool.append(rng.randint(0, 8))
    distractor_choices = rng.sample(distractor_pool, 3)
    options = [remain] + distractor_choices
    rng.shuffle(options)
    formatted_options = [corpus.format_number(o) for o in options]
    explanation = f"Start with {start}, {taken} are {action}, so {start}-{taken}={remain} remain."
    return corpus.build_question(
        topic="Early Math",
        subtopic="Picture Takeaway",
        question=question,
        correct_answer=corpus.format_number(remain),
        distractors=[o for o in formatted_options if o != corpus.format_number(remain)],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(10, 18)
    )

# Generator 4: Classification / Odd One Out
def gen_odd_one_out(rng: random.Random):
    # Pick two categories
    cat_main, cat_odd = corpus.sample_distinct(corpus.EMOJI_CATEGORIES, 2, rng)
    # 3 from main, 1 from odd
    main_items = corpus.sample_distinct(corpus.EMOJI_CATEGORIES[cat_main], 3, rng)
    odd_item = rng.choice(corpus.EMOJI_CATEGORIES[cat_odd])
    options = main_items + [odd_item]
    rng.shuffle(options)
    # Ensure 4 unique options
    options = list(dict.fromkeys(options))
    while len(options) < 4:
        # Add random emoji from main category not in options
        extra_pool = [e for e in corpus.EMOJI_CATEGORIES[cat_main] if e not in options]
        if not extra_pool:
            break
        options.append(rng.choice(extra_pool))
    options = options[:4]
    question = f"Which is different from the others: {' '.join(options)}?"
    correct = odd_item
    explanation = f"{correct} is from {corpus.CATEGORY_DISPLAY_NAMES[cat_odd]}, others are from {corpus.CATEGORY_DISPLAY_NAMES[cat_main]}."
    return corpus.build_question(
        topic="Classification",
        subtopic="Odd One Out",
        question=question,
        correct_answer=correct,
        distractors=[o for o in options if o != correct],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(8, 15)
    )

GENERATORS = [
    gen_count_specific_item,
    gen_visual_pattern_ab,
    gen_picture_takeaway,
    gen_odd_one_out,
]
