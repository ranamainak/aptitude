"""Extensive dynamic input corpus and distractor utilities shared by all generators."""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, TypeVar

T = TypeVar("T")

# ---------------------------------------------------------------------------
# CULTURALLY DIVERSE NAMES, PLACES, ORGANIZATIONS, REAL-WORLD CONTEXTS
# ---------------------------------------------------------------------------

PEOPLE_MALE: Tuple[str, ...] = (
    "Aarav", "Rohan", "Vikram", "Kabir", "Arjun", "Siddharth", "Karan", "Dev",
    "Nikhil", "Aditya", "Rahul", "Suresh", "Manish", "Varun", "Liam", "Noah",
    "Lucas", "Ethan", "Mateo", "Leo", "Daniel", "Samuel", "Benjamin", "Omar",
    "Yusuf", "Kenji", "Wei", "Min-Jun", "Ji-Hoon", "Diego", "Marco", "Jonas",
    "Kofi", "Tariq", "Rishi",
)

PEOPLE_FEMALE: Tuple[str, ...] = (
    "Aanya", "Priya", "Neha", "Meera", "Diya", "Ananya", "Ishita", "Riya",
    "Kavya", "Tanvi", "Sneha", "Pooja", "Shreya", "Nandini", "Maya", "Olivia",
    "Emma", "Sophia", "Amelia", "Isabella", "Chloe", "Grace", "Hannah", "Zara",
    "Layla", "Nadia", "Hana", "Mei", "Sofia", "Elena", "Freya", "Amara",
    "Tessa", "Farah", "Simran",
)

PEOPLE: Tuple[str, ...] = PEOPLE_MALE + PEOPLE_FEMALE


def with_article(phrase: str, capitalize: bool = False) -> str:
    """Return 'a/an <phrase>' (or 'A/An <phrase>' when capitalize=True)."""
    cleaned = phrase.strip()
    if not cleaned:
        return cleaned
    lower = cleaned.lower()
    use_an = lower[0] in "aeiou" and not lower.startswith(("uni", "eur", "one"))
    art = ("An" if capitalize else "an") if use_an else ("A" if capitalize else "a")
    return f"{art} {cleaned}"

CITIES: Tuple[str, ...] = (
    "Mumbai", "Delhi", "Bengaluru", "Kolkata", "Chennai", "Hyderabad", "Pune",
    "Jaipur", "Ahmedabad", "Kochi", "London", "Paris", "Berlin", "Madrid",
    "Rome", "Amsterdam", "Zurich", "Vienna", "Dublin", "Stockholm", "Tokyo",
    "Osaka", "Seoul", "Singapore", "Sydney", "Melbourne", "Auckland",
    "Toronto", "Vancouver", "Montreal", "New York", "Chicago", "Boston",
    "Seattle", "Austin", "Denver", "San Diego", "Dubai", "Cairo", "Nairobi",
    "Cape Town", "Lisbon", "Prague", "Warsaw", "Bangkok", "Manila",
)

VENUES: Tuple[str, ...] = (
    "library", "bakery", "bookshop", "science lab", "community center",
    "train station", "airport terminal", "botanical garden", "art museum",
    "warehouse", "concert hall", "sports complex", "farmers market", "cafe",
    "clinic", "workshop", "print shop", "greenhouse", "studio", "campus",
)

PROFESSIONS: Tuple[str, ...] = (
    "architect", "biologist", "carpenter", "chemist", "chef", "data analyst",
    "designer", "doctor", "economist", "electrician", "engineer", "farmer",
    "geologist", "illustrator", "journalist", "librarian", "mechanic",
    "musician", "nurse", "pharmacist", "photographer", "pilot", "plumber",
    "professor", "researcher", "sculptor", "software developer", "tailor",
    "teacher", "translator", "veterinarian", "watchmaker",
)

COMPANIES: Tuple[str, ...] = (
    "Northstar Logistics", "Crestline Foods", "Meridian Solar", "Harborview Tech",
    "Evergreen Mills", "Cobalt Robotics", "Bluepeak Analytics", "Summit Textiles",
    "Redwood Publishing", "Silverline Motors", "Vanguard Pharma", "Oakridge Retail",
    "Beacon Energy", "Pinnacle Instruments", "Clearwater Foods", "Horizon Freight",
)

