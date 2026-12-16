"""Light follows the score. The flood affects surfaces and atmosphere separately.

A cool transition darkens the distant layer before shafts of orange light return.
The impact edge, the portal and the memory code never share a dimmer.
"""

from .atelier import mist

# beat, transition duration, horizon glow, moving light, lacquered walls, aged gold,
# roof line, surface threads, concentration of light and underwater shadow.
STOPS = (
    (0, 0, "164472 4284ac 0d353b b9793d 30213a 4595b2", 0.27, 0.31),
    (3.92, 2.5, "bd5644 fc9a5a 10464a eb9b43 4b2330 ffdc96", 0.27, 0.14),
    (7.88, 2.25, "155795 68d5fe 122d47 987051 1f1835 5f87ce", 0.31, 0.29),
    (12, 1.66, "177a8a 64defc 0e4d55 ce9042 522c3d 77d6ee", 0.34, 0.18),
    (16, 3.64, "ff9f59 ffbb64 145963 ffd078 7a2828 ffe6a2", 0.58, 0.035),
    (21, 3.72, "ed755e ffa761 185359 f2ad61 762c33 ffd7b5", 0.51, 0.02),
    (24, 1.97, "7d72a8 ffc06e 263a55 e7a971 6b2c3d d595be", 0.35, 0.11),
    (28, 3.89, "403063 6b74c4 182953 b47852 461e47 ab8ae5", 0.21, 0.25),
    (32, 2.14, "295f8b ac7af2 173c55 deb368 532143 92dfff", 0.27, 0.135),
    (37, 3.07, "222757 5857b4 112742 946459 361837 6c81db", 0.19, 0.39),
    (40, 2.95, "22a4ca 68dbfc 0d4651 d3a359 452540 a2fbf8", 0.55, 0.08),
    (44, 1.91, "2f8daa 5ad9ff 0d4254 b2874a 532041 71e5fd", 0.47, 0.11),
    (47.52, 1.3, "052c53 16487e 0f2938 937545 301e34 339bc5", 0.18, 0.4),
    (48, 0.33, "4bdecf a3fffb 145453 ffbe56 852e28 e7ffeb", 0.74, 0),
    (52, 3.07, "16828f 64e4ce 164355 e6aa57 632939 7dfde3", 0.59, 0.04),
    (56, 3.86, "0f557b 4e85d8 123b50 d28c59 512638 69c5dc", 0.31, 0.17),
    (62, 2.64, "0c2649 30498c 112842 9d5c34 261732 3379b3", 0.21, 0.39),
    (64, 1.92, "333b66 4f77a9 232849 be7841 662339 ef7780", 0.41, 0.12),
    (68, 3.92, "354b6c 74e5e9 363053 f2a94d 802630 e5b377", 0.34, 0.16),
    (72.75, 3.66, "164d65 479dba 163d4b d28441 4b203d 88b8eb", 0.32, 0.13),
    (76, 2.12, "112844 41859f 112f40 b97948 311b32 778cd1", 0.31, 0.21),
    (80, 2.5, "040f20 102d4b 0a222e 986336 291426 286796", 0.13, 0.61),
    (83, 2.8, "0d304d 1c5785 092b34 b37b41 382031 4381a7", 0.17, 0.48),
    (86.5, 2.62, "164c74 3882af 0b343b c08743 502533 5faecc", 0.23, 0.25),
    (89.86, 2.85, "123761 276c9e 0b4241 f8b557 722a27 82e6fb", 0.27, 0),
    (93, 2, "0e305a 275a8b 103c46 dd9043 552335 6ba7df", 0.23, 0.1),
    (95.58, 1.58, "101939 334978 0c2734 975d37 27152b 63567d", 0.18, 0.38),
    (96, 0.35, "ffb561 ffd787 1f5a59 fce493 983627 fff6ca", 0.84, 0),
    (98, 1.5, "2b92ac 91e5ea 124655 e6bf6e 5d2b3c 95feff", 0.62, 0.09),
    (101.64, 3.18, "081e45 43639c 192748 946855 321941 935499", 0.18, 0.35),
    (104, 2.27, "9b3154 f65865 263154 dd885b 682331 fe6b80", 0.29, 0.14),
    (109.9, 3.43, "2c1643 86365f 221f42 b16051 41172f d3435b", 0.2, 0.38),
    (112, 2.02, "ef6247 ff9869 213354 f6a85d 812430 ffba80", 0.57, 0.035),
    (116, 2.02, "be3b51 fe674d 302e44 db8659 7e2741 ff8f6e", 0.39, 0.17),
    (120, 3.88, "fb823a ffd573 1b4948 ffcb67 972c28 ffe59f", 0.65, 0.035),
    (124.05, 3.84, "6e223f b8474b 212941 b66c3e 55202e f66450", 0.26, 0.22),
    (128, 3.91, "3cacc1 82f1ec 114c5a e5bc62 6f3444 95fbf3", 0.6, 0.025),
    (132, 2, "287796 5cebe5 133f51 b78a57 4c253e 82fbe8", 0.48, 0.09),
    (136, 2.3, "27294a 6957a0 1f3153 b07954 31203a 827bd1", 0.26, 0.27),
    (140, 3.75, "0e1736 4d5295 12203d 8f6542 251632 426ab7", 0.18, 0.46),
    (144, 3.97, "ad445e fd8467 273557 f0ac5d 742239 ffa977", 0.44, 0.085),
    (148, 2.4, "ff8f49 ffc46c 1c4356 fab46c 862c32 ffd397", 0.5, 0.07),
    (152, 3.84, "ffb85d ffd97f 155465 ffd27c a3412e ffe6ad", 0.82, 0.013),
    (156, 2.51, "986780 fc9471 222f50 d28359 522844 ffb385", 0.39, 0.14),
    (160, 3.74, "143053 4376a3 0f3447 b7714c 381f32 45a1c2", 0.25, 0.37),
    (164, 2.66, "193151 6a86b1 153851 b77951 451d3c 74bfe2", 0.27, 0.21),
    (169, 3.33, "a55865 ff9557 253557 ca8f51 652439 f8b477", 0.34, 0.09),
    (175, 3.2, "e3745b ffaf64 16495a f9a853 8c3033 ffe4a3", 0.51, 0.045),
    (180, 3.88, "fd9355 ffca77 124858 ffbd6b 872d35 ffe28f", 0.61, 0),
    (185.7, 3.1, "ffc861 ffe392 174757 ffd88a a73e2c fff5c8", 0.71, 0),
)
LIGHTS = ("horizon", "ray", "panel", "leaf", "lacquer", "foam")


# Use the timing of the room cut for the room light as well. The physical
# cues continue to pulse in their own colors even when fully silhouetted.
AMENDS = {
    16: ('1b9c86 3b8287',.43,.07),21: ('348979 407e88',.38,.09),24:('216567 2b6179',.33,.16),
    28: ('b83856 fb9449',.62,.06),32: ('d05659 f99265',.59,.06),37:('a23148 c84d64',.41,.15),
    40: ('249f9f 55bbbc',.54,.12),44:('195e75 46a7af',.44,.14),
    48: ('5b3dc7 9981d2',.48,.06),52:('6335bd 9772d5',.52,.05),56:('45358f 9770d3',.39,.12),62:('391e6f 6a3d89',.33,.14),
    64: ('152747 344f88',.31,.31),68:('113a52 337695',.27,.38),72.75:('164a5c 3c7199',.4,.13),
    96: ('ea343b ff5d36',.71,.03),98:('d82236 fe473a',.52,.068),101.64:('ca253e c91145',.49,.06),
    104:('cd254f ea3a30',.61,.06),109.9: ('aa173e cc323c',.47,.06),
    112:('f0692e ff8536',.58,.08),116:('ce3634 fe6f47',.41,.08),120:('ff7738 e58d3f',.56,.085),
    128:('2b839a 6eccc8',.41,.13),132:('1a7383 39bba3',.49,.14),136:('0d6f83 2ab6b1',.38,.16),140:('0f4b5b 1f8690',.34,.17),
    144:('962543 a83259',.36,.27),148: ('a22b39 ca465b',.36,.39),152:('ba493d fe8e4f',.52,.14),156: ('972239 da4e58',.41,.11),
    160:('eb794c d36955',.52,.09),164: ('ee9058 e76f60',.46,.06),169:('d66b4a fc926e',.52,.06),
}


def waterlight(p):
    from .dissolve import SCENES
    beats={c.beat for c in SCENES}

    initial = STOPS[0]
    ch = [p.locked(name, s) for name, s in zip(LIGHTS, initial[2].split(), strict=True)]
    wash = p.group("light | backlight")
    dim = p.locked("light | blue hour", "020d21", initial[4] * 0.68)
    carrier = p.group("light | carriage")
    p.move(0.02, carrier, 0, 0, 190.25, lock=True)
    p.alpha(0.02, wash, initial[3], 0.90)
    last = 0
    for at, t, colors, op, opacity in STOPS[1:]:
        if at in beats:
            t = .045
        if at in AMENDS:
            head,op,opacity=AMENDS[at]
            colors=head+' '+colors.split(' ',2)[2]
        assert at - t > last - 0.01
        for channel, col in zip(ch, colors.split(), strict=True):
            if channel != p.lights["panel"]:
                p.tint(at - t, channel, col, t)
        p.alpha(at - t, wash, op, t)
        p.tint(at - t, dim, "020d21", t, op=opacity * 0.68)
        last = at
    with p.place(94, 0, g=carrier, z=-671, layer=9):
        with p.place(g=wash):
            p.shape(1888, 37, 155, 924, 675, p.lights["horizon"], 1)
            mist(p, 0, 256, 1028, -349, p.lights["ray"], 2)
            mist(p, 0, 57, 1064, 447, p.lights["horizon"], 3)
            p.shape(1888, 95, 264, 434, 473, p.lights["ray"], 4)
        # Whole-scene haze stops behind all gameplay, including the lowest rail.
        p.rect(0, 110, 1120, 804, dim, 548)
        mist(p, -396, 110, 792, 339, ("010c25", 0.23), 551, -90)
        mist(p, 396, 110, 792, 339, ("010c25", 0.23), 551, 90)
