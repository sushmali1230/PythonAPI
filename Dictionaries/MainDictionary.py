"""Main dictionary module that processes input and forms English responses."""

from pathlib import Path
import re
import sys

if __package__ in (None, ""):
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from Dictionaries.Language import LanguageDictionary as lang
from Dictionaries.Locations import LocationMapping as locations
from Dictionaries.Locations import TouristData as tourist
from Dictionaries.Maths import ArithmeticsDictionary as maths
from Dictionaries.News import FinanceNews as finance_news
from Dictionaries.News import GeneralNews as general_news
from Dictionaries.News import PoliticalNews as news
from Dictionaries.News import SportsNews as sports_news
from Dictionaries.Weather import WeatherData as weather

TEMPLATES = lang.SENTENCE_FORMATION["templates"]
PUNCTUATION = lang.SENTENCE_FORMATION["punctuation"]
MATH_TEMPLATES = maths.ARITHMETIC_TEMPLATES
_NUM_PATTERN = r"-?\d+(?:\.\d+)?"


def _flatten_dict_lists(grouped_data: dict[str, list[str]]) -> list[str]:
    """Flatten a dict mapping category names to lists of words."""
    words: list[str] = []
    for items in grouped_data.values():
        words.extend(items)
    return words


ALL_NOUNS = set(_flatten_dict_lists(lang.NOUNS))
ALL_ADJECTIVES = set(_flatten_dict_lists(lang.ADJECTIVES))
ALL_ADVERBS = set(_flatten_dict_lists(lang.ADVERBS))
ALL_PRONOUNS = set(_flatten_dict_lists(lang.PRONOUNS))
ALL_ARTICLES = set(lang.ARTICLES["definite"] + lang.ARTICLES["indefinite"])
ALL_PREPOSITIONS = set(lang.PREPOSITIONS)
ALL_CONJUNCTIONS = set(
    lang.CONJUNCTIONS["coordinating"] + lang.CONJUNCTIONS["subordinating"]
)
ALL_INTERJECTIONS = set(_flatten_dict_lists(lang.INTERJECTIONS))
ALL_MODALS = set(lang.AUXILIARY_VERBS["modals"])
ALL_QUESTION_WORDS = set(lang.QUESTION_WORDS.keys())

# Reverse map from any conjugated verb form -> base verb
VERB_FORM_TO_BASE: dict[str, str] = {}
for _base, _forms in lang.VERBS.items():
    VERB_FORM_TO_BASE[_base] = _base
    for _form in _forms.values():
        VERB_FORM_TO_BASE.setdefault(_form, _base)

# Also index auxiliary forms of "be", "do", and "have"
for _aux_base in ("be", "do", "have"):
    _aux = lang.AUXILIARY_VERBS[_aux_base]
    for _form in _aux["present"].values():
        VERB_FORM_TO_BASE.setdefault(_form, _aux_base)
    if isinstance(_aux["past"], dict):
        for _form in _aux["past"].values():
            VERB_FORM_TO_BASE.setdefault(_form, _aux_base)
    else:
        VERB_FORM_TO_BASE.setdefault(_aux["past"], _aux_base)


def getLanguageData() -> dict:
    """Return the complete English language dictionary data."""
    return lang.LANGUAGE_DATA


def getArithmeticsData() -> dict:
    """Return the complete arithmetic operations dictionary data."""
    return maths.ARITHMETICS_DATA


def getLocationsData() -> dict:
    """Return the OpenStreetMap location mapping configuration and templates."""
    return locations.LOCATION_DATA


def getTouristData() -> dict:
    """Return the OpenStreetMap Overpass tourism configuration and templates."""
    return tourist.TOURIST_DATA


def getPoliticalNewsData() -> dict:
    """Return the FreeNewsApi.io political news configuration and templates."""
    return news.NEWS_DATA


def getSportsNewsData() -> dict:
    """Return the FreeNewsApi.io sports news configuration and templates."""
    return sports_news.SPORTS_NEWS_DATA


def getFinanceNewsData() -> dict:
    """Return the FreeNewsApi.io finance news configuration and templates."""
    return finance_news.FINANCE_NEWS_DATA


def getGeneralNewsData() -> dict:
    """Return the FreeNewsApi.io general news configuration and templates."""
    return general_news.GENERAL_NEWS_DATA


def getWeatherData() -> dict:
    """Return the weather API configuration, codes, and response templates."""
    return weather.WEATHER_DATA