DEPARTMENTS: Tuple[str, ...] = (
    "Engineering", "Finance", "Marketing", "Operations", "Design",
    "Research", "Quality Assurance", "Customer Support", "Logistics", "Product",
)

VEHICLES_TEXT: Tuple[str, ...] = (
    "car", "train", "bus", "bicycle", "scooter", "ferry", "metro",
    "delivery van", "electric bike", "express coach", "motorboat", "shuttle",
)

MONTHS: Tuple[str, ...] = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)

DAYS_OF_WEEK: Tuple[str, ...] = (
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
)

# (item_name, min_unit_price, max_unit_price)
ITEMS_WITH_PRICES: Tuple[Tuple[str, int, int], ...] = (
    ("notebook", 2, 12), ("pen", 1, 6), ("backpack", 25, 80), ("coffee mug", 6, 18),
    ("water bottle", 8, 25), ("desk lamp", 18, 60), ("headphones", 30, 140),
    ("keyboard", 28, 95), ("mouse", 12, 45), ("jacket", 40, 160),
    ("sneakers", 45, 150), ("umbrella", 10, 30), ("wallet", 15, 55),
    ("wristwatch", 50, 220), ("helmet", 25, 85), ("blender", 35, 110),
    ("kettle", 22, 65), ("toaster", 24, 70), ("chair", 45, 180),
    ("bookshelf", 60, 240), ("plant pot", 6, 28), ("picture frame", 8, 32),
    ("chess set", 16, 60), ("football", 14, 42), ("tennis racket", 35, 120),
    ("yoga mat", 15, 48), ("sketchbook", 5, 20), ("paint set", 12, 45),
    ("puzzle box", 10, 35), ("scarf", 12, 40), ("sunglasses", 18, 85),
    ("lunch box", 8, 28), ("thermos", 14, 42), ("charger", 12, 40),
    ("speaker", 28, 120), ("camera bag", 32, 95), ("tripod", 24, 88),
    ("pillow", 14, 48), ("blanket", 22, 75), ("towel", 8, 28),
    ("apple basket", 6, 20), ("honey jar", 5, 18), ("olive oil bottle", 9, 26),
    ("tea tin", 6, 22), ("coffee bag", 8, 24), ("cheese wheel", 12, 36),
    ("bread loaf", 2, 7), ("cake box", 14, 45), ("flower bouquet", 12, 42),
    ("gift hamper", 25, 95), ("candle set", 10, 34), ("board game", 18, 55),
)

CURRENCIES: Tuple[str, ...] = ("$", "€", "£", "₹")

# ---------------------------------------------------------------------------
# EMOJI VISUAL LIBRARIES (12 strictly non-overlapping categories)
# ---------------------------------------------------------------------------

EMOJI_CATEGORIES: Dict[str, Tuple[str, ...]] = {
    "fruits": ("🍒", "🍉", "🍎", "🍌", "🍇", "🥭", "🍍", "🥝", "🍓", "🍊"),
    "animals": ("🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐸", "🐷"),
    "shapes": ("🟥", "🔵", "🟢", "🟡", "🔺", "🔷", "🔶", "⬜", "⬛", "🟣"),
    "vehicles": ("🚗", "🚕", "🚌", "🚓", "🚑", "🚒", "🚜", "🚲", "✈️", "🚀"),
    "nature": ("☀️", "☁️", "🌧️", "❄️", "🌈", "🌙", "🌸", "🍁", "🍄", "🌵"),
    "sea_creatures": ("🐳", "🐬", "🐟", "🐠", "🐡", "🦈", "🐙", "🦀", "🦞", "🐚"),
    "birds": ("🐦", "🐧", "🦅", "🦆", "🦉", "🐔", "🐣", "🦜", "🦚", "🦢"),
    "insects": ("🐞", "🦋", "🐛", "🐜", "🐝", "🪲", "🦗", "🕷️", "🐌", "🦂"),
    "food": ("🍔", "🍕", "🌭", "🥪", "🌮", "🍦", "🍩", "🍪", "🎂", "🍿"),
    "sports": ("⚽", "🏀", "🏈", "⚾", "🎾", "🏐", "🏉", "🎱", "🏓", "🏸"),
    "objects": ("🎈", "🎉", "🎁", "🧸", "🪁", "🔔", "⌚", "📷", "💡", "📚"),
    "space": ("🪐", "🌍", "🌕", "☄️", "🛸", "🛰️", "🌠", "🌌", "🧑‍🚀", "🔭"),
}

