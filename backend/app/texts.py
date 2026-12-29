"""Fixed English and Telugu sentences used by the API."""

STATES = {
    "TG": {"en": "Telangana", "te": "తెలంగాణ"},
    "AP": {"en": "Andhra Pradesh", "te": "ఆంధ్రప్రదేశ్"},
}

OCCUPATIONS = {
    "farmer": {"en": "Farmer", "te": "రైతు"},
    "student": {"en": "Student", "te": "విద్యార్థి"},
    "weaver": {"en": "Weaver", "te": "చేనేత కార్మికులు"},
    "self_employed": {"en": "Self-employed", "te": "స్వయం ఉపాధి"},
    "salaried": {"en": "Salaried", "te": "జీతం పొందే ఉద్యోగి"},
    "daily_wage": {"en": "Daily wage worker", "te": "రోజువారీ కూలీ"},
    "homemaker": {"en": "Homemaker", "te": "గృహిణి"},
    "unemployed": {"en": "Unemployed", "te": "నిరుద్యోగి"},
    "retired": {"en": "Retired", "te": "పదవీ విరమణ పొందినవారు"},
    "other": {"en": "Other", "te": "ఇతర"},
}

CHOICES = {"state": STATES, "occupation": OCCUPATIONS}

RULES = {
    ("state", "in"): {"en": "State: {value}", "te": "రాష్ట్రం: {value}"},
    ("occupation", "in"): {"en": "Occupation: {value}", "te": "వృత్తి: {value}"},
    ("age", "min"): {"en": "Age: {value} or older", "te": "వయస్సు: కనీసం {value} సంవత్సరాలు"},
    ("age", "max"): {"en": "Age: {value} or younger", "te": "వయస్సు: గరిష్ఠంగా {value} సంవత్సరాలు"},
    ("annual_income", "min"): {
        "en": "Yearly family income: at least ₹{value}",
        "te": "కుటుంబ వార్షిక ఆదాయం: కనీసం ₹{value}",
    },
    ("annual_income", "max"): {
        "en": "Yearly family income: up to ₹{value}",
        "te": "కుటుంబ వార్షిక ఆదాయం: గరిష్ఠంగా ₹{value}",
    },
}

QUESTIONS = {
    "state": {"en": "Which state do you live in?", "te": "మీరు ఏ రాష్ట్రంలో నివసిస్తున్నారు?"},
    "age": {"en": "What is your age?", "te": "మీ వయస్సు ఎంత?"},
    "occupation": {"en": "What is your occupation?", "te": "మీ వృత్తి ఏమిటి?"},
    "annual_income": {
        "en": "What is your family's yearly income in rupees?",
        "te": "మీ కుటుంబ వార్షిక ఆదాయం ఎన్ని రూపాయలు?",
    },
}

NO_MATCH = {
    "en": "I could not find a matching scheme. Please try different words.",
    "te": "సరిపోయే పథకం కనబడలేదు. దయచేసి వేరే పదాలతో ప్రయత్నించండి.",
}

FOUND = {
    "en": "Matching schemes found: {count}.",
    "te": "కనుగొన్న పథకాలు: {count}.",
}

STATUS = {
    "eligible": {
        "en": "You meet the checked conditions for: {names}.",
        "te": "మీరు పరిశీలించిన షరతులకు అర్హులు: {names}.",
    },
    "need_more_info": {
        "en": "I need more details to check: {names}.",
        "te": "వీటిని పరిశీలించడానికి మరిన్ని వివరాలు కావాలి: {names}.",
    },
    "not_eligible": {
        "en": "You do not meet the conditions for: {names}.",
        "te": "మీరు వీటి షరతులకు అర్హులు కారు: {names}.",
    },
}
