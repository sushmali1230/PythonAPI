"""Comprehensive English language dictionary data for communication and sentence formation."""

LETTERS = {
    "alphabet": list("abcdefghijklmnopqrstuvwxyz"),
    "uppercase": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    "vowels": ["a", "e", "i", "o", "u"],
    "consonants": [
        "b", "c", "d", "f", "g", "h", "j", "k", "l", "m",
        "n", "p", "q", "r", "s", "t", "v", "w", "x", "y", "z",
    ],
    "semi_vowels": ["y", "w"],
}

NUMBERS = {
    "units": {
        0: "zero",
        1: "one",
        2: "two",
        3: "three",
        4: "four",
        5: "five",
        6: "six",
        7: "seven",
        8: "eight",
        9: "nine",
        10: "ten",
        11: "eleven",
        12: "twelve",
        13: "thirteen",
        14: "fourteen",
        15: "fifteen",
        16: "sixteen",
        17: "seventeen",
        18: "eighteen",
        19: "nineteen",
    },
    "tens": {
        20: "twenty",
        30: "thirty",
        40: "forty",
        50: "fifty",
        60: "sixty",
        70: "seventy",
        80: "eighty",
        90: "ninety",
    },
    "scales": {
        100: "hundred",
        1_000: "thousand",
        1_000_000: "million",
        1_000_000_000: "billion",
        1_000_000_000_000: "trillion",
    },
    "ordinals": {
        1: "first",
        2: "second",
        3: "third",
        4: "fourth",
        5: "fifth",
        6: "sixth",
        7: "seventh",
        8: "eighth",
        9: "ninth",
        10: "tenth",
        11: "eleventh",
        12: "twelfth",
        13: "thirteenth",
        14: "fourteenth",
        15: "fifteenth",
        16: "sixteenth",
        17: "seventeenth",
        18: "eighteenth",
        19: "nineteenth",
        20: "twentieth",
        30: "thirtieth",
        40: "fortieth",
        50: "fiftieth",
        60: "sixtieth",
        70: "seventieth",
        80: "eightieth",
        90: "ninetieth",
        100: "hundredth",
        1_000: "thousandth",
        1_000_000: "millionth",
    },
}

# Reverse lookup for common number words (e.g., "twenty" -> 20)
WORD_TO_NUMBER = {
    **{word: num for num, word in NUMBERS["units"].items()},
    **{word: num for num, word in NUMBERS["tens"].items()},
    **{word: num for num, word in NUMBERS["scales"].items()},
}

PRONOUNS = {
    "subject": ["i", "you", "he", "she", "it", "we", "they"],
    "object": ["me", "you", "him", "her", "it", "us", "them"],
    "possessive_determiner": ["my", "your", "his", "her", "its", "our", "their"],
    "possessive_pronoun": ["mine", "yours", "his", "hers", "its", "ours", "theirs"],
    "reflexive": [
        "myself", "yourself", "himself", "herself",
        "itself", "ourselves", "yourselves", "themselves",
    ],
    "demonstrative": ["this", "that", "these", "those"],
    "indefinite": [
        "someone", "anyone", "everyone", "no one",
        "something", "anything", "everything", "nothing",
        "somebody", "anybody", "everybody", "nobody",
        "each", "all", "both", "many", "few", "several", "some", "any", "none",
    ],
    "relative": ["who", "whom", "whose", "which", "that"],
}

ARTICLES = {
    "definite": ["the"],
    "indefinite": ["a", "an"],
    "vowel_sound_exceptions": {
        "use_a": ["university", "uniform", "unicorn", "unit", "european", "one"],
        "use_an": ["hour", "honest", "honor", "heir"],
    },
}

PREPOSITIONS = [
    "about", "above", "across", "after", "against", "along", "among", "around",
    "at", "before", "behind", "below", "beneath", "beside", "between", "beyond",
    "by", "down", "during", "except", "for", "from", "in", "inside", "into",
    "like", "near", "of", "off", "on", "onto", "out", "outside", "over", "past",
    "since", "through", "throughout", "to", "toward", "towards", "under",
    "until", "up", "upon", "with", "within", "without",
]

CONJUNCTIONS = {
    "coordinating": ["for", "and", "nor", "but", "or", "yet", "so"],
    "subordinating": [
        "after", "although", "as", "because", "before", "even if", "if",
        "in order that", "once", "provided", "since", "so that", "than",
        "that", "though", "unless", "until", "when", "whenever", "where",
        "whereas", "wherever", "while",
    ],
    "correlative": [
        ("both", "and"),
        ("either", "or"),
        ("neither", "nor"),
        ("not only", "but also"),
        ("whether", "or"),
    ],
}