CATEGORY_DISPLAY_NAMES: Dict[str, str] = {
    "fruits": "Fruits",
    "animals": "Animals",
    "shapes": "Shapes",
    "vehicles": "Vehicles",
    "nature": "Nature items",
    "sea_creatures": "Sea creatures",
    "birds": "Birds",
    "insects": "Insects",
    "food": "Foods",
    "sports": "Sports items",
    "objects": "Objects",
    "space": "Space items",
}

# Consistent shape geometry facts (no contradictory star sides)
SHAPE_FACTS: Tuple[Tuple[str, str, int], ...] = (
    ("🔺", "Triangle", 3),
    ("🟥", "Square", 4),
    ("🔷", "Diamond", 4),
    ("⬟", "Pentagon", 5),
    ("⬡", "Hexagon", 6),
    ("🟢", "Circle", 0),
)

# 30+ intuitive emoji associations for Kindergarten / Easy
VISUAL_ASSOCIATIONS: Tuple[Tuple[str, str, str], ...] = (
    ("🐵", "🍌", "Monkeys eat bananas"),
    ("🐶", "🦴", "Dogs chew bones"),
    ("🐰", "🥕", "Rabbits eat carrots"),
    ("🐝", "🌻", "Bees visit flowers"),
    ("🐭", "🧀", "Mice love cheese"),
    ("🐱", "🥛", "Cats drink milk"),
    ("🐼", "🎋", "Pandas eat bamboo"),
    ("🚗", "⛽", "Cars need fuel"),
    ("🌧️", "☂️", "Umbrellas keep you dry in rain"),
    ("🔐", "🔑", "Keys open locks"),
    ("🦶", "👟", "Shoes go on feet"),
    ("🦷", "🪥", "Toothbrushes clean teeth"),
    ("✋", "🧤", "Gloves go on hands"),
    ("☀️", "🕶️", "Sunglasses protect eyes in sunlight"),
    ("❄️", "🧣", "Scarves keep you warm in snow"),
    ("🐟", "🌊", "Fish live in water"),
    ("🐦", "🪺", "Birds live in nests"),
    ("🕷️", "🕸️", "Spiders spin webs"),
    ("🎨", "🖌️", "Painters use brushes"),
    ("📚", "🏫", "Books belong in school"),
    ("⚽", "🥅", "Footballs are kicked into goals"),
    ("🎂", "🕯️", "Birthday cakes have candles"),
    ("🌙", "🛌", "Nighttime is for sleep"),
    ("✉️", "📮", "Letters go in mailboxes"),
    ("🍳", "🥚", "Eggs are cooked in pans"),
    ("🪵", "🔥", "Firewood fuels a campfire"),
    ("🌱", "💧", "Plants need water to grow"),
    ("🧵", "🪡", "Thread goes through a needle"),
    ("🎵", "🎧", "Headphones play music"),
    ("⏰", "🌅", "Alarms wake you up in the morning"),
    ("👶", "🍼", "Babies drink from bottles"),
    ("👑", "🤴", "A king wears a crown"),
)

