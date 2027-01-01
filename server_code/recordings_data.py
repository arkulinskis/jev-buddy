"""The recordings of this course. Written by APP_MAKER/new-dawn/voice_rollout.py: don't edit, run it again.

TRACKS = (id, file on Cloudflare, number of its group, title, language, seconds, 1 = free sample, page of the app it stands on)."""
COURSE = "jevbuddy"
GROUPS = [
    "Start here",
    "The three primitives",
    "Build",
    "Reference",
    "First principles",
    "The principle behind each lesson"
]


def also(user):
    """Who may listen besides buyers and admins: nobody else in this app."""
    return False


TRACKS = [
    ("01-what-is-jev", "01-what-is-jev-cef316a7", 0, "What is Jev?", "en", 235, 1, "learn/what-is-jev"),
    ("02-quickstart", "02-quickstart-a0372616", 0, "Your first call in five minutes", "en", 124, 0, "learn/quickstart"),
    ("03-anatomy", "03-anatomy-fb8b6a15", 0, "Anatomy of a request", "en", 194, 0, "learn/anatomy"),
    ("04-choice", "04-choice-dd30a61a", 1, "Choice: pick one option", "en", 86, 0, "learn/choice"),
    ("05-noul", "05-noul-28d77fcf", 1, "Noul: yes or no", "en", 110, 0, "learn/noul"),
    ("06-score", "06-score-736264d9", 1, "Score: rate on your scale", "en", 79, 0, "learn/score"),
    ("07-multi", "07-multi-97383900", 2, "Build an AI support inbox", "en", 123, 0, "learn/multi"),
    ("08-extraction", "08-extraction-9c38b0ff", 2, "Extracting information", "en", 86, 0, "learn/extraction"),
    ("09-confidence", "09-confidence-791b6f98", 2, "Confidence and thresholds", "en", 134, 0, "learn/confidence"),
    ("10-production", "10-production-984a76c4", 2, "Going to production", "en", 168, 0, "learn/production"),
    ("11-providers", "11-providers-07e3efec", 3, "Providers and SDKs", "en", 172, 0, "learn/providers"),
    ("12-self-host", "12-self-host-1796245e", 3, "Self-hosting: open-source alternatives", "en", 137, 0, "learn/self-host"),
    ("13-criteria", "13-criteria-6e1f2050", 3, "Writing good questions", "en", 107, 0, "learn/criteria"),
    ("14-patterns", "14-patterns-061b523d", 3, "Patterns", "en", 98, 0, "learn/patterns"),
    ("15-gotchas", "15-gotchas-6244af94", 3, "Gotchas", "en", 112, 0, "learn/gotchas"),
    ("pr-en-00", "pr-en-00-646613f1", 4, "The first principles of letting AI models make small decisions", "en", 122, 0, "principles"),
    ("pr-en-01-judgement-only", "pr-en-01-judgement-only-2d66261f", 4, "Save models for judgement", "en", 74, 0, "principles"),
    ("pr-en-02-one-judgement", "pr-en-02-one-judgement-8fe20cbf", 4, "One judgement at a time", "en", 70, 0, "principles"),
    ("pr-en-03-draw-the-line", "pr-en-03-draw-the-line-08e86a6e", 4, "Draw the line in words", "en", 73, 0, "principles"),
    ("pr-en-04-only-the-evidence", "pr-en-04-only-the-evidence-74f47e09", 4, "Send only the evidence", "en", 71, 0, "principles"),
    ("pr-en-05-price-the-mistake", "pr-en-05-price-the-mistake-e9f4e93a", 4, "Price the mistake", "en", 75, 0, "principles"),
    ("pr-en-06-check-the-number", "pr-en-06-check-the-number-0b679a08", 4, "Check the number yourself", "en", 83, 0, "principles"),
    ("pr-en-99-sort", "pr-en-99-sort-d6dfba38", 4, "Principle, rule or value?", "en", 189, 0, "principles"),
    ("prh-learn-what-is-jev", "prh-learn-what-is-jev-f9a7fd00", 5, "What is Jev?", "en", 25, 0, "pr:learn/what-is-jev"),
    ("prh-learn-quickstart", "prh-learn-quickstart-dd3db096", 5, "Your first call in five minutes", "en", 24, 0, "pr:learn/quickstart"),
    ("prh-learn-anatomy", "prh-learn-anatomy-835dab6f", 5, "Anatomy of a request", "en", 25, 0, "pr:learn/anatomy"),
    ("prh-learn-choice", "prh-learn-choice-c1c888ab", 5, "Choice: pick one option", "en", 26, 0, "pr:learn/choice"),
    ("prh-learn-noul", "prh-learn-noul-ba7623fe", 5, "Noul: yes or no", "en", 27, 0, "pr:learn/noul"),
    ("prh-learn-score", "prh-learn-score-7ecb7684", 5, "Score: rate on your scale", "en", 26, 0, "pr:learn/score"),
    ("prh-learn-multi", "prh-learn-multi-41806205", 5, "Build an AI support inbox", "en", 24, 0, "pr:learn/multi"),
    ("prh-learn-extraction", "prh-learn-extraction-30fd8bb8", 5, "Extracting information", "en", 25, 0, "pr:learn/extraction"),
    ("prh-learn-confidence", "prh-learn-confidence-23f03013", 5, "Confidence and thresholds", "en", 23, 0, "pr:learn/confidence"),
    ("prh-learn-production", "prh-learn-production-7b005bb9", 5, "Going to production", "en", 27, 0, "pr:learn/production"),
    ("prh-learn-providers", "prh-learn-providers-b4eb7b80", 5, "Providers and SDKs", "en", 28, 0, "pr:learn/providers"),
    ("prh-learn-self-host", "prh-learn-self-host-3f62fbc4", 5, "Self-hosting: open-source alternatives", "en", 27, 0, "pr:learn/self-host"),
    ("prh-learn-criteria", "prh-learn-criteria-a924e03c", 5, "Writing good questions", "en", 23, 0, "pr:learn/criteria"),
    ("prh-learn-patterns", "prh-learn-patterns-f69e0877", 5, "Patterns", "en", 26, 0, "pr:learn/patterns"),
    ("prh-learn-gotchas", "prh-learn-gotchas-bf84d13f", 5, "Gotchas", "en", 27, 0, "pr:learn/gotchas"),
]