def _normalize_text(text: str) -> str:
    """Lowercase text, expand contractions, and clean extra whitespace."""
    cleaned = text.strip().lower()
    cleaned = cleaned.replace("\u2019", "'")
    for contraction, expanded in lang.CONTRACTIONS.items():
        cleaned = re.sub(rf"\b{re.escape(contraction)}\b", expanded, cleaned)
    cleaned = re.sub(r"[^a-z0-9'\s,-]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _format_sentence(text: str, ending: str = ".") -> str:
    """Capitalize the first character and ensure proper ending punctuation."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    if text[-1] not in ".!?":
        text = f"{text}{ending}"
    return text[0].upper() + text[1:]


def _join_list_naturally(items: list[str]) -> str:
    """Join a list of items as 'a', 'a and b', or 'a, b, and c'."""
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return f"{', '.join(items[:-1])}, and {items[-1]}"


def choose_article(word: str) -> str:
    """Return 'a' or 'an' appropriate for the given English word."""
    cleaned = word.strip().lower()
    if not cleaned:
        return "a"
    if cleaned in lang.ARTICLES["vowel_sound_exceptions"]["use_an"]:
        return "an"
    if cleaned in lang.ARTICLES["vowel_sound_exceptions"]["use_a"]:
        return "a"
    return "an" if cleaned[0] in lang.LETTERS["vowels"] else "a"


def number_to_words(value: int) -> str:
    """Convert an integer into English words using LanguageDictionary.NUMBERS."""
    units = lang.NUMBERS["units"]
    tens = lang.NUMBERS["tens"]
    scales = lang.NUMBERS["scales"]

    if value < 0:
        return f"minus {number_to_words(-value)}"
    if value < 20:
        return units[value]
    if value < 100:
        ten_part = (value // 10) * 10
        remainder = value % 10
        return tens[ten_part] if remainder == 0 else f"{tens[ten_part]}-{units[remainder]}"

    for scale_value in sorted(scales.keys(), reverse=True):
        if value >= scale_value:
            count = value // scale_value
            remainder = value % scale_value
            scale_word = scales[scale_value]
            prefix = f"{number_to_words(count)} {scale_word}"
            if remainder == 0:
                return prefix
            return f"{prefix} {number_to_words(remainder)}"

    return str(value)


def pluralize_noun(noun: str) -> str:
    """Return the plural form of an English noun."""
    word = noun.strip().lower()
    if not word:
        return ""
    if word in lang.IRREGULAR_PLURALS:
        return lang.IRREGULAR_PLURALS[word]
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return f"{word}es"
    if word.endswith("y") and len(word) > 1 and word[-2] not in lang.LETTERS["vowels"]:
        return f"{word[:-1]}ies"
    return f"{word}s"


def _conjugate_be(subject: str, tense: str = "present") -> str:
    """Return the correct form of 'be' for the given subject and tense."""
    subj = subject.strip().lower()
    if tense == "future":
        return "will be"
    table = lang.AUXILIARY_VERBS["be"]["past" if tense == "past" else "present"]
    if subj in table:
        return table[subj]
    if subj.endswith("s") and subj not in ("this", "bus", "glass", "grass"):
        return "were" if tense == "past" else "are"
    return "was" if tense == "past" else "is"


def _get_do_aux(subject: str, tense: str = "present") -> str:
    """Return the correct auxiliary form of 'do' for the given subject and tense."""
    subj = subject.strip().lower()
    if tense == "past":
        return "did"
    if tense == "future":
        return "will"
    table = lang.AUXILIARY_VERBS["do"]["present"]
    return table.get(subj, "does")


def conjugate_verb(base_verb: str, subject: str, tense: str = "present") -> str:
    """Conjugate a verb for the given subject and tense."""
    verb = VERB_FORM_TO_BASE.get(base_verb.strip().lower(), base_verb.strip().lower())
    subj = subject.strip().lower()
    subject_groups = lang.SENTENCE_FORMATION["subject_groups"]

    if verb == "be":
        return _conjugate_be(subj, tense)
    if tense == "future":
        return f"will {verb}"

    forms = lang.VERBS.get(verb)
    if tense == "past":
        if forms:
            return forms["past"]
        return f"{verb}d" if verb.endswith("e") else f"{verb}ed"
    if tense == "continuous":
        ing = forms["ing"] if forms else f"{verb}ing"
        return f"{_conjugate_be(subj, 'present')} {ing}"

    # Present simple
    if subj in subject_groups["first_singular"] or subj in subject_groups["plural_or_second"]:
        return verb
    if forms:
        return forms["third"]
    if verb.endswith(("s", "x", "z", "ch", "sh", "o")):
        return f"{verb}es"
    if verb.endswith("y") and len(verb) > 1 and verb[-2] not in lang.LETTERS["vowels"]:
        return f"{verb[:-1]}ies"
    return f"{verb}s"


def form_sentence(
    subject: str = "I",
    verb: str = "be",
    obj: str | None = None,
    adjective: str | None = None,
    adverb: str | None = None,
    tense: str = "present",
    sentence_type: str = "declarative",
    question_word: str = "what",
) -> str:
    """Construct a grammatically formatted English sentence from language components."""
    subj = subject.strip()
    if subj.lower() == "i":
        subj = "I"
    subj_key = subj.lower()
    base_verb = VERB_FORM_TO_BASE.get(verb.strip().lower(), verb.strip().lower())

    if sentence_type == "linking" and adjective:
        be_form = _conjugate_be(subj_key, tense)
        parts = [subj, be_form, adjective.strip()]
        if adverb:
            parts.insert(2, adverb.strip())
        return _format_sentence(" ".join(parts), PUNCTUATION["declarative"])

    if sentence_type == "negative":
        if base_verb == "be":
            be_form = _conjugate_be(subj_key, tense)
            parts = [subj, be_form, "not"]
        else:
            aux = _get_do_aux(subj_key, tense)
            parts = [subj, aux, "not", base_verb]
        if obj:
            parts.append(obj.strip())
        if adjective:
            parts.append(adjective.strip())
        if adverb:
            parts.append(adverb.strip())
        return _format_sentence(" ".join(parts), PUNCTUATION["negative"])

    if sentence_type == "yes_no_question":
        aux = _get_do_aux(subj_key, tense)
        parts = [aux, subj, base_verb]
        if obj:
            parts.append(obj.strip())
        return _format_sentence(" ".join(parts), PUNCTUATION["yes_no_question"])

    if sentence_type == "wh_question":
        aux = _get_do_aux(subj_key, tense)
        parts = [question_word.strip(), aux, subj, base_verb]
        if obj:
            parts.append(obj.strip())
        return _format_sentence(" ".join(parts), PUNCTUATION["wh_question"])

    if sentence_type == "imperative":
        parts = [base_verb]
        if obj:
            parts.append(obj.strip())
        if adverb:
            parts.append(adverb.strip())
        return _format_sentence(" ".join(parts), PUNCTUATION["imperative"])

    # Default declarative sentence
    conjugated = conjugate_verb(base_verb, subj_key, tense)
    parts = [subj, conjugated]
    if adverb:
        parts.append(adverb.strip())
    if obj:
        parts.append(obj.strip())
    if adjective and not obj:
        parts.append(adjective.strip())
    return _format_sentence(" ".join(parts), PUNCTUATION["declarative"])


def identify_word(word: str) -> list[str]:
    """Identify all known parts of speech / categories for a single English word."""
    w = word.strip().lower()
    categories: list[str] = []

    if not w:
        return categories
    if re.fullmatch(r"-?\d+", w):
        categories.append("number")
    elif w in lang.WORD_TO_NUMBER:
        categories.append("number word")
    if len(w) == 1 and w in lang.LETTERS["alphabet"]:
        kind = "vowel" if w in lang.LETTERS["vowels"] else "consonant"
        categories.append(f"letter ({kind})")
    if w in ALL_PRONOUNS:
        categories.append("pronoun")
    if w in ALL_ARTICLES:
        categories.append("article")
    if w in ALL_PREPOSITIONS:
        categories.append("preposition")
    if w in ALL_CONJUNCTIONS:
        categories.append("conjunction")
    if w in ALL_QUESTION_WORDS:
        categories.append("question word")
    if w in ALL_MODALS:
        categories.append("modal auxiliary verb")
    if w in VERB_FORM_TO_BASE:
        base = VERB_FORM_TO_BASE[w]
        if base == w:
            categories.append("verb")
        else:
            categories.append(f"verb (form of '{base}')")
    if w in ALL_NOUNS:
        categories.append("noun")
    if w in ALL_ADJECTIVES:
        categories.append("adjective")
    if w in ALL_ADVERBS:
        categories.append("adverb")
    if w in ALL_INTERJECTIONS:
        categories.append("interjection")

    return categories


def _handle_sentence_request(normalized: str) -> str | None:
    """Handle explicit requests to construct a sentence."""
    # Pattern: "sentence with i, eat, apple" or "make a sentence with dog"
    match = re.search(
        r"(?:make|form|create|write|build|give me)?\s*(?:a\s+)?sentence(?:\s+with|\s+using|:)\s+(.+)",
        normalized,
    )
    if not match:
        return None

    raw_items = match.group(1).strip()
    if "," in raw_items:
        parts = [item.strip() for item in raw_items.split(",") if item.strip()]
        if len(parts) >= 3:
            return form_sentence(subject=parts[0], verb=parts[1], obj=parts[2])
        if len(parts) == 2:
            return form_sentence(subject=parts[0], verb=parts[1])
        target = parts[0] if parts else raw_items
    else:
        target = raw_items.split()[0]

    word = target.lower()
    if word in VERB_FORM_TO_BASE:
        base = VERB_FORM_TO_BASE[word]
        sentence = form_sentence(subject="I", verb=base, adverb="every day")
    elif word in ALL_ADJECTIVES:
        sentence = form_sentence(
            subject="The day", verb="be", adjective=word, sentence_type="linking"
        )
    elif word in ALL_NOUNS:
        article = choose_article(word)
        sentence = form_sentence(subject="I", verb="see", obj=f"{article} {word}")
    elif re.fullmatch(r"-?\d+", word):
        words = number_to_words(int(word))
        sentence = form_sentence(subject="I", verb="have", obj=f"{words} books")
    else:
        article = choose_article(word)
        sentence = form_sentence(subject="I", verb="like", obj=f"{article} {word}")

    return TEMPLATES["sentence_with_word"].format(word=word, sentence=sentence)


def _handle_category_listing(normalized: str) -> str | None:
    """Handle requests like 'list verbs', 'show nouns', or 'vowels'."""
    if re.search(r"\bvowels?\b", normalized):
        vowels = _join_list_naturally([v.upper() for v in lang.LETTERS["vowels"]])
        return f"The English vowels are {vowels}."
    if re.search(r"\bconsonants?\b", normalized):
        consonants = ", ".join(c.upper() for c in lang.LETTERS["consonants"])
        return f"The 21 English consonants are {consonants}."
    if re.search(r"\balphabet\b|\ball letters\b", normalized):
        letters = ", ".join(lang.LETTERS["uppercase"])
        return f"The English alphabet has 26 letters: {letters}."

    if re.search(r"\b(list|show|give|examples? of)\b", normalized):
        if re.search(r"\badverbs?\b", normalized):
            sample = ", ".join(sorted(ALL_ADVERBS)[:15])
            return f"Here are some common English adverbs ({len(ALL_ADVERBS)} total): {sample}."
        if re.search(r"\bverbs?\b", normalized):
            sample = ", ".join(list(lang.VERBS.keys())[:15])
            return f"Here are some common English verbs ({len(lang.VERBS)} total): {sample}."
        if re.search(r"\bpronouns?\b", normalized):
            unique_pronouns = dict.fromkeys(
                lang.PRONOUNS["subject"] + lang.PRONOUNS["object"]
            )
            sample = ", ".join(unique_pronouns)
            return f"Common English pronouns include: {sample}."
        if re.search(r"\bnouns?\b", normalized):
            sample = ", ".join(sorted(ALL_NOUNS)[:15])
            return f"Here are some common English nouns ({len(ALL_NOUNS)} total): {sample}."
        if re.search(r"\badjectives?\b", normalized):
            sample = ", ".join(sorted(ALL_ADJECTIVES)[:15])
            return (
                f"Here are some common English adjectives ({len(ALL_ADJECTIVES)} total): "
                f"{sample}."
            )
        if re.search(r"\bprepositions?\b", normalized):
            sample = ", ".join(lang.PREPOSITIONS[:15])
            return f"Common English prepositions include: {sample}."
        if re.search(r"\bconjunctions?\b", normalized):
            sample = ", ".join(lang.CONJUNCTIONS["coordinating"])
            return f"The coordinating conjunctions in English are: {sample}."
        if re.search(r"\bnumbers?\b", normalized):
            sample = ", ".join(
                f"{n} ({w})" for n, w in list(lang.NUMBERS["units"].items())[:11]
            )
            return f"Basic English numbers include: {sample}."
    return None


def _handle_dictionary_query(normalized: str) -> str | None:
    """Handle spelling, number conversion, plural, verb-form, and word-type queries."""
    # Spelling request
    spell_match = re.fullmatch(r"(?:spell|how do you spell)\s+([a-z]+)", normalized)
    if spell_match:
        word = spell_match.group(1)
        letters = "-".join(word.upper())
        return TEMPLATES["spelling_response"].format(
            word=f"'{word}'", letters=letters, count=len(word)
        )

    # Plural request
    plural_match = re.fullmatch(
        r"(?:what is the\s+)?plural(?:\s+of|\s+form of)?\s+([a-z]+)", normalized
    )
    if plural_match:
        noun = plural_match.group(1)
        return TEMPLATES["plural_response"].format(
            singular=f"'{noun}'", plural=f"'{pluralize_noun(noun)}'"
        )

    # Verb forms request
    verb_match = re.fullmatch(
        r"(?:verb forms?|conjugate|forms)(?:\s+of|\s+for)?\s+([a-z]+)", normalized
    )
    if verb_match:
        word = verb_match.group(1)
        base = VERB_FORM_TO_BASE.get(word)
        if base and base in lang.VERBS:
            forms = lang.VERBS[base]
            return TEMPLATES["verb_forms_response"].format(base=base, **forms)
        return f"I do not have full verb forms listed for '{word}' yet."

    # Number conversion request (or bare number)
    num_match = re.fullmatch(
        r"(?:(?:what is|write|convert|say|number)\s+)?(-?\d+)(?:\s+in words)?",
        normalized,
    )
    if num_match:
        number = int(num_match.group(1))
        return TEMPLATES["number_response"].format(
            number=number, words=number_to_words(number)
        )

    # Word-to-number lookup (single word)
    if normalized in lang.WORD_TO_NUMBER:
        value = lang.WORD_TO_NUMBER[normalized]
        return f"The English number word '{normalized}' represents the number {value}."

    # Word identification query
    what_is_match = re.fullmatch(
        r"(?:what is|define|identify|part of speech of|tell me about)\s+(?:the word\s+)?([a-z]+)",
        normalized,
    )
    if what_is_match:
        word = what_is_match.group(1)
        categories = identify_word(word)
        if categories:
            formatted = [f"{choose_article(c)} {c}" for c in categories]
            return TEMPLATES["word_info"].format(
                word=word, parts_of_speech=_join_list_naturally(formatted)
            )
        return TEMPLATES["word_not_found"].format(word=word)

    # Yes/no part-of-speech check: "is cat a noun"
    check_match = re.fullmatch(
        r"is\s+([a-z]+)\s+(?:a|an)\s+(verb|noun|adjective|adverb|pronoun|preposition|conjunction|article|interjection)",
        normalized,
    )
    if check_match:
        word, target_pos = check_match.group(1), check_match.group(2)
        categories = identify_word(word)
        if any(target_pos in cat for cat in categories):
            return f"Yes, '{word}' can be used as {choose_article(target_pos)} {target_pos}."
        if categories:
            formatted = [f"{choose_article(c)} {c}" for c in categories]
            return (
                f"No, '{word}' is recorded as {_join_list_naturally(formatted)}, "
                f"not {choose_article(target_pos)} {target_pos}."
            )
        return TEMPLATES["word_not_found"].format(word=word)

    return None


def _handle_conversation(normalized: str, raw_input: str) -> str | None:
    """Handle common English conversational inputs using LanguageDictionary patterns."""
    convo = lang.CONVERSATION_DATA

    # Time-specific greetings
    for period in ("morning", "afternoon", "evening"):
        if normalized == f"good {period}" or normalized.startswith(f"good {period} "):
            return TEMPLATES["greeting_time"].format(time_of_day=period)

    # General greetings
    if normalized in convo["greeting_inputs"] or any(
        normalized.startswith(f"{g} ") for g in ("hello", "hi", "hey", "howdy")
    ):
        return TEMPLATES["greeting"].format(followup="How can I help you today?")

    # Wellbeing questions
    if any(phrase in normalized for phrase in convo["how_are_you_inputs"]):
        return TEMPLATES["wellbeing_reply"]

    # Farewells
    if normalized in convo["farewell_inputs"]:
        return TEMPLATES["farewell"]

    # Gratitude
    if any(phrase in normalized for phrase in convo["thanks_inputs"]):
        return TEMPLATES["thanks_reply"]

    # Apologies
    if any(phrase in normalized for phrase in convo["apology_inputs"]):
        return TEMPLATES["apology_reply"]

    # Identity
    if any(phrase in normalized for phrase in convo["identity_inputs"]):
        return TEMPLATES["identity"]

    # Help / capabilities
    if any(phrase in normalized for phrase in convo["help_inputs"]):
        return TEMPLATES["help"]

    # Affirmations / negations
    if normalized in convo["affirmation_inputs"]:
        return TEMPLATES["affirmation_reply"]
    if normalized in convo["negation_inputs"]:
        return TEMPLATES["negation_reply"]

    # User introduction: "my name is Alex" or "call me Alex"
    intro_match = re.fullmatch(r"(?:my name is|call me)\s+([a-z][a-z\s'-]{0,30})", normalized)
    if intro_match:
        name = " ".join(part.capitalize() for part in intro_match.group(1).split())
        return TEMPLATES["introduction"].format(name=name)

    # Simple personal statements built with sentence formation
    feel_match = re.fullmatch(r"i (?:am|feel)\s+(?:very\s+|really\s+)?([a-z]+)", normalized)
    if feel_match:
        word = feel_match.group(1)
        if word in lang.ADJECTIVES["emotion"]:
            if word in ("sad", "tired", "worried", "nervous", "angry", "afraid", "bored"):
                return f"I am sorry to hear that you feel {word}. I hope things get better soon."
            return f"That is wonderful! I am glad you feel {word}."
        if word in lang.ADJECTIVES["quality"] or word in ALL_ADJECTIVES:
            return f"Thank you for sharing that you are {word}."

    like_match = re.fullmatch(r"i\s+(like|love|enjoy|want|need)\s+(.+)", normalized)
    if like_match:
        verb, item = like_match.group(1), like_match.group(2).strip()
        if verb in ("like", "love", "enjoy"):
            return f"It sounds great that you {verb} {item}!"
        return f"I understand that you {verb} {item}. How can I help with that?"

    # Single word lookup when user just types one English word
    if re.fullmatch(r"[a-z]+", normalized):
        categories = identify_word(normalized)
        if categories:
            formatted = [f"{choose_article(c)} {c}" for c in categories]
            return TEMPLATES["word_info"].format(
                word=normalized, parts_of_speech=_join_list_naturally(formatted)
            )

    # If the user asked a question we could not specifically match
    if raw_input.strip().endswith("?") or normalized.split()[0] in ALL_QUESTION_WORDS:
        return (
            "That is a good question, but I only understand basic English dictionary queries "
            "and simple conversations right now."
        )

    return None


def _parse_number(raw: str) -> int | float:
    """Convert a numeric string into an int when possible, otherwise a float."""
    value = float(raw)
    return int(value) if value.is_integer() and "." not in raw else value


def _format_binary_math(op_name: str, a: int | float, b: int | float) -> str:
    """Execute a binary operation via ArithmeticsDictionary and format the reply."""
    info = maths.OPERATIONS[op_name]
    try:
        result = maths.perform_operation(op_name, a, b)
    except (ZeroDivisionError, ValueError) as exc:
        return str(exc)

    a_str = maths.format_number(a)
    b_str = maths.format_number(b)
    res_str = maths.format_number(result)
    if op_name == "percentage":
        return MATH_TEMPLATES["percentage_result"].format(a=a_str, b=b_str, result=res_str)
    return MATH_TEMPLATES["binary_result"].format(
        a=a_str, symbol=info["symbol"], b=b_str, result=res_str
    )


def _format_unary_math(op_name: str, a: int | float) -> str:
    """Execute a unary operation via ArithmeticsDictionary and format the reply."""
    try:
        result = maths.perform_operation(op_name, a)
    except (ZeroDivisionError, ValueError) as exc:
        return str(exc)

    display_name = op_name.replace("_", " ")
    return MATH_TEMPLATES["unary_result"].format(
        display_name=display_name,
        a=maths.format_number(a),
        result=maths.format_number(result),
    )


def _handle_arithmetic_request(normalized: str, raw_input: str) -> str | None:
    """Handle arithmetic calculations and operation explanations via ArithmeticsDictionary."""
    raw = raw_input.strip()
    lowered = raw.lower()
    stripped_query = re.sub(
        r"^(?:what is|what's|calculate|compute|solve|evaluate|find)\s+",
        "",
        lowered,
    ).strip()
    stripped_query = re.sub(r"[?.\s]+$", "", stripped_query)

    # 1. Listing / general arithmetic info queries
    if re.search(
        r"\b(?:arithmetic|math|maths)\s+operations?\b|\blist\s+operations?\b", normalized
    ):
        items = [
            f"{name.replace('_', ' ')} ({details['symbol']})"
            for name, details in maths.OPERATIONS.items()
        ]
        return f"I support these arithmetic operations: {', '.join(items)}."

    if re.search(r"\b(?:order of operations|bodmas|pemdas)\b", normalized):
        steps = "; ".join(
            f"{idx}. {step}"
            for idx, step in enumerate(maths.ORDER_OF_OPERATIONS["steps"], start=1)
        )
        return (
            f"The order of operations ({maths.ORDER_OF_OPERATIONS['name']}) is: {steps}."
        )

    if re.search(r"\b(?:arithmetic|math|maths)\s+properties\b", normalized):
        props = "; ".join(
            f"{name.replace('_', ' ').capitalize()}: {desc}"
            for name, desc in maths.PROPERTIES.items()
        )
        return f"Key arithmetic properties include: {props}"

    # 2. Operation explanation queries: "what is addition", "explain modulo"
    info_match = re.fullmatch(
        r"(?:what is|explain|define|tell me about)\s+([a-z\s]+)", normalized
    )
    if info_match:
        topic = info_match.group(1).strip()
        op_info = maths.get_operation_info(topic)
        if op_info:
            return MATH_TEMPLATES["operation_info"].format(
                title=op_info["name"].replace("_", " ").capitalize(),
                symbol=op_info["symbol"],
                description=op_info["description"],
                formula=op_info["formula"],
                example=op_info["example"],
                edge_cases=op_info["edge_cases"],
            )

    # 3. Direct unary symbol / phrase operations
    abs_match = re.fullmatch(
        rf"(?:abs|absolute(?:\s+value)?)(?:\s+of)?\s*\(?\s*({_NUM_PATTERN})\s*\)?|\|\s*({_NUM_PATTERN})\s*\|",
        stripped_query,
    )
    if abs_match:
        val = abs_match.group(1) or abs_match.group(2)
        return _format_unary_math("absolute_value", _parse_number(val))

    sqrt_match = re.fullmatch(
        rf"(?:sqrt|square\s+root|√)(?:\s+of)?\s*\(?\s*({_NUM_PATTERN})\s*\)?",
        stripped_query,
    )
    if sqrt_match:
        return _format_unary_math("square_root", _parse_number(sqrt_match.group(1)))

    cbrt_match = re.fullmatch(
        rf"(?:cbrt|cube\s+root|∛)(?:\s+of)?\s*\(?\s*({_NUM_PATTERN})\s*\)?",
        stripped_query,
    )
    if cbrt_match:
        return _format_unary_math("cube_root", _parse_number(cbrt_match.group(1)))

    fact_match = re.fullmatch(
        rf"(?:factorial(?:\s+of)?\s*\(?\s*({_NUM_PATTERN})\s*\)?|({_NUM_PATTERN})\s*!)",
        stripped_query,
    )
    if fact_match:
        val = fact_match.group(1) or fact_match.group(2)
        return _format_unary_math("factorial", _parse_number(val))

    # 4. Percentage: "20% of 150", "20 percent of 150"
    pct_match = re.fullmatch(
        rf"({_NUM_PATTERN})\s*(?:%|percent(?:age)?)\s+of\s+({_NUM_PATTERN})",
        stripped_query,
    )
    if pct_match:
        return _format_binary_math(
            "percentage",
            _parse_number(pct_match.group(1)),
            _parse_number(pct_match.group(2)),
        )

    # 5. Shorthand powers: "5 squared", "3 cubed", "2 to the power of 8"
    sq_match = re.fullmatch(rf"({_NUM_PATTERN})\s+squared", stripped_query)
    if sq_match:
        return _format_binary_math("exponentiation", _parse_number(sq_match.group(1)), 2)

    cube_match = re.fullmatch(rf"({_NUM_PATTERN})\s+cubed", stripped_query)
    if cube_match:
        return _format_binary_math("exponentiation", _parse_number(cube_match.group(1)), 3)

    # 6. Natural-language binary operations
    nl_patterns = (
        (
            rf"(?:add|sum(?:\s+of)?)\s+({_NUM_PATTERN})\s+(?:and|to|with)\s+({_NUM_PATTERN})",
            "addition",
            False,
        ),
        (rf"({_NUM_PATTERN})\s+(?:plus|added\s+to)\s+({_NUM_PATTERN})", "addition", False),
        (rf"subtract\s+({_NUM_PATTERN})\s+from\s+({_NUM_PATTERN})", "subtraction", True),
        (
            rf"(?:difference(?:\s+(?:between|of))?)\s+({_NUM_PATTERN})\s+and\s+({_NUM_PATTERN})",
            "subtraction",
            False,
        ),
        (rf"({_NUM_PATTERN})\s+minus\s+({_NUM_PATTERN})", "subtraction", False),
        (
            rf"(?:multiply|product(?:\s+of)?)\s+({_NUM_PATTERN})\s+(?:and|by)\s+({_NUM_PATTERN})",
            "multiplication",
            False,
        ),
        (
            rf"({_NUM_PATTERN})\s+(?:times|multiplied\s+by)\s+({_NUM_PATTERN})",
            "multiplication",
            False,
        ),
        (
            rf"(?:floor|integer)\s+divide\s+({_NUM_PATTERN})\s+by\s+({_NUM_PATTERN})",
            "floor_division",
            False,
        ),
        (
            rf"(?:divide|quotient(?:\s+of)?)\s+({_NUM_PATTERN})\s+(?:by|and)\s+({_NUM_PATTERN})",
            "division",
            False,
        ),
        (rf"({_NUM_PATTERN})\s+divided\s+by\s+({_NUM_PATTERN})", "division", False),
        (
            rf"(?:mod|modulo|modulus|remainder)(?:\s+of)?\s+({_NUM_PATTERN})\s+(?:and|by|divided\s+by)\s+({_NUM_PATTERN})",
            "modulo",
            False,
        ),
        (
            rf"({_NUM_PATTERN})\s+(?:mod|modulo|modulus)\s+({_NUM_PATTERN})",
            "modulo",
            False,
        ),
        (
            rf"({_NUM_PATTERN})\s+(?:to\s+the\s+power\s+of|raised\s+to(?:\s+the\s+power\s+of)?|power)\s+({_NUM_PATTERN})",
            "exponentiation",
            False,
        ),
        (
            rf"power(?:\s+of)?\s+({_NUM_PATTERN})\s+and\s+({_NUM_PATTERN})",
            "exponentiation",
            False,
        ),
    )
    for pattern, op_name, swap in nl_patterns:
        match = re.fullmatch(pattern, stripped_query)
        if match:
            first = _parse_number(match.group(1))
            second = _parse_number(match.group(2))
            if swap:
                first, second = second, first
            return _format_binary_math(op_name, first, second)

    # 7. Raw arithmetic expression (requires at least one operator between/after values)
    expr_candidate = re.sub(r"\s+", " ", stripped_query).strip()
    if re.fullmatch(r"[\d\s+\-*/×÷\u2212%^().]+", expr_candidate):
        has_binary_op = bool(
            re.search(
                r"(?:\d|\))\s*(?://|\*\*|[+\-*/×÷\u2212%^])\s*(?:[-+(]|\d)",
                expr_candidate,
            )
        )
        if has_binary_op:
            try:
                result = maths.evaluate_expression(expr_candidate)
            except (ZeroDivisionError, ValueError) as exc:
                return str(exc)
            return MATH_TEMPLATES["expression_result"].format(
                expression=expr_candidate, result=maths.format_number(result)
            )

    return None


def _extract_travel_mode(text: str) -> tuple[str, str]:
    """Extract an optional leading or trailing travel mode from a location query."""
    mode = "driving"
    cleaned = text.strip()

    leading = re.match(
        r"^(driving|drive|walking|walk|cycling|cycle|bike|bicycle|car)\s+",
        cleaned,
        flags=re.IGNORECASE,
    )
    if leading:
        mode = leading.group(1).lower()
        cleaned = cleaned[leading.end():].strip()

    trailing = re.search(
        r"\s+(?:by\s+(?:car|drive|driving|walk|walking|foot|bike|bicycle|cycle|cycling)|on\s+foot)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if trailing:
        mode_word = re.search(
            r"(car|drive|driving|walk|walking|foot|bike|bicycle|cycle|cycling)",
            trailing.group(0),
            flags=re.IGNORECASE,
        )
        if mode_word:
            mode = mode_word.group(1).lower()
        cleaned = cleaned[: trailing.start()].strip()

    return cleaned, mode


def _handle_location_request(raw_input: str) -> str | None:
    """Handle distance, best route, directions, and coordinate queries via OpenStreetMap."""
    cleaned = raw_input.strip().rstrip("?!.").strip()
    if not cleaned:
        return None

    # Strip polite leading phrases before checking travel mode
    cleaned = re.sub(
        r"^(?:please\s+|can you\s+|could you\s+|tell me\s+|show me\s+|give me\s+|what is\s+|what's\s+)?(?:the\s+)?",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()
    cleaned, mode = _extract_travel_mode(cleaned)

    # 1. Directions: "directions from A to B", "how to go from A to B", "navigate from A to B"
    dir_patterns = (
        r"^(?:turn[- ]by[- ]turn\s+)?directions?\s+from\s+(.+?)\s+to\s+(.+)$",
        r"^(?:how\s+(?:to|do\s+i|can\s+i)\s+(?:go|get|travel|drive|walk|cycle)\s+)?from\s+(.+?)\s+to\s+(.+)$",
        r"^(?:navigate|guide\s+me)\s+from\s+(.+?)\s+to\s+(.+)$",
        r"^directions?\s+between\s+(.+?)\s+and\s+(.+)$",
    )
    for pattern in dir_patterns:
        match = re.fullmatch(pattern, cleaned, flags=re.IGNORECASE)
        if match:
            origin, destination = match.group(1).strip(), match.group(2).strip()
            return locations.get_directions_response(origin, destination, mode=mode)

    # 2. Best route: "best route from A to B", "fastest route between A and B", "route from A to B"
    route_patterns = (
        r"^(?:best|fastest|shortest|optimal|recommended)?\s*routes?\s+from\s+(.+?)\s+to\s+(.+)$",
        r"^(?:best|fastest|shortest|optimal|recommended)?\s*routes?\s+between\s+(.+?)\s+and\s+(.+)$",
    )
    for pattern in route_patterns:
        match = re.fullmatch(pattern, cleaned, flags=re.IGNORECASE)
        if match:
            origin, destination = match.group(1).strip(), match.group(2).strip()
            return locations.get_best_route_response(origin, destination, mode=mode)

    # 3. Distance: "distance from A to B", "distance between A and B", "how far is B from A"
    dist_from_to = re.fullmatch(
        r"^(?:road\s+|driving\s+|walking\s+|cycling\s+)?distance\s+from\s+(.+?)\s+to\s+(.+)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if dist_from_to:
        origin, destination = dist_from_to.group(1).strip(), dist_from_to.group(2).strip()
        return locations.get_distance_response(origin, destination, mode=mode)

    dist_between = re.fullmatch(
        r"^(?:road\s+|driving\s+|walking\s+|cycling\s+)?distance\s+between\s+(.+?)\s+and\s+(.+)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if dist_between:
        origin, destination = dist_between.group(1).strip(), dist_between.group(2).strip()
        return locations.get_distance_response(origin, destination, mode=mode)

    how_far_from = re.fullmatch(
        r"^how\s+far\s+is\s+(.+?)\s+from\s+(.+)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if how_far_from:
        destination, origin = how_far_from.group(1).strip(), how_far_from.group(2).strip()
        return locations.get_distance_response(origin, destination, mode=mode)

    how_far_to = re.fullmatch(
        r"^how\s+far\s+is\s+(.+?)\s+to\s+(.+)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if how_far_to:
        origin, destination = how_far_to.group(1).strip(), how_far_to.group(2).strip()
        return locations.get_distance_response(origin, destination, mode=mode)

    # 4. Coordinates / location lookup: "coordinates of Paris", "where is Eiffel Tower"
    coord_match = re.fullmatch(
        r"^(?:coordinates?|location|lat(?:itude)?\s+and\s+lon(?:gitude)?)\s+(?:of|for)\s+(.+)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if coord_match:
        return locations.get_location_coordinates_response(coord_match.group(1).strip())

    where_match = re.fullmatch(r"^where\s+is\s+(.+)$", cleaned, flags=re.IGNORECASE)
    if where_match:
        return locations.get_location_coordinates_response(where_match.group(1).strip())

    return None


_SELF_LOCATION_PHRASES = {
    "me", "here", "my location", "current location", "my current location",
    "this location", "my city", "this city", "my area", "this area",
    "my place", "ip location", "my ip", "network location",
}


def _handle_weather_request(raw_input: str, client_ip: str | None = None) -> str | None:
    """Handle present and future weather queries using WeatherData."""
    cleaned = raw_input.strip().rstrip("?!.").strip()
    if not cleaned:
        return None
    lowered = cleaned.lower()

    # Keep dictionary/sentence queries untouched (e.g. "what is weather", "define rain")
    if re.fullmatch(
        r"(?:define|spell|plural\s+of|what\s+is|identify|part\s+of\s+speech\s+of|make\s+a\s+sentence\s+with|sentence\s+with)\s+(?:weather|temperature|forecast|humidity|rain|climate)",
        lowered,
    ) or re.fullmatch(
        r"is\s+(?:weather|temperature|forecast|humidity|rain|climate)\s+(?:a|an)\s+[a-z]+",
        lowered,
    ):
        return None

    has_weather_intent = bool(
        re.search(
            r"\b(?:weather|forecast|temperature|temp|humidity|will\s+it\s+rain|is\s+it\s+raining|going\s+to\s+rain|rain\s+(?:today|tomorrow|in|at|for))\b",
            lowered,
        )
    )
    if not has_weather_intent:
        return None

    # Determine timeframe and number of forecast days
    timeframe = "current"
    days = 5
    days_match = re.search(r"\b(?:next\s+)?(\d{1,2})[- ]?days?\b", lowered)
    if re.search(r"\btomorrow(?:'s)?\b", lowered):
        timeframe = "tomorrow"
        days = 2
    elif days_match:
        timeframe = "forecast"
        days = max(1, min(int(days_match.group(1)), 7))
    elif re.search(r"\b(?:this\s+week|next\s+week|weekly|week)\b", lowered):
        timeframe = "forecast"
        days = 7
    elif re.search(r"\b(?:forecast|future|upcoming|next\s+few\s+days)\b", lowered):
        timeframe = "forecast"
        days = 5
    elif re.search(r"\btoday(?:'s)?\b", lowered):
        timeframe = "today"
        days = 1

    # Extract optional location name after in/at/for/of/near
    place_name: str | None = None
    strip_trailing_time = (
        r"\s+(?:(?:for|on|in)\s+)?(?:right\s+now|currently|now|today(?:'s)?|tomorrow(?:'s)?|"
        r"this\s+week|next\s+week|weekly|(?:the\s+)?next\s+\d{1,2}\s+days?|"
        r"(?:the\s+)?next\s+few\s+days?|forecast)$"
    )
    candidate_text = re.sub(strip_trailing_time, "", cleaned, flags=re.IGNORECASE).strip()
    candidate_text = re.sub(strip_trailing_time, "", candidate_text, flags=re.IGNORECASE).strip()

    loc_match = re.search(
        r"\b(?:in|at|for|of|near)\s+([A-Za-z][A-Za-z0-9\s,.'-]{1,60})$",
        candidate_text,
        flags=re.IGNORECASE,
    )
    if loc_match:
        extracted = loc_match.group(1).strip(" ,.-")
        # Strip leftover leading articles/time words like "the next 3 days in ..."
        extracted = re.sub(
            r"^(?:the\s+)?(?:next\s+\d{1,2}\s+days?|next\s+few\s+days?|this\s+week|week|today|tomorrow|future)\s*(?:in|at|for)?\s*",
            "",
            extracted,
            flags=re.IGNORECASE,
        ).strip()
        if extracted and extracted.lower() not in _SELF_LOCATION_PHRASES:
            place_name = extracted

    return weather.get_weather_response(
        place_name=place_name,
        timeframe=timeframe,
        days=days,
        client_ip=client_ip,
    )


def _handle_tourism_request(raw_input: str, client_ip: str | None = None) -> str | None:
    """Handle tourism queries (attractions, hotels, restaurants, routes) via Overpass API."""
    cleaned = raw_input.strip().rstrip("?!.").strip()
    if not cleaned:
        return None
    lowered = cleaned.lower()

    # Keep dictionary/sentence queries untouched
    if re.fullmatch(
        r"(?:define|spell|plural\s+of|what\s+is|identify|part\s+of\s+speech\s+of|make\s+a\s+sentence\s+with|sentence\s+with)\s+(?:tourism|tourist|hotel|hotels|restaurant|restaurants|attraction|attractions|museum|cafe)",
        lowered,
    ) or re.fullmatch(
        r"is\s+(?:tourism|tourist|hotel|restaurant|attraction|museum|cafe)\s+(?:a|an)\s+[a-z]+",
        lowered,
    ):
        return None

    # Leave point-to-point "route from A to B" / "route between A and B" to LocationMapping
    if re.search(r"\b(?:from\s+.+?\s+to|between\s+.+?\s+and)\b", lowered):
        return None

    category: str | None = None
    if re.search(
        r"\b(?:hotels?|resorts?|hostels?|guest\s*houses?|motels?|stays?|accommodation|where\s+to\s+stay)\b",
        lowered,
    ):
        category = "hotels"
    elif re.search(
        r"\b(?:restaurants?|cafes?|eateries|food\s+places?|dining|where\s+to\s+eat|best\s+food)\b",
        lowered,
    ):
        category = "restaurants"
    elif re.search(
        r"\b(?:tourist\s+routes?|hiking\s+routes?|walking\s+routes?|cycling\s+routes?|bike\s+routes?|scenic\s+routes?|trails?)\b",
        lowered,
    ):
        category = "routes"
    elif re.search(
        r"\b(?:attractions?|places\s+to\s+visit|tourist\s+places?|tourist\s+spots?|sightseeing|what\s+to\s+see|things\s+to\s+do|museums?|monuments?|landmarks?)\b",
        lowered,
    ):
        category = "attractions"
    elif re.search(
        r"\b(?:tourism|tourist\s+guide|tourist\s+info|tourist\s+data|travel\s+guide|trip\s+to|visit)\b",
        lowered,
    ):
        category = "overview"

    if not category:
        return None

    # Extract optional location after in/at/for/of/near/around/to
    place_name: str | None = None
    loc_match = re.search(
        r"\b(?:in|at|for|of|near|around|to)\s+([A-Za-z][A-Za-z0-9\s,.'-]{1,60})$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if loc_match:
        extracted = loc_match.group(1).strip(" ,.-")
        if extracted.lower() not in _SELF_LOCATION_PHRASES:
            place_name = extracted

    if category == "overview":
        return tourist.get_tourism_overview_response(
            place_name=place_name,
            client_ip=client_ip,
        )
    return tourist.get_tourist_category_response(
        category=category,
        place_name=place_name,
        client_ip=client_ip,
    )


def _handle_news_request(raw_input: str, client_ip: str | None = None) -> str | None:
    """Handle general, political, sports, and finance news via FreeNewsApi.io."""
    cleaned = raw_input.strip().rstrip("?!.").strip()
    if not cleaned:
        return None
    lowered = cleaned.lower()

    # Keep dictionary/sentence queries untouched
    if re.fullmatch(
        r"(?:define|spell|plural\s+of|what\s+is|identify|part\s+of\s+speech\s+of|make\s+a\s+sentence\s+with|sentence\s+with)\s+(?:news|politics|political|election|elections|sports?|cricket|football|soccer|tennis|basketball|finance|financial|business|economy|stocks?|market)",
        lowered,
    ) or re.fullmatch(
        r"is\s+(?:news|politics|political|election|sport|sports|cricket|football|tennis|finance|business|economy)\s+(?:a|an)\s+[a-z]+",
        lowered,
    ):
        return None

    has_news_intent = bool(
        re.search(r"\b(?:news|headlines?|updates?|scores?)\b", lowered)
    )
    has_political_intent = bool(
        re.search(
            r"\b(?:politic(?:s|al)?|elections?|government|parliament|senate|congress)\b",
            lowered,
        )
    )
    has_sports_intent = bool(
        re.search(
            r"\b(?:sports?|cricket|football|soccer|tennis|basketball|hockey|olympics?|ipl|fifa|nba|f1|formula\s*1|badminton|golf|baseball)\b",
            lowered,
        )
    )
    has_finance_intent = bool(
        re.search(
            r"\b(?:financ(?:e|ial)|business|economy|economic|stocks?|share\s*market|stock\s*market|crypto|bitcoin|banking|markets?)\b",
            lowered,
        )
    )

    if not has_news_intent:
        return None

    # Extract optional country/region ("in India", "from US", "in Mumbai") and optional topic keyword
    country: str | None = None
    country_match = re.search(
        r"\b(?:in|from|for|of)\s+([A-Za-z][A-Za-z\s.-]{1,35})$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if country_match:
        candidate = country_match.group(1).strip(" .,-")
        non_region_phrases = _SELF_LOCATION_PHRASES | {
            "today", "tomorrow", "yesterday", "now", "the world", "world",
            "the day", "day", "the week", "week",
        }
        if candidate.lower() not in non_region_phrases:
            country = candidate

    keyword: str | None = None
    about_match = re.search(
        r"\b(?:about|on|regarding)\s+([A-Za-z0-9\s-]{2,40}?)(?:\s+(?:in|from|for|of)\s+[A-Za-z\s]{2,30})?$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if about_match:
        kw_candidate = about_match.group(1).strip()
        if kw_candidate.lower() not in (
            "politics", "political", "sports", "sport", "finance", "financial",
            "general", "world", "latest", "news",
        ):
            keyword = kw_candidate

    if has_finance_intent and not has_political_intent and not has_sports_intent:
        return finance_news.get_finance_news_response(
            country=country, keyword=keyword, client_ip=client_ip
        )

    if has_sports_intent and not has_political_intent:
        # If user wrote e.g. "cricket news in India" without "about", filter title by the sport name
        if keyword is None:
            sport_kw_match = re.search(
                r"\b(cricket|football|soccer|tennis|basketball|hockey|olympics|ipl|fifa|nba|badminton|golf|baseball)\b",
                lowered,
            )
            if sport_kw_match:
                keyword = sport_kw_match.group(1)
        return sports_news.get_sports_news_response(
            country=country, keyword=keyword, client_ip=client_ip
        )

    if has_political_intent:
        return news.get_political_news_response(
            country=country, keyword=keyword, client_ip=client_ip
        )

    return general_news.get_general_news_response(
        country=country, keyword=keyword, client_ip=client_ip
    )


def getResponse(user_input: str, client_ip: str | None = None) -> str:
    """Process user input using Language, Arithmetics, Location, Weather, Tourist, and News dictionaries."""
    if not isinstance(user_input, str) or not user_input.strip():
        return TEMPLATES["empty_input"]

    normalized = _normalize_text(user_input)
    if not normalized:
        # Allow symbol-only math queries such as "√9" or "|-5|"
        math_response = _handle_arithmetic_request("", user_input)
        if math_response:
            return math_response
        return TEMPLATES["empty_input"]

    for handler in (
        lambda: _handle_arithmetic_request(normalized, user_input),
        lambda: _handle_news_request(user_input, client_ip=client_ip),
        lambda: _handle_weather_request(user_input, client_ip=client_ip),
        lambda: _handle_tourism_request(user_input, client_ip=client_ip),
        lambda: _handle_location_request(user_input),
        lambda: _handle_sentence_request(normalized),
        lambda: _handle_category_listing(normalized),
        lambda: _handle_dictionary_query(normalized),
        lambda: _handle_conversation(normalized, user_input),
    ):
        response = handler()
        if response:
            return response

    return TEMPLATES["fallback"]


if __name__ == "__main__":
    print(getResponse("hello"))