# Categorized verbal analogies: (a, b, c, answer, distractors, reason)
VERBAL_ANALOGIES: Tuple[Tuple[str, str, str, str, Tuple[str, str, str], str], ...] = (
    ("Doctor", "Hospital", "Teacher", "School", ("Library", "Court", "Bank"), "A doctor works in a hospital; a teacher works in a school."),
    ("Painter", "Brush", "Writer", "Pen", ("Stage", "Compass", "Hammer"), "A painter uses a brush; a writer uses a pen."),
    ("Carpenter", "Saw", "Surgeon", "Scalpel", ("Telescope", "Whistle", "Ruler"), "A carpenter uses a saw; a surgeon uses a scalpel."),
    ("Bird", "Nest", "Bee", "Hive", ("Burrow", "Stable", "Cave"), "A bird lives in a nest; a bee lives in a hive."),
    ("Dog", "Kennel", "Horse", "Stable", ("Den", "Coop", "Pond"), "A dog stays in a kennel; a horse stays in a stable."),
    ("Hot", "Cold", "Light", "Dark", ("Bright", "Fast", "Wide"), "Hot and cold are opposites; light and dark are opposites."),
    ("Expand", "Contract", "Ascend", "Descend", ("Climb", "Hover", "Float"), "Expand/contract and ascend/descend are antonym pairs."),
    ("Finger", "Hand", "Toe", "Foot", ("Knee", "Arm", "Shoulder"), "A finger is part of a hand; a toe is part of a foot."),
    ("Chapter", "Book", "Scene", "Play", ("Cover", "Author", "Library"), "A chapter is a section of a book; a scene is a section of a play."),
    ("Petal", "Flower", "Spoke", "Wheel", ("Road", "Engine", "Brake"), "A petal is part of a flower; a spoke is part of a wheel."),
    ("Thermometer", "Temperature", "Odometer", "Distance", ("Speed", "Mass", "Pressure"), "A thermometer measures temperature; an odometer measures distance."),
    ("Barometer", "Pressure", "Scale", "Weight", ("Volume", "Time", "Length"), "A barometer measures pressure; a scale measures weight."),
    ("Clock", "Time", "Ruler", "Length", ("Color", "Sound", "Area"), "A clock measures time; a ruler measures length."),
    ("Chef", "Kitchen", "Pilot", "Cockpit", ("Garage", "Studio", "Harbor"), "A chef works in a kitchen; a pilot works in a cockpit."),
    ("Judge", "Courtroom", "Actor", "Stage", ("Runway", "Foundry", "Quarry"), "A judge works in a courtroom; an actor performs on a stage."),
    ("Puppy", "Dog", "Kitten", "Cat", ("Sheep", "Rabbit", "Horse"), "A puppy is a young dog; a kitten is a young cat."),
    ("Cub", "Lion", "Calf", "Cow", ("Eagle", "Frog", "Spider"), "A cub is a young lion; a calf is a young cow."),
    ("Flour", "Bread", "Milk", "Butter", ("Honey", "Sugar", "Rice"), "Bread is made from flour; butter is made from milk."),
    ("Grape", "Raisin", "Plum", "Prune", ("Fig", "Date", "Berry"), "A dried grape is a raisin; a dried plum is a prune."),
    ("Hungry", "Eat", "Thirsty", "Drink", ("Sleep", "Walk", "Speak"), "Hunger leads to eating; thirst leads to drinking."),
    ("Tired", "Rest", "Cold", "Shiver", ("Run", "Cheer", "Laugh"), "Being tired calls for rest; being cold causes shivering."),
    ("Eye", "See", "Ear", "Hear", ("Smell", "Taste", "Touch"), "Eyes are for seeing; ears are for hearing."),
    ("Fish", "School", "Lion", "Pride", ("Flock", "Pack", "Swarm"), "A group of fish is a school; a group of lions is a pride."),
    ("Wolf", "Pack", "Bee", "Swarm", ("Herd", "Pod", "Litter"), "A group of wolves is a pack; a group of bees is a swarm."),
    ("Scissors", "Cut", "Needle", "Sew", ("Write", "Paint", "Measure"), "Scissors are used to cut; a needle is used to sew."),
    ("Telescope", "Stars", "Microscope", "Cells", ("Clouds", "Mountains", "Oceans"), "A telescope views distant stars; a microscope views tiny cells."),
    ("Ship", "Harbor", "Train", "Station", ("Runway", "Canal", "Trail"), "A ship docks at a harbor; a train stops at a station."),
    ("Car", "Garage", "Plane", "Hangar", ("Depot", "Dock", "Barn"), "A car is parked in a garage; a plane is stored in a hangar."),
    ("Composer", "Symphony", "Architect", "Blueprint", ("Ticket", "Invoice", "Parcel"), "A composer creates a symphony; an architect creates a blueprint."),
    ("Baker", "Oven", "Blacksmith", "Forge", ("Loom", "Easel", "Kiln"), "A baker works with an oven; a blacksmith works with a forge."),
)

