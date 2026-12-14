import config


# bin of a class (unknown classes count as trash)
def bin_of(cls):
    return config.CLASS_BIN.get(cls) or config.FALLBACK_BIN


# nothing on the plate
def is_empty(probs):
    return probs.get(config.EMPTY, 0.0) >= config.EMPTY_SURE


# class probs -> bin probs, empty left out and the rest scaled to 1
def bin_probs(probs):
    items = {c: p for c, p in probs.items() if c != config.EMPTY}
    total = sum(items.values()) or 1.0
    bins = {}
    for c, p in items.items():
        b = bin_of(c)
        bins[b] = bins.get(b, 0.0) + p / total
    return dict(sorted(bins.items(), key=lambda kv: -kv[1]))


# most likely class inside one bin
def best_class(probs, b):
    found = [(p, c) for c, p in probs.items() if c != config.EMPTY and bin_of(c) == b]
    return max(found)[1] if found else None


# a yes/no question that splits two classes, else two bins
def find_question(c1, c2, b1, b2):
    for (yes, no), text in config.CLASS_QUESTIONS.items():
        if {yes, no} == {c1, c2}:
            return {"text": text, "yes": ("class", yes), "no": ("class", no)}
    for (yes, no), text in config.BIN_QUESTIONS.items():
        if {yes, no} == {b1, b2}:
            return {"text": text, "yes": ("bin", yes), "no": ("bin", no)}
    return None


# one scan -> bin, class, confidence, and a question when one would help
def decide(probs):
    bins = bin_probs(probs)
    ranked = list(bins.items())
    b1, p1 = ranked[0]
    d = {
        "bin": b1,
        "cls": best_class(probs, b1),
        "conf": p1,
        "sure": p1 >= config.SURE,
        "question": None,
        "classes": {b: best_class(probs, b) for b in bins},
        "bins": bins,
    }
    if d["sure"]:
        ask = config.ALWAYS_ASK.get(d["cls"])
        if ask:
            d["question"] = {"text": ask[0], "yes": ("bin", ask[1]), "no": ("bin", b1), "keep_class": True}
        return d
    if len(ranked) > 1:
        b2 = ranked[1][0]
        d["question"] = find_question(d["cls"], d["classes"][b2], b1, b2)
    return d


# final (bin, class, doubt) after the answer: True, False or None for no answer
def resolve(d, answer):
    q = d["question"]
    if q is None or answer is None:
        if d["sure"]:
            return d["bin"], d["cls"], False
        return config.FALLBACK_BIN, d["cls"], True
    kind, value = q["yes"] if answer else q["no"]
    if kind == "class":
        return bin_of(value), value, False
    if q.get("keep_class"):
        return value, d["cls"], False
    return value, d["classes"].get(value) or d["cls"], False