QUESTION_WORDS = {
    "who": "person",
    "whom": "person (object)",
    "whose": "possession",
    "what": "thing or information",
    "which": "choice",
    "when": "time",
    "where": "place",
    "why": "reason",
    "how": "manner, condition, or amount",
}

AUXILIARY_VERBS = {
    "be": {
        "present": {"i": "am", "you": "are", "we": "are", "they": "are", "he": "is", "she": "is", "it": "is"},
        "past": {"i": "was", "you": "were", "we": "were", "they": "were", "he": "was", "she": "was", "it": "was"},
        "participle": "been",
        "present_participle": "being",
    },
    "do": {
        "present": {"i": "do", "you": "do", "we": "do", "they": "do", "he": "does", "she": "does", "it": "does"},
        "past": "did",
        "participle": "done",
        "present_participle": "doing",
    },
    "have": {
        "present": {"i": "have", "you": "have", "we": "have", "they": "have", "he": "has", "she": "has", "it": "has"},
        "past": "had",
        "participle": "had",
        "present_participle": "having",
    },
    "modals": [
        "can", "could", "will", "would", "shall",
        "should", "may", "might", "must", "ought to",
    ],
}

# Each verb maps base form -> {third, past, past_participle, ing}
VERBS = {
    "be": {"third": "is", "past": "was", "past_participle": "been", "ing": "being"},
    "have": {"third": "has", "past": "had", "past_participle": "had", "ing": "having"},
    "do": {"third": "does", "past": "did", "past_participle": "done", "ing": "doing"},
    "say": {"third": "says", "past": "said", "past_participle": "said", "ing": "saying"},
    "go": {"third": "goes", "past": "went", "past_participle": "gone", "ing": "going"},
    "get": {"third": "gets", "past": "got", "past_participle": "gotten", "ing": "getting"},
    "make": {"third": "makes", "past": "made", "past_participle": "made", "ing": "making"},
    "know": {"third": "knows", "past": "knew", "past_participle": "known", "ing": "knowing"},
    "think": {"third": "thinks", "past": "thought", "past_participle": "thought", "ing": "thinking"},
    "take": {"third": "takes", "past": "took", "past_participle": "taken", "ing": "taking"},
    "see": {"third": "sees", "past": "saw", "past_participle": "seen", "ing": "seeing"},
    "come": {"third": "comes", "past": "came", "past_participle": "come", "ing": "coming"},
    "want": {"third": "wants", "past": "wanted", "past_participle": "wanted", "ing": "wanting"},
    "look": {"third": "looks", "past": "looked", "past_participle": "looked", "ing": "looking"},
    "use": {"third": "uses", "past": "used", "past_participle": "used", "ing": "using"},
    "find": {"third": "finds", "past": "found", "past_participle": "found", "ing": "finding"},
    "give": {"third": "gives", "past": "gave", "past_participle": "given", "ing": "giving"},
    "tell": {"third": "tells", "past": "told", "past_participle": "told", "ing": "telling"},
    "work": {"third": "works", "past": "worked", "past_participle": "worked", "ing": "working"},
    "call": {"third": "calls", "past": "called", "past_participle": "called", "ing": "calling"},
    "try": {"third": "tries", "past": "tried", "past_participle": "tried", "ing": "trying"},
    "ask": {"third": "asks", "past": "asked", "past_participle": "asked", "ing": "asking"},
    "need": {"third": "needs", "past": "needed", "past_participle": "needed", "ing": "needing"},
    "feel": {"third": "feels", "past": "felt", "past_participle": "felt", "ing": "feeling"},
    "become": {"third": "becomes", "past": "became", "past_participle": "become", "ing": "becoming"},
    "leave": {"third": "leaves", "past": "left", "past_participle": "left", "ing": "leaving"},
    "put": {"third": "puts", "past": "put", "past_participle": "put", "ing": "putting"},
    "mean": {"third": "means", "past": "meant", "past_participle": "meant", "ing": "meaning"},
    "keep": {"third": "keeps", "past": "kept", "past_participle": "kept", "ing": "keeping"},
    "let": {"third": "lets", "past": "let", "past_participle": "let", "ing": "letting"},
    "begin": {"third": "begins", "past": "began", "past_participle": "begun", "ing": "beginning"},
    "seem": {"third": "seems", "past": "seemed", "past_participle": "seemed", "ing": "seeming"},
    "help": {"third": "helps", "past": "helped", "past_participle": "helped", "ing": "helping"},
    "talk": {"third": "talks", "past": "talked", "past_participle": "talked", "ing": "talking"},
    "turn": {"third": "turns", "past": "turned", "past_participle": "turned", "ing": "turning"},
    "start": {"third": "starts", "past": "started", "past_participle": "started", "ing": "starting"},
    "show": {"third": "shows", "past": "showed", "past_participle": "shown", "ing": "showing"},
    "hear": {"third": "hears", "past": "heard", "past_participle": "heard", "ing": "hearing"},
    "play": {"third": "plays", "past": "played", "past_participle": "played", "ing": "playing"},
    "run": {"third": "runs", "past": "ran", "past_participle": "run", "ing": "running"},
    "move": {"third": "moves", "past": "moved", "past_participle": "moved", "ing": "moving"},
    "like": {"third": "likes", "past": "liked", "past_participle": "liked", "ing": "liking"},
    "live": {"third": "lives", "past": "lived", "past_participle": "lived", "ing": "living"},
    "believe": {"third": "believes", "past": "believed", "past_participle": "believed", "ing": "believing"},
    "hold": {"third": "holds", "past": "held", "past_participle": "held", "ing": "holding"},
    "bring": {"third": "brings", "past": "brought", "past_participle": "brought", "ing": "bringing"},
    "happen": {"third": "happens", "past": "happened", "past_participle": "happened", "ing": "happening"},
    "write": {"third": "writes", "past": "wrote", "past_participle": "written", "ing": "writing"},
    "read": {"third": "reads", "past": "read", "past_participle": "read", "ing": "reading"},
    "speak": {"third": "speaks", "past": "spoke", "past_participle": "spoken", "ing": "speaking"},
    "listen": {"third": "listens", "past": "listened", "past_participle": "listened", "ing": "listening"},
    "learn": {"third": "learns", "past": "learned", "past_participle": "learned", "ing": "learning"},
    "teach": {"third": "teaches", "past": "taught", "past_participle": "taught", "ing": "teaching"},
    "understand": {"third": "understands", "past": "understood", "past_participle": "understood", "ing": "understanding"},
    "answer": {"third": "answers", "past": "answered", "past_participle": "answered", "ing": "answering"},
    "explain": {"third": "explains", "past": "explained", "past_participle": "explained", "ing": "explaining"},
    "greet": {"third": "greets", "past": "greeted", "past_participle": "greeted", "ing": "greeting"},
    "thank": {"third": "thanks", "past": "thanked", "past_participle": "thanked", "ing": "thanking"},
    "meet": {"third": "meets", "past": "met", "past_participle": "met", "ing": "meeting"},
    "eat": {"third": "eats", "past": "ate", "past_participle": "eaten", "ing": "eating"},
    "drink": {"third": "drinks", "past": "drank", "past_participle": "drunk", "ing": "drinking"},
    "sleep": {"third": "sleeps", "past": "slept", "past_participle": "slept", "ing": "sleeping"},
    "walk": {"third": "walks", "past": "walked", "past_participle": "walked", "ing": "walking"},
    "buy": {"third": "buys", "past": "bought", "past_participle": "bought", "ing": "buying"},
    "sell": {"third": "sells", "past": "sold", "past_participle": "sold", "ing": "selling"},
    "send": {"third": "sends", "past": "sent", "past_participle": "sent", "ing": "sending"},
    "receive": {"third": "receives", "past": "received", "past_participle": "received", "ing": "receiving"},
    "open": {"third": "opens", "past": "opened", "past_participle": "opened", "ing": "opening"},
    "close": {"third": "closes", "past": "closed", "past_participle": "closed", "ing": "closing"},
    "create": {"third": "creates", "past": "created", "past_participle": "created", "ing": "creating"},
    "build": {"third": "builds", "past": "built", "past_participle": "built", "ing": "building"},
    "change": {"third": "changes", "past": "changed", "past_participle": "changed", "ing": "changing"},
    "love": {"third": "loves", "past": "loved", "past_participle": "loved", "ing": "loving"},
    "enjoy": {"third": "enjoys", "past": "enjoyed", "past_participle": "enjoyed", "ing": "enjoying"},
    "prefer": {"third": "prefers", "past": "preferred", "past_participle": "preferred", "ing": "preferring"},
    "remember": {"third": "remembers", "past": "remembered", "past_participle": "remembered", "ing": "remembering"},
    "forget": {"third": "forgets", "past": "forgot", "past_participle": "forgotten", "ing": "forgetting"},
    "wait": {"third": "waits", "past": "waited", "past_participle": "waited", "ing": "waiting"},
    "watch": {"third": "watches", "past": "watched", "past_participle": "watched", "ing": "watching"},
    "follow": {"third": "follows", "past": "followed", "past_participle": "followed", "ing": "following"},
    "stop": {"third": "stops", "past": "stopped", "past_participle": "stopped", "ing": "stopping"},
    "continue": {"third": "continues", "past": "continued", "past_participle": "continued", "ing": "continuing"},
    "win": {"third": "wins", "past": "won", "past_participle": "won", "ing": "winning"},
    "lose": {"third": "loses", "past": "lost", "past_participle": "lost", "ing": "losing"},
    "grow": {"third": "grows", "past": "grew", "past_participle": "grown", "ing": "growing"},
    "share": {"third": "shares", "past": "shared", "past_participle": "shared", "ing": "sharing"},
    "care": {"third": "cares", "past": "cared", "past_participle": "cared", "ing": "caring"},
    "hope": {"third": "hopes", "past": "hoped", "past_participle": "hoped", "ing": "hoping"},
    "wish": {"third": "wishes", "past": "wished", "past_participle": "wished", "ing": "wishing"},
    "spell": {"third": "spells", "past": "spelled", "past_participle": "spelled", "ing": "spelling"},
    "count": {"third": "counts", "past": "counted", "past_participle": "counted", "ing": "counting"},
    "communicate": {"third": "communicates", "past": "communicated", "past_participle": "communicated", "ing": "communicating"},
    "respond": {"third": "responds", "past": "responded", "past_participle": "responded", "ing": "responding"},
    "form": {"third": "forms", "past": "formed", "past_participle": "formed", "ing": "forming"},
    "choose": {"third": "chooses", "past": "chose", "past_participle": "chosen", "ing": "choosing"},
    "smile": {"third": "smiles", "past": "smiled", "past_participle": "smiled", "ing": "smiling"},
    "sit": {"third": "sits", "past": "sat", "past_participle": "sat", "ing": "sitting"},
    "stand": {"third": "stands", "past": "stood", "past_participle": "stood", "ing": "standing"},
    "stay": {"third": "stays", "past": "stayed", "past_participle": "stayed", "ing": "staying"},
    "visit": {"third": "visits", "past": "visited", "past_participle": "visited", "ing": "visiting"},
    "travel": {"third": "travels", "past": "traveled", "past_participle": "traveled", "ing": "traveling"},
    "study": {"third": "studies", "past": "studied", "past_participle": "studied", "ing": "studying"},
    "practice": {"third": "practices", "past": "practiced", "past_participle": "practiced", "ing": "practicing"},
    "offer": {"third": "offers", "past": "offered", "past_participle": "offered", "ing": "offering"},
    "provide": {"third": "provides", "past": "provided", "past_participle": "provided", "ing": "providing"},
    "support": {"third": "supports", "past": "supported", "past_participle": "supported", "ing": "supporting"},
    "appreciate": {"third": "appreciates", "past": "appreciated", "past_participle": "appreciated", "ing": "appreciating"},
    "welcome": {"third": "welcomes", "past": "welcomed", "past_participle": "welcomed", "ing": "welcoming"},
    "repeat": {"third": "repeats", "past": "repeated", "past_participle": "repeated", "ing": "repeating"},
    "check": {"third": "checks", "past": "checked", "past_participle": "checked", "ing": "checking"},
}

NOUNS = {
    "people": [
        "person", "man", "woman", "child", "boy", "girl", "friend", "family",
        "mother", "father", "brother", "sister", "teacher", "student", "doctor",
        "engineer", "worker", "team", "group", "user", "assistant", "neighbor",
        "guest", "leader", "speaker", "listener",
    ],
    "time": [
        "time", "year", "month", "week", "day", "morning", "afternoon", "evening",
        "night", "today", "tomorrow", "yesterday", "hour", "minute", "second",
        "moment", "season", "spring", "summer", "autumn", "winter", "monday",
        "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
        "weekend", "future", "past", "present",
    ],
    "places": [
        "place", "world", "country", "city", "town", "village", "home", "house",
        "room", "office", "school", "university", "library", "hospital", "store",
        "market", "park", "street", "road", "bridge", "station", "airport",
        "restaurant", "kitchen", "garden", "beach", "mountain", "river", "ocean",
    ],
    "objects": [
        "thing", "book", "pen", "pencil", "paper", "table", "chair", "door",
        "window", "phone", "computer", "laptop", "screen", "keyboard", "car",
        "bike", "bus", "train", "bag", "box", "cup", "glass", "clock", "key",
        "light", "picture", "letter", "card", "ball", "game",
    ],
    "language_and_communication": [
        "language", "english", "word", "sentence", "question", "answer", "story",
        "message", "conversation", "name", "meaning", "sound", "voice", "alphabet",
        "verb", "noun", "adjective", "adverb", "pronoun", "number", "grammar",
        "dictionary", "example", "phrase", "greeting", "idea", "thought", "fact",
        "information", "help", "advice", "reason", "truth",
    ],
    "food_and_drink": [
        "food", "water", "tea", "coffee", "milk", "juice", "bread", "rice",
        "fruit", "apple", "banana", "orange", "vegetable", "breakfast", "lunch",
        "dinner", "meal", "soup", "cake", "sugar", "salt",
    ],
    "nature_and_animals": [
        "nature", "sky", "sun", "moon", "star", "cloud", "rain", "wind", "snow",
        "fire", "earth", "tree", "flower", "grass", "animal", "dog", "cat",
        "bird", "fish", "horse",
    ],
    "emotions_and_abstract": [
        "life", "love", "happiness", "joy", "peace", "hope", "kindness",
        "respect", "trust", "fear", "anger", "sadness", "surprise", "health",
        "success", "work", "money", "plan", "goal", "problem", "solution",
        "chance", "way", "experience", "feeling", "mood", "color", "music",
        "art", "science", "history", "weather",
    ],
}