# Semantic odd-one-out word groups: (label, in_group_words, outsiders)
ODD_ONE_OUT_GROUPS: Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...]], ...] = (
    ("Prime numbers", ("2", "3", "5", "7", "11", "13", "17", "19", "23", "29"), ("4", "9", "15", "21", "25", "27")),
    ("Perfect squares", ("4", "9", "16", "25", "36", "49", "64", "81"), ("12", "18", "24", "30", "45", "54")),
    ("String instruments", ("Violin", "Cello", "Guitar", "Harp", "Viola"), ("Flute", "Trumpet", "Drum", "Clarinet")),
    ("Woodwind instruments", ("Flute", "Clarinet", "Oboe", "Bassoon"), ("Trombone", "Violin", "Cymbal", "Piano")),
    ("Planets", ("Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Neptune"), ("Pluto", "Moon", "Sun", "Titan", "Ceres")),
    ("Polygons", ("Triangle", "Square", "Pentagon", "Hexagon", "Octagon"), ("Circle", "Oval", "Sphere", "Cylinder")),
    ("Mammals", ("Whale", "Dolphin", "Bat", "Elephant", "Otter"), ("Shark", "Penguin", "Crocodile", "Salmon")),
    ("Reptiles", ("Lizard", "Cobra", "Gecko", "Tortoise", "Iguana"), ("Frog", "Salamander", "Newt", "Toad")),
    ("Noble gases", ("Helium", "Neon", "Argon", "Krypton", "Xenon"), ("Oxygen", "Nitrogen", "Hydrogen", "Chlorine")),
    ("Metals", ("Copper", "Iron", "Silver", "Gold", "Aluminum"), ("Sulfur", "Carbon", "Phosphorus", "Bromine")),
    ("Asian capitals", ("Tokyo", "Seoul", "Bangkok", "Hanoi", "Jakarta"), ("Sydney", "Cairo", "Lisbon", "Ottawa")),
    ("European capitals", ("Paris", "Berlin", "Rome", "Madrid", "Vienna"), ("Toronto", "Dubai", "Nairobi", "Lima")),
    ("Currencies", ("Euro", "Yen", "Rupee", "Dollar", "Pound"), ("Kilogram", "Pascal", "Joule", "Kelvin")),
    ("SI units", ("Meter", "Second", "Kelvin", "Ampere", "Mole"), ("Inch", "Pound", "Gallon", "Mile")),
    ("Citrus fruits", ("Orange", "Lemon", "Lime", "Grapefruit", "Pomelo"), ("Apple", "Mango", "Grape", "Pear")),
    ("Root vegetables", ("Carrot", "Beetroot", "Radish", "Turnip", "Parsnip"), ("Spinach", "Lettuce", "Cabbage", "Broccoli")),
    ("Programming languages", ("Python", "Kotlin", "Rust", "Swift", "Go"), ("Linux", "Docker", "Nginx", "SQLite")),
    ("Web browsers", ("Chrome", "Firefox", "Safari", "Edge", "Brave"), ("Android", "Windows", "Ubuntu", "macOS")),
    ("Parts of a cell", ("Nucleus", "Ribosome", "Cytoplasm", "Membrane"), ("Femur", "Tendon", "Retina", "Bronchus")),
    ("Olympic swimming strokes", ("Freestyle", "Backstroke", "Breaststroke", "Butterfly"), ("Vault", "Hurdles", "Slalom", "Dribbling")),
    ("Chess pieces", ("Knight", "Bishop", "Rook", "Queen", "Pawn"), ("Striker", "Goalkeeper", "Pitcher", "Wicket")),
    ("Seasons", ("Spring", "Summer", "Autumn", "Winter"), ("Monday", "Noon", "Eclipse", "Solstice")),
    ("Continents", ("Asia", "Africa", "Europe", "Australia", "Antarctica"), ("Greenland", "Madagascar", "Iceland", "Borneo")),
    ("Logical fallacies", ("Strawman", "Red Herring", "Ad Hominem", "False Dilemma"), ("Syllogism", "Deduction", "Theorem", "Axiom")),
    ("Conic sections", ("Circle", "Ellipse", "Parabola", "Hyperbola"), ("Tetrahedron", "Prism", "Rhombus", "Cube")),
)


# ---------------------------------------------------------------------------
# SAMPLING, FORMATTING, AND SMART DISTRACTOR HELPERS
# ---------------------------------------------------------------------------

def sample_distinct(seq: Sequence[T], k: int, rng: random.Random) -> List[T]:
    """Return k distinct elements from seq using rng."""
    if k > len(seq):
        raise ValueError(f"Cannot sample {k} distinct items from sequence of length {len(seq)}")
    return rng.sample(list(seq), k)


def format_number(value: float | int, decimals: int = 0, prefix: str = "", suffix: str = "") -> str:
    """Format a number deterministically without locale surprises."""
    if decimals <= 0 and (isinstance(value, int) or abs(value - round(value)) < 1e-9):
        body = f"{int(round(value))}"
    else:
        body = f"{value:.{decimals}f}"
        if "." in body:
            body = body.rstrip("0").rstrip(".")
        if body == "-0":
            body = "0"
    if prefix and body.startswith("-"):
        return f"-{prefix}{body[1:]}{suffix}"
    return f"{prefix}{body}{suffix}"


def _clean_text(value: Any) -> str:
    return " ".join(str(value).strip().split()) if value is not None else ""


def numeric_distractors(
    correct: float | int,
    rng: random.Random,
    mistake_candidates: Optional[Iterable[float | int]] = None,
    *,
    allow_negative: bool = False,
    prefix: str = "",
    suffix: str = "",
    decimals: int = 0,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
) -> List[str]:
    """Generate 3 plausible, distinct formatted distractors around `correct`."""
    correct_str = format_number(correct, decimals=decimals, prefix=prefix, suffix=suffix)
    chosen: List[str] = []
    seen = {correct_str}

    def _try_add(val: float | int) -> bool:
        if math.isnan(val) or math.isinf(val):
            return False
        if not allow_negative and val < 0:
            return False
        if min_value is not None and val < min_value:
            return False
        if max_value is not None and val > max_value:
            return False
        if decimals <= 0:
            val = int(round(val))
        else:
            val = round(val, decimals)
        text = format_number(val, decimals=decimals, prefix=prefix, suffix=suffix)
        if text not in seen:
            seen.add(text)
            chosen.append(text)
            return True
        return False

    if mistake_candidates:
        pool = list(mistake_candidates)
        rng.shuffle(pool)
        for cand in pool:
            if len(chosen) >= 3:
                break
            _try_add(cand)

    magnitude = max(1.0, abs(float(correct)))
    if decimals > 0:
        step = max(10 ** (-decimals), round(magnitude * 0.08, decimals))
        multipliers = [-3, -2, -1, 1, 2, 3, -4, 4, -5, 5]
    elif magnitude <= 12:
        step = 1
        multipliers = [-3, -2, -1, 1, 2, 3, 4, 5, -4, 6]
    elif magnitude <= 100:
        step = rng.choice([1, 2, 3, 5])
        multipliers = [-4, -3, -2, -1, 1, 2, 3, 4, 5, 6]
    elif magnitude <= 1000:
        step = max(5, int(round(magnitude * rng.choice([0.04, 0.05, 0.08, 0.1]))))
        multipliers = [-3, -2, -1, 1, 2, 3, 4, -4, 5]
    else:
        step = max(10, int(round(magnitude * rng.choice([0.05, 0.08, 0.1, 0.12]) / 10.0) * 10))
        multipliers = [-3, -2, -1, 1, 2, 3, 4, -4]

    rng.shuffle(multipliers)
    for mult in multipliers:
        if len(chosen) >= 3:
            break
        _try_add(correct + mult * step)

    extra = step
    attempts = 0
    while len(chosen) < 3 and attempts < 40:
        attempts += 1
        _try_add(correct + extra)
        if len(chosen) < 3:
            _try_add(correct - extra)
        extra += step if step > 0 else 1

    return chosen[:3]


def ratio_distractors(a: int, b: int, rng: random.Random) -> List[str]:
    """Generate 3 distinct simplified ratio distractors for a:b."""
    g = math.gcd(abs(a), abs(b)) or 1
    sa, sb = a // g, b // g
    correct = f"{sa}:{sb}"
    candidates = [
        (sb, sa),
        (sa + 1, sb),
        (sa, sb + 1),
        (max(1, sa - 1), sb),
        (sa, max(1, sb - 1)),
        (sa + 2, sb + 1),
        (sa + 1, sb + 2),
        (sa * 2, max(1, sb + 1)),
    ]
    rng.shuffle(candidates)
    seen = {correct}
    out: List[str] = []
    for x, y in candidates:
        if x <= 0 or y <= 0:
            continue
        gx = math.gcd(x, y)
        label = f"{x // gx}:{y // gx}"
        if label not in seen:
            seen.add(label)
            out.append(label)
        if len(out) == 3:
            break
    k = 1
    while len(out) < 3:
        label = f"{sa + k}:{sb + 2 * k + 1}"
        if label not in seen:
            seen.add(label)
            out.append(label)
        k += 1
    return out


