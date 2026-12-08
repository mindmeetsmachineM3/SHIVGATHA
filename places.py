"""Place names for Shivgatha: only OLD INDIAN names or the CURRENT OFFICIAL Indian names; never the names that Mughal, Sultanate, Nizam, Portuguese or British rulers gave.
fix(text)  : replaces the old names in any text (Roman and Devanagari, hashtags too) with the right ones.
RULE       : the paragraph added to every AI prompt, so the script already uses the right names.
To add a name: add one line to NAMES (old name, new name, optional Devanagari old, Devanagari new)."""
import re

NAMES = [  # (old roman, new roman, old devanagari list, new devanagari)
    ("Aurangabad", "Chhatrapati Sambhajinagar", ["औरंगाबाद"], "छत्रपति संभाजीनगर"),
    ("Ahmednagar|Ahmadnagar|Ahmad Nagar", "Ahilyanagar", ["अहमदनगर", "अहमदनगर"], "अहिल्यानगर"),
    ("Osmanabad", "Dharashiv", ["उस्मानाबाद"], "धाराशिव"),
    ("Bijapur", "Vijayapura", ["बीजापुर", "बीजापूर"], "विजयपुरा"),
    ("Belgaum|Belgaon", "Belagavi", ["बेलगाम"], "बेळगावी"),
    ("Hubli", "Hubballi", ["हुबली", "हुबळी"], "हुब्बळ्ळी"),
    ("Gulbarga", "Kalaburagi", ["गुलबर्गा"], "कलबुर्गी"),
    ("Mysore", "Mysuru", ["मैसूर"], "म्हैसूरु"),
    ("Bangalore", "Bengaluru", ["बंगलौर", "बैंगलोर", "बंगळूर"], "बेंगळुरू"),
    ("Madras", "Chennai", ["मद्रास"], "चेन्नई"),
    ("Bombay", "Mumbai", ["बंबई", "बम्बई"], "मुंबई"),
    ("Poona", "Pune", ["पूना"], "पुणे"),
    ("Calcutta", "Kolkata", ["कलकत्ता"], "कोलकाता"),
    ("Daulatabad", "Devagiri", ["दौलताबाद"], "देवगिरी"),
    ("Hyderabad", "Bhagyanagar", ["हैदराबाद", "हैद्राबाद"], "भाग्यनगर"),
    ("Allahabad", "Prayagraj", ["इलाहाबाद"], "प्रयागराज"),
    ("Akbarabad", "Agra", ["अकबराबाद"], "आगरा"),
    ("Bassein", "Vasai", ["बसीन"], "वसई"),
    ("Gheria", "Vijaydurg", ["गेरिया"], "विजयदुर्ग"),
    ("Ellichpur", "Achalpur", ["एलिचपूर", "एलिचपुर"], "अचलपूर"),
    ("Sholapur", "Solapur", [], "सोलापूर"),
    ("Dharwar", "Dharwad", [], "धारवाड"),
    ("Tanjore", "Thanjavur", ["तंजोर"], "तंजावर"),
    ("Trichinopoly", "Tiruchirappalli", [], "तिरुचिरापल्ली"),
    ("Nasik", "Nashik", [], "नाशिक"),
]

RULE = ("PLACE NAMES (strict): use ONLY the current official Indian name or the old Indian (Marathi / Sanskrit) name of a place. NEVER use a name that a Mughal, Sultanate, Nizam, "
        "Portuguese or British ruler gave to an Indian place when an Indian name exists. Always write: "
        + ", ".join(f"{n} (not {o.split('|')[0]})" for o, n, _, _ in NAMES[:19])
        + ". Dynasty and person names stay as they are; only PLACE names follow this rule.")

_RX = [(re.compile(r"(#?)\b(" + o + r")\b", re.I), n) for o, n, _, _ in NAMES]
_DEVA = sorted([(old, nd) for _, _, olds, nd in NAMES for old in olds if old and old not in nd], key=lambda x: -len(x[0]))      # an old spelling that is part of the new name is skipped (no double replacement)


def _case(src, new):
    letters = [c for c in src if c.isalpha()]
    return new.upper() if letters and all(c.isupper() for c in letters) and len(letters) > 1 else new


def fix(text):
    """old/foreign place names -> Indian names, in any string (also inside JSON text)"""
    if not text:
        return text
    t = str(text)

    def sub(n):
        def r(m):
            if m.group(1):                                       # hashtag
                return "#" + n.replace(" ", "").lower()
            return _case(m.group(2), n)
        return r
    for rx, n in _RX:
        t = rx.sub(sub(n), t)
    for old, nd in _DEVA:
        t = t.replace(old, nd)
    return t


def fix_obj(o):
    """same, deep, for lists / dicts of strings"""
    if isinstance(o, str):
        return fix(o)
    if isinstance(o, list):
        return [fix_obj(x) for x in o]
    if isinstance(o, dict):
        return {k: fix_obj(v) for k, v in o.items()}
    return o


if __name__ == "__main__":
    tests = ["Ahmednagar aur Aurangabad ki taraf Maratha daston ne hamle kiye.", "AURANGABAD ROUTE · 1657", "#aurangabad #bijapur #chhatrapatishivajimaharaj",
             "औरंगाबाद और अहमदनगर की तरफ", "Belgaum, Hubli, Madras aur Hyderabad", "Poona se Bombay", "Pune ko Poonam mat samjho", "Daulatabad ka kila"]
    for x in tests:
        print(x, "->", fix(x))