IRREGULAR_PLURALS = {
    "person": "people",
    "man": "men",
    "woman": "women",
    "child": "children",
    "foot": "feet",
    "tooth": "teeth",
    "mouse": "mice",
    "goose": "geese",
    "ox": "oxen",
    "leaf": "leaves",
    "life": "lives",
    "knife": "knives",
    "wife": "wives",
    "sheep": "sheep",
    "fish": "fish",
    "deer": "deer",
    "information": "information",
    "advice": "advice",
    "water": "water",
    "music": "music",
    "help": "help",
    "happiness": "happiness",
    "english": "english",
}

ADJECTIVES = {
    "quality": [
        "good", "great", "nice", "fine", "wonderful", "excellent", "amazing",
        "awesome", "helpful", "useful", "clear", "simple", "easy", "important",
        "special", "polite", "kind", "friendly", "honest", "smart", "clever",
        "ready", "safe", "right", "correct", "true", "bad", "poor", "hard",
        "difficult", "wrong", "false", "busy", "free", "available",
    ],
    "emotion": [
        "happy", "glad", "excited", "calm", "proud", "grateful", "thankful",
        "sorry", "sad", "tired", "bored", "worried", "nervous", "angry",
        "afraid", "surprised", "curious", "comfortable", "relaxed", "confident",
    ],
    "size_and_shape": [
        "big", "large", "huge", "tall", "long", "wide", "small", "little",
        "tiny", "short", "narrow", "round", "flat", "heavy", "light", "full",
        "empty",
    ],
    "speed_and_time": [
        "fast", "quick", "slow", "early", "late", "new", "old", "young",
        "modern", "recent", "daily", "frequent", "next", "last", "first",
    ],
    "color": [
        "red", "blue", "green", "yellow", "orange", "purple", "pink",
        "black", "white", "gray", "brown",
    ],
    "weather_and_temperature": [
        "hot", "warm", "cool", "cold", "sunny", "cloudy", "rainy",
        "windy", "dry", "wet", "bright", "dark", "quiet", "loud",
    ],
}

