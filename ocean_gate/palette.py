"""A changing water column. RGB changes only touch the set and the lamp circuits."""

from .atelier import mist

# beat / dark sky / upper water / depth / glowing aperture / stone / second ridge / coral / ward
PLAN = [
    (0, "122137 295078 142545 e9a373 0d182b 243654 b95461 f9bd68"),
    (4, "1a2446 42507d 0c2558 d08966 0b192e 203b54 cc6659 ffb666"),
    (9, "08112c 172f56 071231 4166a9 071328 0e2947 b65351 ff8856"),
    (15, "101c3a 3a588e 081e33 a19188 071328 0e2947 b65351 ffa761"),
    (16, "093344 184251 09353e 82d5a5 081a2e 143652 d05f5a ffbb5a"),
    (22, "0e353f 1d5c56 0b303c a9ffbe 081c27 213f54 c85353 ffbe69"),
    (26, "12253c 154853 0a1c3d 58bba6 081834 21364e ce5e59 fba75e"),
    (28, "351438 7e3f6b 220f38 f99b74 17122c 372044 db4851 ffb379"),
    (35, "2a113d 843765 1c0d37 fd9766 130d29 512355 ba3d50 fca97c"),
    (39, "150d28 39254e 1c0d37 b4625d 130d29 512355 ba3d50 fca97c"),
    (40, "052b4d 147d81 071637 228690 08152b 174b5b b94047 e9af63"),
    (44, "051d3c 136666 061533 237483 081433 0e3f45 b94047 e9af63"),
    (47.4, "0a122d 134158 05182f 184369 06142f 0b273d b94047 e9af63"),
    (48, "151444 342169 070932 6451b9 060a29 1c305b ab516b ac91fd"),
    (54, "170d33 391565 0c102e 524189 0a0c2d 212456 9c447e c695ff"),
    (61, "1b0c2a 321445 0b0b27 5e327c 0b1028 232752 a34d7b e484ce"),
    (64, "0b1935 27254d 07132d 1e5a75 0b0f2d 242852 983354 ba92d7"),
    (72, "081538 123550 070c25 0e525b 07152a 133e61 8a4260 99f0e8"),
    (78, "070e2e 121c3c 090c26 193658 07152a 133e61 8a4260 99f0e8"),
    (80, "030e23 092340 040d22 0f2246 07152a 153455 ac4c63 a9ffe1"),
    (88, "09274b 115175 071829 277c89 07152a 164d60 ac4c63 b1fed9"),
    (95, "050f26 10213c 071433 223768 061639 153459 ab4359 ffc365"),
    (96, "380d25 6a1735 230c21 da3436 190e26 48203b f3514d ffbe5e"),
    (103, "270721 530b35 1f0a23 a82342 170a25 371634 da484e ffc458"),
    (110, "410b1e 650e2e 25081b b32a28 170b22 531f3c d93646 ffc358"),
    (112, "5c172b 9b382f 290d1f f9772f 190926 661b31 ea4646 ffd480"),
    (120, "54142c 9f372e 2b1023 ea923c 210922 5b2038 dc5154 ffc65b"),
    (127, "310c22 661822 23081a de6638 1c0a1d 5b2038 dc5154 ffc65b"),
    (128, "022640 047886 041e37 27c8b8 05182b 0c354a c75c70 91f4ce"),
    (134, "062040 055d77 08172e 1ab599 051b38 0d3248 ab505b a6eac6"),
    (141, "081835 123f62 07132c 136379 05142c 0c2843 cf5c67 fbad75"),
    (144, "261331 712b5b 220e2e 993356 120e21 442047 d14d66 ffc558"),
    (152, "331328 97374c 2b1232 b75338 1c0f23 582540 c64668 ffc460"),
    (159, "200f28 4e2544 19122b b35769 170e2a 3e1944 c64668 ffc460"),
    (160, "291436 62324b 201235 a5514d 170f24 451c3a 9d4760 fda161"),
    (168, "30183a 71405f 29132e dc5948 1c122e 4b2746 b6605f ffc364"),
    (175, "4f1a39 993854 2c1130 e88458 1c162e 562848 b6605f ffc368"),
    (176, "302452 bd6974 202a48 fea563 161a31 51314d db6755 ffc46d"),
    (183, "46305a f3926b 30233e ffbe6f 16162c 633050 dc6851 ffe381"),
    (186, "863354 ff9665 412442 ffda80 18162b 763d51 e45857 fff5a7"),
]
NAMES = ("sky", "upper", "deep", "beam", "ink", "range", "coral", "ward")


def light(p):
    first = PLAN[0][1].split()
    c = {k: p.locked(k, v) for k, v in zip(NAMES, first, strict=True)}
    from .dissolve import SCENES

    marks = {c.beat for c in SCENES}
    prev = 0.0
    for b, colors in PLAN[1:]:
        if 16 < b < 80 and b not in (22, 44, 64, 76):
            continue
        if 96 < b < 160 and b not in (110, 120, 144, 152, 159):
            continue
        span = 0.047 if b in marks else min(b - prev - 0.04, 12.0)
        if b in (44, 64, 76):
            colors = {
                44: "072035 164452 0a1c39 529289 08182e 163650 ced968 ffa967",
                64: "09142b 12395a 041936 2c808c 081a2a 143452 945839 c1ecf6",
                76: "061427 102e51 051836 1a7685 081b2b 163853 9c5130 d2edf8",
            }[b]
        for (name, i), rgb in zip(c.items(), colors.split(), strict=True):
            if name != "coral":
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
        p.rect(0, 100, 1080, 810, ("020a1a", 0.26), 6)
        mist(p, 0, 1, 1120, 251, ("07112a", 0.69), 8)
        mist(p, 0, -108, 1120, 257, "020813", 9)
        mist(p, 0, 277, 1100, -400, ("020715", 0.53), 10)
