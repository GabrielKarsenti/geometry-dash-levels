"""Local groups of animals, not a uniform hazard texture.

The warm claw, tooth or barb is the common warning. The animal, its field
colour and its pose belong to the habitat. Neighbours share light, not faces.
"""

from dataclasses import dataclass
from functools import cache, lru_cache

from . import akagani, itomaki, kasago, kingu, kurage, ryujin, shellfire, shiosai, unagi, wardens
from .clearwater import shapes, sweep
from .emissaries import WAVES
from .guardian import VOLLEYS
from .shoals import plan
from .wildlife import FIELD

# In order of increasing light. A small number of deliberately shared
# inks allows the edge illumination to stay constant across a colour change.
INKS = {
    "celadon": "071927 0a273a 0c4052 08686c 1f9990 6ac699 b2dc99 ffe8a6 fff5d8",
    "cobalt": "101327 1d2243 293965 325096 3e7ebb 59a8e3 9bd7ee f5d899 fff6d7",
    "sun": "230f1c 481937 793338 b4592e de782b eca837 ffd35a ffe595 fff7d6",
    "plum": "1b112c 311844 592261 8d336f bd4780 e36c8d f997ac ffd1b4 fff3d3",
    "iris": "11142b 241a48 442871 6241a0 8662cc a885d8 d9abed ffd89e fff7db",
    "bone": "10192a 212639 484058 826175 997d85 d39787 f7c6a1 f9dfc3 fff9e0",
    "flame": "1c0b23 361028 6d1431 992833 db3820 f5612b f99132 ffca6a fff2bb",
    "squid": "101127 181c3a 252850 373966 565783 8c89bb b9a3db f3d3b8 fff4e2",
}
INKS = {name: tuple(row.split()) for name, row in INKS.items()}
SEA = {
    "celadon": "218975",
    "cobalt": "3967b8",
    "sun": "ef7932",
    "plum": "d45280",
    "iris": "9155ce",
    "bone": "f99474",
    "flame": "e24024",
    "squid": "6252b9",
    "ray": "fe9435",
    "eel": "22a588",
    "jelly": "c850c8",
    "claw": "fe8e22",
    "crab": "ee5219",
    "dragon": "0fa272",
    **FIELD,
}
PENS = {
    "fish": kingu.carve,
    "moray": unagi.carve,
    "jelly": kurage.carve,
    "claw": shiosai.carve,
    "crab": akagani.carve,
    "dragon": ryujin.carve,
    "ray": itomaki.carve,
    "conch": shellfire.carve,
    "clam": shellfire.comb,
    "anemone": wardens.reef,
    "mask": wardens.fox,
    "dart": kasago.carve,
}
# Combinations are curated from the very first entrance to the last shutter.
# Each phrase has a benthic, a hanging, and a free-swimming cast.
REPERTOIRE = (
    (12, "claw crab anemone moray", "conch fish jelly", "fish dart moray"),
    (22, "clam crab claw", "jelly conch anemone", "moray fish"),
    (28, "moray claw clam", "anemone jelly fish", "dart moray"),
    (40, "fish clam moray", "dart jelly", "fish dart moray"),
    (49, "claw moray anemone", "conch clam", "moray dart"),
    (57, "clam anemone crab", "jelly conch", "moray dart fish"),
    (64, "moray clam", "jelly anemone", "jelly dart conch"),
    (80, "anemone mask clam", "mask jelly", "mask moray"),
    (88, "moray claw crab", "jelly conch", "fish dart"),
    (95.7, "clam crab claw", "jelly clam conch", "moray fish"),
    (111.1, "claw anemone conch", "moray clam conch", "dart moray"),
    (128, "dragon clam claw", "moray dragon conch", "dragon dart"),
    (137, "moray anemone", "jelly conch", "fish moray dart"),
    (144, "crab claw clam", "jelly dragon", "moray dart"),
    (160, "anemone clam mask", "mask conch", "mask moray"),
    (168, "claw crab clam", "moray jelly", "fish dart"),
    (176, "fish conch claw", "jelly clam", "moray fish"),
    (190, "crab claw anemone", "clam moray conch", "fish moray"),
)


@dataclass(frozen=True)
class Animal:
    name: str
    coat: str
    hand: int = 0

    @property
    def painter(self):
        if self.name == "spine":
            from .spine import relief

            return relief
        return PENS[self.name]

    @property
    def glow(self):
        return SEA[self.coat]


@cache
def lacquer(ink, colour):
    if ink not in INKS or not isinstance(colour, str):
        return colour
    r, g, b = bytes.fromhex(colour)
    # Keep the puncture of a slender tooth or an eye. The original warm
    # ramp has stronger red contrast than a numerical grayscale conversion.
    if min(r, g, b) > 209:
        return "fff5d8"
    if r > 230 and 148 <= g and b < 130:
        return "ffd678" if g > 183 else "ffae4d"
    t = 0.49 * r + 0.39 * g + 0.12 * b
    j = sum(t > v for v in (26, 55, 88, 119, 151, 182, 206, 234))
    return INKS[ink][j]


def clothes(name, act, up):
    if name in FIELD:
        return name
    if name == "moray":
        return "eel"
    if name in ("claw", "crab", "ray", "jelly", "spine"):
        return "dragon" if name == "spine" else name
    if name == "dragon":
        return "celadon"
    if name == "fish":
        return "flame" if up and act in (0, 3, 15, 16) else "sun" if up else "bone"
    if name == "conch":
        return ("iris", "bone", "cobalt")[act % 3]
    if name == "clam":
        return "cobalt" if act in (0, 1, 2, 3, 8, 9, 11, 14, 17) else "sun" if act == 10 else "plum"
    if name == "mask":
        return "bone" if up else "flame"
    if name == "anemone":
        return "plum" if act not in (2, 7, 14, 15) else "celadon"
    return "sun" if act not in (0, 2, 3, 10, 16) else "flame"


# A cluster is staged as one character. The head lifts out of two claws.
# The long procession in the shrine is one undulating sea dragon.
CAST = {
    1364: "fish",
    1365: "jelly",
    1372: "claw-",
    1374: "crab",
    1376: "clam",
    1377: "conch",
    1396: "claw-",
    1397: "crab",
    1398: "claw+",
    1399: "anemone",
    1400: "moray",
    1401: "clam",
    1476: "anemone",
    1477: "mask",
    1507: "claw-",
    1508: "crab",
    1509: "claw+",
    1510: "crab",
    1511: "claw+",
    1517: "anemone",
    1518: "moray",
    1520: "clam",
    1521: "crab",
    1523: "claw+",
    1527: "claw-",
    1528: "crab",
    1529: "claw+",
    # Refrain. The guardian is hot. Cool water and cold fins leave her
    # launch lines readable where three other threats are banked together.
    1536: "squid",
    1538: "crest",
    1540: "moray",
    1542: "squid",
    1543: "jelly",
    1544: "conch",
    1545: "clam",
    1546: "crest",
    1548: "claw+",
    1550: "lion",
    1551: "crest",
    1553: "moray",
    1555: "squid",
    1557: "conch",
    1558: "crest",
    1560: "jelly",
    1562: "crest",
    1564: "star",
    1565: "lion",
    1566: "squid",
    1568: "anemone",
    1570: "crest",
    1609: "dragon",
    1610: "claw-",
    1611: "crab",
    1612: "claw+",
    1613: "moray",
    1615: "clam",
    1618: "spine",
    1620: "spine",
    1621: "spine",
    1622: "spine",
    1623: "spine",
    1625: "spine",
    1627: "spine",
    1629: "claw-",
    1631: "claw+",
    1634: "spine",
    1635: "spine",
    1637: "spine",
    1639: "spine",
    1681: "crane",
    1684: "spirit",
    1689: "turtle",
    1690: "jelly",
    1695: "crest",
    1697: "crane",
    1706: "jelly",
    1714: "turtle",
    1715: "conch",
    1720: "spirit",
    1723: "squid",
    1708: "claw-",
    1709: "crab",
    1710: "claw+",
    1717: "clam",
    1718: "anemone",
    1719: "moray",
    1721: "claw-",
    1722: "crab",
}


from .ribbons import REEF, RIBBON

CAST.update(dict.fromkeys(WAVES, "surge"))
CAST.update(dict.fromkeys(REEF, "tentacle"))
CAST.update(dict.fromkeys(RIBBON, "ribbonfish"))
CAST.update({1501: "octopus", 1503: "dart", 1505: "jelly", 1509: "lion"})


@lru_cache(maxsize=1)
def cast():
    old = plan().old()
    picks = {}
    recent = []
    shoals = {
        "moray": ("moray", "squid", "crest", "moray", "lion"),
        "dart": ("lion", "dart", "squid", "dart", "star"),
        "clam": ("clam", "crest", "clam", "star"),
        "anemone": ("star", "anemone", "anemone"),
        "conch": ("conch", "crest", "conch"),
        "jelly": ("jelly", "squid", "jelly", "jelly"),
    }
    families = {}
    count = {}
    for idx, c in sorted(sweep().items(), key=lambda it: it[1].beat):
        d = shapes()[idx]
        up = (d.angle + 90) % 360 < 180
        vert = abs((d.angle + 90) % 180 - 90) < 45
        act = next(i for i, x in enumerate(REPERTOIRE) if c.beat < x[0])
        group = 1 if vert and up else 2 if vert else 3
        key = (act, group)
        choices = REPERTOIRE[act][group].split()
        off = count.get(key, act + group)
        count[key] = off + 1
        hand = 0
        if idx in VOLLEYS:
            from .pursuit import SCORE

            name = {a[0]: a[3] for a in SCORE}.get(old[idx], "ray")
        elif old[idx] in CAST:
            name = CAST[old[idx]]
            if name[-1] in "+-":
                hand = -1 if name[-1] == "-" else 1
                name = name[:-1]
        elif act in (7, 14) and c.radius > 28:
            name = "mask"
        else:
            if c.radius < 14:
                choices = ["anemone", "dart", "clam"] if vert else ["dart", "fish"]

            def penalty(k, choices=choices, off=off, c=c, act=act, up=up):
                nm = choices[(k + off) % len(choices)]
                weight = 0
                for earlier, oc in recent[-8:]:
                    if c.x - oc.x > 413:
                        continue
                    if earlier.name == nm:
                        weight += 7 if abs(c.y - oc.y) < 80 else 3
                    elif clothes(nm, act, up) == earlier.coat:
                        weight += 1
                return weight, k

            k = min(range(len(choices)), key=penalty)
            name = choices[(k + off) % len(choices)]
            if name in shoals:
                family = shoals[name]
                cursor = families.get(name, 0)

                def score(i, family=family, cursor=cursor, c=c):
                    new = family[(cursor + i) % len(family)]
                    # Avoid a visual double tap in the same lane. The staged
                    # crab, dragon and guardian passages keep their partners.
                    return (
                        sum(
                            1 + (abs(c.y - oc.y) < 80)
                            for earlier, oc in recent[-7:]
                            if c.x - oc.x < 438 and earlier.name == new
                        ),
                        i,
                    )

                j = min(range(len(family)), key=score)
                families[name] = cursor + j + 1
                name = family[(cursor + j) % len(family)]
        animal = Animal(name, clothes(name, act, up), hand)
        picks[idx] = animal
        recent.append((animal, c))
    # Art-direct the dragon's breath as one gesture after casting to
    # preserve every other creature's type in the surrounding shoals.
    from .breath import FIRE, SURF

    for sources, name in ((SURF, "foam"), (FIRE, "dragonfire")):
        for src in sources:
            index = plan().lookup[src]
            assert index not in VOLLEYS and index in picks
            picks[index] = Animal(name, name)
    return picks


def barb(kind, b):
    if kind in {"ryugu", "arm", "jet"}:
        return {"ryugu": "sun", "arm": "plum", "jet": "celadon"}[kind]
    if kind == "koi":
        return "sun" if b < 64 else "cobalt"
    if kind == "lotus":
        return "plum" if b < 100 else "sun"
    if kind == "coral":
        return "flame" if b < 80 else "celadon" if b < 111.3 else "plum"
    if kind == "nautilus":
        return "bone" if b < 36 else "iris"
    return "sun" if b < 110 else "flame"