ADVERBS = {
    "manner": [
        "well", "clearly", "politely", "kindly", "quickly", "slowly",
        "carefully", "easily", "hard", "quietly", "loudly", "happily",
        "naturally", "simply", "correctly", "together", "alone",
    ],
    "time": [
        "now", "then", "today", "tomorrow", "yesterday", "soon", "later",
        "already", "still", "yet", "early", "late", "recently", "finally",
    ],
    "frequency": [
        "always", "usually", "often", "sometimes", "occasionally",
        "rarely", "seldom", "never", "again", "daily", "weekly",
    ],
    "degree": [
        "very", "really", "quite", "too", "so", "pretty", "fairly",
        "extremely", "almost", "nearly", "just", "only", "especially",
        "enough", "completely",
    ],
    "place": [
        "here", "there", "everywhere", "somewhere", "anywhere", "nowhere",
        "inside", "outside", "upstairs", "downstairs", "away", "back", "near",
    ],
    "affirmation_and_negation": [
        "yes", "certainly", "definitely", "surely", "probably", "maybe",
        "perhaps", "no", "not", "never",
    ],
}

INTERJECTIONS = {
    "greetings": [
        "hello", "hi", "hey", "greetings", "welcome",
        "good morning", "good afternoon", "good evening", "howdy",
    ],
    "farewells": [
        "bye", "goodbye", "farewell", "see you", "see you later",
        "take care", "good night", "have a nice day",
    ],
    "gratitude": [
        "thanks", "thank you", "thank you very much", "appreciate it",
    ],
    "apologies": [
        "sorry", "excuse me", "pardon", "pardon me", "my apologies",
    ],
    "affirmations": [
        "yes", "yeah", "yep", "sure", "okay", "ok", "alright", "of course",
        "certainly", "indeed", "absolutely", "great", "awesome",
    ],
    "negations": [
        "no", "nope", "nah", "not really", "never",
    ],
    "polite": [
        "please", "you are welcome", "no problem", "my pleasure", "gladly",
    ],
    "expressions": [
        "wow", "oh", "ah", "oops", "yay", "hmm", "well", "wonderful",
    ],
}

