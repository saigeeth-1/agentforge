def normalize(text):
    """Lowercase text and keep only letters and digits."""
    return "".join(ch for ch in text.lower() if ch.isalnum())


def is_anagram(a, b):
    """Check whether two strings are an anagram of each other."""
    return sorted(normalize(a)) == sorted(normalize(b))


def word_count(text):
    """Count how often each word appears in text."""
    counts = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts
