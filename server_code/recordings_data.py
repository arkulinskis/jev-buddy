"""The recordings of this course. Written by APP_MAKER/new-dawn/voice_rollout.py: don't edit, run it again.

TRACKS = (id, file on Cloudflare, number of its group, title, language, seconds, 1 = free sample, page of the app it stands on)."""
COURSE = "jevbuddy"
GROUPS = [
    "Start here",
    "The three primitives",
    "Build",
    "Reference"
]


def also(user):
    """Who may listen besides buyers and admins: nobody else in this app."""
    return False


TRACKS = [
    ("01-what-is-jev", "01-what-is-jev-b82ec562", 0, "What is Jev?", "en", 230, 1, "learn/what-is-jev"),
    ("02-quickstart", "02-quickstart-087032dd", 0, "Your first call in five minutes", "en", 120, 0, "learn/quickstart"),
    ("03-anatomy", "03-anatomy-0e39bf81", 0, "Anatomy of a request", "en", 188, 0, "learn/anatomy"),
    ("04-choice", "04-choice-6a66f16b", 1, "Choice: pick one option", "en", 87, 0, "learn/choice"),
    ("05-noul", "05-noul-28d77fcf", 1, "Noul: yes or no", "en", 110, 0, "learn/noul"),
    ("06-score", "06-score-736264d9", 1, "Score: rate on your scale", "en", 79, 0, "learn/score"),
    ("07-multi", "07-multi-97383900", 2, "Build an AI support inbox", "en", 123, 0, "learn/multi"),
    ("08-extraction", "08-extraction-9c38b0ff", 2, "Extracting information", "en", 86, 0, "learn/extraction"),
    ("09-confidence", "09-confidence-791b6f98", 2, "Confidence and thresholds", "en", 134, 0, "learn/confidence"),
    ("10-production", "10-production-21ea2a27", 2, "Going to production", "en", 127, 0, "learn/production"),
    ("11-providers", "11-providers-3e1bfbf7", 3, "Providers and SDKs", "en", 145, 0, "learn/providers"),
    ("12-self-host", "12-self-host-1796245e", 3, "Self-hosting: open-source alternatives", "en", 137, 0, "learn/self-host"),
    ("13-criteria", "13-criteria-6e1f2050", 3, "Writing good questions", "en", 107, 0, "learn/criteria"),
    ("14-patterns", "14-patterns-061b523d", 3, "Patterns", "en", 98, 0, "learn/patterns"),
    ("15-gotchas", "15-gotchas-42ae2022", 3, "Gotchas", "en", 112, 0, "learn/gotchas"),
]
