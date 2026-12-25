import re

# cleaned spelling in a source -> one shared spelling
ALIASES = {
    "bunair": "buner", "charsada": "charsadda", "torgarh": "torghar",
    "dikhan": "deraismailkhan", "dgkhan": "deraghazikhan",
    "malakandpa": "malakand", "bhakhar": "bhakkar", "jehlum": "jhelum",
    "ttsingh": "tobateksingh", "nowsheroferoze": "naushahroferoze",
    "shahdadkot": "qambarshahdadkot",
    "kambarshahdadkot": "qambarshahdadkot",
    "kachhibolan": "kachhi", "kechturbat": "kech",
    "nasirabadtamboo": "nasirabad", "qillaabdullah": "killaabdullah",
    "qillasaifullah": "killasaifullah", "sheerani": "sherani",
    "sibbi": "sibi",
    # Renamed Surab: https://www.dawn.com/news/2014627 (11 July 2026)
    "shaheedsikandarabad": "surab",
    "lowerdir": "dirlower", "upperdir": "dirupper",
    "chitralupper": "chitral", "chitrallower": "chitral",
    "kohistanupper": "kohistan", "kohistanlower": "kohistan",
    "kolaipalaskohistan": "kohistan",
    "southwaziristanupper": "southwaziristan",
    "southwaziristanlower": "southwaziristan",
}


def key(name):
    k = re.sub(r"[^a-z]", "", str(name).lower())
    if "karachi" in k or k == "korangi":
        return "karachi"
    return ALIASES.get(k, k)