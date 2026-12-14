"""A changing water column. RGB changes only touch the set and the lamp circuits."""

from .atelier import mist

# beat / dark sky / upper water / depth / glowing aperture / stone / second ridge / coral / ward
PLAN = [
    (0, "142340 386278 152d48 e6a167 0d182b 243654 b95461 f9bd68"),
    (4, "12233d 467e8a 0c304b f38b62 0b192e 203b54 cc6659 ffb666"),
    (8, "081933 185474 081e33 6cbacd 071328 0e2947 b65351 ff8856"),
    (16, "092139 23888d 0a3043 28d9bc 081a2e 143652 d05f5a ffa654"),
    (24, "111c38 3d6695 1f2044 64b5f4 0b142a 222953 c0536c e99761"),
    (28, "171939 755599 101835 d06e88 12152e 33274d b14968 f69f61"),
    (36, "111731 523b79 09233b 4bbcc5 0b1027 1a2848 9c5367 f49454"),
    (40, "061b2d 116688 0a1d38 37b4c8 041326 103551 975874 65f7e4"),
    (48, "03203a 1b98a9 05243b 4bfbeb 061528 0a3853 c84167 70fff1"),
    (56, "081630 285483 0b1d39 4781eb 050f21 1b2d54 a14673 d595f1"),
    (64, "1c1330 603467 1a122e c04f85 100e23 382046 ce5570 ffb253"),
    (72, "101632 244c74 091b35 2fbdbc 060e21 1a2849 9d4161 79ded3"),
    (79.88, "040d20 05253a 041122 144d69 020b1b 07172c 5d3453 526686"),
    (84, "041529 09445c 071931 087c8b 030d1c 08243b 773653 76cace"),
    (88, "081a37 0b4271 08172b 1966aa 09182d 0f3053 cc4540 ffb655"),
    (94.7, "0b173a 103967 0c1a36 1a5586 09162c 0d2b4b ac3439 ffb24e"),
    (95.75, "030d19 043042 050d1b 087a7a 030b1b 041525 6e354d 86b4b5"),
    (96, "092944 20aaa8 0a2344 72fdda 07152a 125267 ac4c63 a9ffe1"),
    (100, "041633 0e5790 0a1631 32c7cf 060e23 143158 a23f63 70fad7"),
    (104, "1b0e31 874065 180b24 ec6870 0f0a22 411e41 d3415c ffb454"),
    (112, "240f29 973449 220e25 ff7351 160b22 531f3c d93646 ffc358"),
    (120, "2b1325 a54442 300f22 ff9866 180c21 4c1a33 dc5154 ffc65b"),
    (128, "0b1a35 216983 101c37 48dccc 071329 153757 c75c70 91f4ce"),
    (136, "111935 524986 121732 ab8cec 0d1429 332955 c15b75 fbad75"),
    (144, "261331 8e446c 220e2e f79b84 120e21 442047 d14d66 ffc558"),
    (152, "291725 b96550 2b1232 ffba65 1c0f23 582540 c64668 ffc460"),
    (159, "191734 5a5b73 161c35 ec8780 130f23 2d2850 b24860 ff9854"),
    (160, "081931 155270 101e35 78c8d3 071429 112e46 9d4760 93e0d0"),
    (168, "122343 786582 192f48 e28774 0c192e 39314b b6605f cbd4a6"),
    (176, "302452 bd6974 202a48 fea563 161a31 51314d db6755 ffc46d"),
    (183, "46305a f3926b 30233e ffbe6f 16162c 633050 dc6851 ffe381"),
    (186, "863354 ff9665 412442 ffda80 18162b 763d51 e45857 fff5a7"),
]
NAMES = ("sky", "upper", "deep", "beam", "ink", "range", "coral", "ward")


def light(p):
    first = PLAN[0][1].split()
    c = {k: p.locked(k, v) for k, v in zip(NAMES, first, strict=True)}
    prev = 0.0
    for b, colors in PLAN[1:]:
        span = min(
            b - prev,
            0.34 if b in (48, 96, 104, 112, 128, 144, 160) else 1.96 if b < 80 or 96 < b < 160 else 3.8,
        )
        for (name, i), rgb in zip(c.items(), colors.split(), strict=True):
            p.tint(b - span, i, rgb, span)
        prev = b
    p.locked("crest", "69dfd1")
    p.locked("embers", "ff974e")
    p.locked("jade", "235e64")
    p.locked("cold", "90ffef")
    # Staggered pulses of the water, the playable edge and the lamp behind it.
    # Dim the machinery on the breakdown rather than flashing the whole frame.
    for beat in range(1, 186):
        if 80 <= beat < 96:
            hit = beat in (80, 84, 87, 90, 92, 94, 95)
        elif beat < 16 or beat >= 160:
            hit = beat % 4 == 0 or beat in (2, 10, 14, 161, 165, 169, 175, 177, 181, 183, 185)
        else:
            hit = beat % 2 == 0 or (beat >= 96 and beat < 160)
        if hit:
            if beat % 4 == 0 or beat in (87, 185):
                p.pulse(beat, c["ward"], "ffedac" if not 40 <= beat < 64 else "e4ffef", 0.96)
            p.pulse(beat, p.lights["crest"], "e6fff7" if beat % 4 == 0 else "a1f8ee", 0.47)
    from .score import arrange

    arrange(p)

    # A stable camera-sized field behind every scene, even at the widest zoom.
    g = p.group("ocean | sky plane")
    p.move(0.01, g, 0, 0, 186.06, lock=True)
    with p.place(92, 0, z=-688, g=g, layer=9):
        p.rect(0, 119, 1170, 1020, c["sky"])
        mist(p, 0, 188, 1120, -411, c["upper"], 2)
        mist(p, 0, -13, 1120, 420, c["deep"], 3)
        p.oval(65, 255, 1010, 512, ("091424", 0.10), 4)
        # A very broad pool of refracted light. Pulse channels retain their own alpha.
        p.shape(1888, 80, 173, 840, 520, c["beam"], 5)
        p.rect(0, 100, 1080, 810, ("020a1a", 0.44), 6)
        mist(p, 0, 1, 1120, 251, ("07112a", 0.69), 8)
        mist(p, 0, -108, 1120, 257, "020813", 9)
        mist(p, 0, 277, 1100, -400, ("020715", 0.66), 10)