def fraction_distractors(num: int, den: int, rng: random.Random) -> List[str]:
    """Generate 3 distinct simplified fraction distractors for num/den."""
    f = Fraction(num, den)
    correct = f"{f.numerator}/{f.denominator}" if f.denominator != 1 else f"{f.numerator}"
    candidates = [
        Fraction(f.numerator + 1, f.denominator),
        Fraction(max(1, f.numerator - 1), f.denominator) if f.numerator > 1 else Fraction(1, f.denominator + 1),
        Fraction(f.numerator, f.denominator + 1),
        Fraction(f.numerator, max(2, f.denominator - 1)),
        Fraction(f.numerator + 1, f.denominator + 1),
        Fraction(1, 1) - f if 0 < f < 1 else Fraction(f.numerator + 2, f.denominator + 1),
        Fraction(f.numerator, f.denominator + 2),
    ]
    rng.shuffle(candidates)
    seen = {correct}
    out: List[str] = []
    for cand in candidates:
        if cand <= 0:
            continue
        label = f"{cand.numerator}/{cand.denominator}" if cand.denominator != 1 else f"{cand.numerator}"
        if label not in seen:
            seen.add(label)
            out.append(label)
        if len(out) == 3:
            break
    k = 2
    while len(out) < 3:
        cand = Fraction(max(1, f.numerator), f.denominator + k)
        label = f"{cand.numerator}/{cand.denominator}"
        if label not in seen:
            seen.add(label)
            out.append(label)
        k += 1
    return out


def format_time_12h(hour: int, minute: int = 0) -> str:
    """Format valid 12-hour clock time (1..12):(00..59)."""
    total_mins = ((hour % 12) * 60 + minute) % (12 * 60)
    h = total_mins // 60
    m = total_mins % 60
    if h == 0:
        h = 12
    return f"{h}:{m:02d}"


def time_12h_distractors(hour: int, minute: int, rng: random.Random) -> List[str]:
    """Generate 3 distinct valid 12-hour clock distractors."""
    correct = format_time_12h(hour, minute)
    offsets = [-120, -60, -30, -15, 15, 30, 60, 120, 180, -180, 45, -45]
    rng.shuffle(offsets)
    seen = {correct}
    out: List[str] = []
    for off in offsets:
        label = format_time_12h(hour, minute + off)
        if label not in seen:
            seen.add(label)
            out.append(label)
        if len(out) == 3:
            break
    return out


def build_question(
    *,
    topic: str,
    subtopic: str,
    question: str,
    correct_answer: str,
    distractors: Sequence[str],
    explanation: str,
    rng: random.Random,
    estimated_seconds: int = 30,
) -> Dict[str, Any]:
    """Validate and construct a canonical v2 question dictionary."""
    q_text = str(question).strip()
    t_text = _clean_text(topic)
    st_text = _clean_text(subtopic)
    exp_text = str(explanation).strip()
    correct_str = str(correct_answer).strip()

    if not q_text or not t_text or not st_text or not correct_str or not exp_text:
        raise ValueError("Question fields must be non-empty")

    options: List[str] = [correct_str]
    seen = {correct_str}
    for d in distractors:
        ds = str(d).strip()
        if ds and ds not in seen:
            seen.add(ds)
            options.append(ds)
        if len(options) == 4:
            break

    if len(options) != 4:
        raise ValueError(f"Expected 4 distinct options, got {len(options)}: {options!r}")

    rng.shuffle(options)
    correct_index = options.index(correct_str)
    return {
        "topic": t_text,
        "subtopic": st_text,
        "question": q_text,
        "options": options,
        "correct_index": correct_index,
        "explanation": exp_text,
        "estimated_seconds": max(5, int(estimated_seconds)),
    }


def make_generator(
    topic: str,
    subtopic: str,
    func: Callable[[random.Random], Dict[str, Any]],
) -> Callable[[random.Random], Dict[str, Any]]:
    """Attach topic/subtopic metadata to a generator function."""
    func.__topic__ = topic  # type: ignore[attr-defined]
    func.__subtopic__ = subtopic  # type: ignore[attr-defined]
    return func