CONTRACTIONS = {
    "i'm": "i am",
    "you're": "you are",
    "he's": "he is",
    "she's": "she is",
    "it's": "it is",
    "we're": "we are",
    "they're": "they are",
    "i've": "i have",
    "you've": "you have",
    "we've": "we have",
    "they've": "they have",
    "i'll": "i will",
    "you'll": "you will",
    "he'll": "he will",
    "she'll": "she will",
    "it'll": "it will",
    "we'll": "we will",
    "they'll": "they will",
    "i'd": "i would",
    "you'd": "you would",
    "he'd": "he would",
    "she'd": "she would",
    "we'd": "we would",
    "they'd": "they would",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "isn't": "is not",
    "aren't": "are not",
    "wasn't": "was not",
    "weren't": "were not",
    "haven't": "have not",
    "hasn't": "has not",
    "hadn't": "had not",
    "won't": "will not",
    "wouldn't": "would not",
    "can't": "cannot",
    "couldn't": "could not",
    "shouldn't": "should not",
    "what's": "what is",
    "who's": "who is",
    "where's": "where is",
    "when's": "when is",
    "why's": "why is",
    "how's": "how is",
    "that's": "that is",
    "there's": "there is",
    "here's": "here is",
    "let's": "let us",
}

SENTENCE_FORMATION = {
    "word_order": {
        "declarative": ["subject", "verb", "object", "adverb"],
        "negative": ["subject", "auxiliary", "not", "verb", "object"],
        "yes_no_question": ["auxiliary", "subject", "verb", "object"],
        "wh_question": ["question_word", "auxiliary", "subject", "verb", "object"],
        "imperative": ["verb", "object", "adverb"],
        "linking": ["subject", "linking_verb", "adjective"],
    },
    "punctuation": {
        "declarative": ".",
        "negative": ".",
        "imperative": ".",
        "yes_no_question": "?",
        "wh_question": "?",
        "exclamation": "!",
    },
    "subject_groups": {
        "first_singular": ["i"],
        "third_singular": ["he", "she", "it"],
        "plural_or_second": ["you", "we", "they"],
    },
    "templates": {
        "declarative": "{subject} {verb} {object}.",
        "declarative_simple": "{subject} {verb}.",
        "linking": "{subject} {be} {adjective}.",
        "negative": "{subject} {aux} not {verb} {object}.",
        "yes_no_question": "{aux} {subject} {verb} {object}?",
        "wh_question": "{question_word} {aux} {subject} {verb}?",
        "imperative": "{verb} {object}.",
        "greeting": "Hello! {followup}",
        "greeting_time": "Good {time_of_day}! How can I help you today?",
        "wellbeing_reply": "I am doing well, thank you for asking! How are you?",
        "farewell": "Goodbye! Have a wonderful day.",
        "thanks_reply": "You are very welcome! Let me know if you need anything else.",
        "apology_reply": "No problem at all. Please let me know how I can help you.",
        "affirmation_reply": "Great! What would you like to talk about next?",
        "negation_reply": "Alright, no problem. Tell me whenever you need help.",
        "introduction": "Nice to meet you, {name}! How can I help you today?",
        "identity": "I am an English language dictionary assistant built to help you communicate.",
        "help": (
            "I can greet you, answer basic English questions, spell words, convert numbers "
            "to words, identify parts of speech, show verb forms, give plural nouns, form "
            "simple English sentences, perform arithmetic operations, find distances, "
            "best routes, and directions using OpenStreetMap, report current or upcoming "
            "weather conditions, look up tourist attractions, hotels, restaurants, and routes, "
            "and fetch general, political, sports, and finance news."
        ),
        "empty_input": "Please type a word, number, or sentence so I can respond to you.",
        "number_response": "The number {number} in English words is {words}.",
        "spelling_response": "The word {word} is spelled as {letters} and has {count} letters.",
        "plural_response": "The plural form of {singular} is {plural}.",
        "verb_forms_response": (
            "For the verb '{base}', the forms are: third-person '{third}', "
            "past '{past}', past participle '{past_participle}', and present participle '{ing}'."
        ),
        "word_info": "The word '{word}' is used as {parts_of_speech} in English.",
        "word_not_found": (
            "I do not have '{word}' in my dictionary yet, but I can still use it in a sentence."
        ),
        "sentence_with_word": "Here is a sentence using '{word}': {sentence}",
        "fallback": (
            "I received your message, but I am not sure how to answer that yet. "
            "Try greeting me, asking about a word or number, or asking me to form a sentence."
        ),
    },
    "tense_rules": {
        "present_simple": "Use base verb for I/you/we/they and third-person (-s/-es) form for he/she/it.",
        "past_simple": "Use the past form of the verb for all subjects.",
        "future_simple": "Use 'will' followed by the base form of the verb.",
        "present_continuous": "Use am/is/are followed by the -ing form of the verb.",
        "present_perfect": "Use have/has followed by the past participle form of the verb.",
    },
}

CONVERSATION_DATA = {
    "greeting_inputs": [
        "hello", "hi", "hey", "howdy", "greetings",
        "good morning", "good afternoon", "good evening",
    ],
    "how_are_you_inputs": [
        "how are you", "how are you doing", "how do you do",
        "how is it going", "whats up", "what is up",
    ],
    "farewell_inputs": [
        "bye", "goodbye", "farewell", "see you", "see you later",
        "good night", "take care", "exit", "quit",
    ],
    "thanks_inputs": [
        "thank you", "thanks", "thank you very much", "thanks a lot", "appreciate it",
    ],
    "apology_inputs": [
        "sorry", "i am sorry", "excuse me", "pardon me", "my apologies",
    ],
    "identity_inputs": [
        "who are you", "what are you", "what is your name",
    ],
    "help_inputs": [
        "help", "what can you do", "how can you help", "commands", "examples",
    ],
    "affirmation_inputs": [
        "yes", "yeah", "yep", "ok", "okay", "sure", "alright", "fine", "good", "great",
    ],
    "negation_inputs": [
        "no", "nope", "nah", "nothing", "not really",
    ],
}

# Aggregate dictionary for easy inspection or bulk access from other modules
LANGUAGE_DATA = {
    "letters": LETTERS,
    "numbers": NUMBERS,
    "word_to_number": WORD_TO_NUMBER,
    "pronouns": PRONOUNS,
    "articles": ARTICLES,
    "prepositions": PREPOSITIONS,
    "conjunctions": CONJUNCTIONS,
    "question_words": QUESTION_WORDS,
    "auxiliary_verbs": AUXILIARY_VERBS,
    "verbs": VERBS,
    "nouns": NOUNS,
    "irregular_plurals": IRREGULAR_PLURALS,
    "adjectives": ADJECTIVES,
    "adverbs": ADVERBS,
    "interjections": INTERJECTIONS,
    "contractions": CONTRACTIONS,
    "sentence_formation": SENTENCE_FORMATION,
    "conversation_data": CONVERSATION_DATA,
}
