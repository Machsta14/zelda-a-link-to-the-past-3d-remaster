# name, world, x, y, width, height in cells of one example, parts
model('grave', 0, 264, 148, 4, 4, [solid(((1, 17), (10, 19), (24, 5)), 0, 0, 32, 24), solid(((0, 5), (27, 5), (32, 0)))], ((0, 0), (31, 0)))
model('gravestone', 0, 248, 146, 2, 2, [solid(((0, 6), (6, 8), (8, 8), (16, 0)))])
model('lamp', 0, 220, 154, 2, 4, [('kBall', 2, 1, 14, 14, 6, 0, ((7.5, 18),)), solid(((3, 13), (18, 13), (31, 0)), bulge=2)])
model('iron gate', 0, 296, 173, 3, 3, [('kSheet', 0, 0, 24, 24, 0, 0, ((0, 0),))], ((3, 0), (0, 23)), True)
model('iron gate 2', 0, 301, 173, 3, 3, [('kSheet', 0, 0, 24, 24, 0, 0, ((0, 0),))], ((3, 0), (0, 23)), True)
model('statue', 0, 360, 328, 4, 6, [solid(((0, 24), (6, 29), (15, 30), (33, 12), (36, 12), (48, 0)), bulge=3)], ((0, 0), (0, 41), (0, 44), (1, 46), (31, 44)))
model('eagle', 0, 476, 214, 4, 4, [solid(((0, 14), (8, 20), (11, 21), (32, 0)), bulge=4)])
model('demon tile', 1, 434, 196, 4, 4, [('kHill', 0, 0, 32, 32, 6, F, ((0, 7), (25, 7), (32, 0)))], ())
model('dark statue', 1, 292, 156, 4, 6, [solid(((0, 20), (10, 27), (20, 28), (48, 0)), bulge=4)])
arch = [solid(((8, 27), (13, 27), (40, 0)), 0, 8, 8, 40, 3), solid(((0, 34), (6, 34), (40, 0)), 8, 0, 16, 40, 3),
        solid(((0, 34), (6, 34), (40, 0)), 64, 0, 72, 40, 3), solid(((8, 27), (13, 27), (40, 0)), 72, 8, 80, 40, 3),
        ('kBeam', 16, 0, 64, 32, 0, 0, ((0, 30), (9, 30), (24, 15)))]
model('arch', 0, 95, 182, 10, 5, arch, ((0, 0), (17, 30)), True)
model('dark arch', 1, 95, 182, 10, 5, arch, ((0, 0), (17, 30)), True)
model('sign', 0, 202, 74, 2, 2, [solid(((0, 15), (1.5, 14.5), (16, 0)), 0, 0, 16, 13), solid(((0, 15), (1.5, 14.5), (16, 0)), 6, 13, 10, 16)], ((0, 0), (0, 14)))
model('spike tile', 1, 476, 224, 2, 2, [solid(((0, 6), (7, 9), (16, 0)))], ())
model('broken statue', 1, 238, 166, 4, 6, [solid(((0, 26), (10, 32), (16, 32), (48, 0)), 8, 0, 24, 48, 3), solid(((0, 26), (10, 32), (16, 32), (48, 0)), 0, 0, 32, 23, 3, 5)])
model('skull stone', 1, 220, 158, 2, 2, [('kRound', 0, 0, 16, 16, 5, F, ((0, 5), (4, 9), (6, 10), (16, 0)))])
for name, x, y, w, h, rise in (('water flower', 28, 434, 4, 4, 8), ('water bud', 29, 438, 2, 2, 4)):
    model(name, 1, x, y, w, h, [('kHill', 0, 0, w * 8, h * 8, rise, 2, ((0, 0), (h * 8, 0)))], ((0, 0),))
# The beasts of the swamp: a round skull whose front falls from its brow to the water, the paws in front of it, the mouth between them.
def beast(brow, tall, foot, last, wide, paw, x0=0):
    back = ((0, tall * .3), (8, tall * .7), (brow, tall), (brow + tall, 0))
    side = ((brow, tall), (brow + tall - 6, 6), (last - 6, 6), (last, 0))
    return [('kRound', x0, 0, wide - x0, foot, 4, F, back)] + [('kRound', a, foot, a + paw, last, 2, F, side) for a in (x0, wide - x0 - paw)] \
        + [solid(((brow, tall), (brow + tall, 0)), x0 + paw, foot, wide - x0 - paw, last)]
model('beast', 1, 17, 402, 6, 10, beast(31, 34, 56, 80, 48, 16), ((0, 0),))
model('great beast', 2, 34, 403, 8, 11, beast(44, 32, 68, 88, 64, 24), ((0, 0),))
model('serpent', 1, 96, 433, 4, 8, [('kRound', 0, 0, 32, 42, 4, F, ((0, 5), (6, 11), (26, 16), (42, 0))), ('kRound', 8, 42, 24, 64, 2, F, ((42, 6), (50, 6), (56, 0)))], ((0, 0),))
model('crowned flower', 1, 35, 409, 6, 5, [('kHill', 0, 0, 48, 40, 9, 2, ((0, 0), (40, 0)))], ((0, 0),))
model('rune flower', 1, 36, 424, 4, 4, [('kHill', 0, 0, 32, 32, 8, 2, ((0, 0), (32, 0)))], ((0, 0), (9, 0)))
for name, x, y, h in (('rail', 35, 414, 6), ('rail 2', 40, 414, 6), ('rail end', 36, 432, 2), ('rail end 2', 39, 432, 2)):  # along the way to it
    model(name, 1, x, y, 1, h, [solid(((0, 5), (h * 8 - 5, 5), (h * 8, 0)))], ())
# Stone guards at the ends of the bridge in front of Ganon's Tower: two paws and a round body behind them.
model('guard', 1, 228, 9, 2, 3, [solid(((13, 7), (15, 7), (22, 0)), 0, 13, 4, 24), solid(((13, 7), (15, 7), (22, 0)), 12, 13, 16, 24), ('kRound', 1, 0, 15, 24, 4, F, ((0, 9), (4, 15), (6, 16), (8, 14.5), (20.5, 1), (21.5, 0)))], ((0, 0), (0, 23)))
model('jar', 0, 92, 296, 2, 3, [solid(((0, 11), (9, 13), (24, -1)), bulge=3)], ((0, 0), (15, 0)))

# Buildings, found by their place. `place` = parts as above; everything of the drawing they leave out stays on the ground.
def mirror(parts, wide, only=None): return parts + [(k, wide - x1, y0, wide - x0, y1, b, s, p) for k, x0, y0, x1, y1, b, s, p in parts]
def place(name, k, x, y, w, h, parts, side): M.append((name, k, x, y, w, h, parts, (), side))  # side: x, y, width of a piece of front wall for the walls at the sides

# Ice palace: a platform around a yard, four shrines on it, the entrance in the yard. Drawing: pixels from cell 385,417.
Y = 14
def flat(y0, y1): return ((y0, Y), (y1 - Y, Y), (y1, 0))
shrine = lambda x, y, base: [solid(((y, base + 24), (y + 17, base + 24), (y + 41, base)), x, y, x + 30, y + 40)]
ice = [solid(((0, 0),), 0, 0, 0, 0)] + shrine(105, 119, Y) + shrine(169, 87, Y) + shrine(233, 119, Y) + shrine(169, 265, Y) \
    + [solid(((168, 22), (186, 22), (208, 0)), 169, 168, 200, 208)] \
    + [solid(flat(0, 159), 166, 73, 201, 159), solid(flat(0, 191), 86, 73, 166, 191), solid(flat(0, 191), 201, 73, 282, 191),
       solid(flat(0, 303.5), 57, 73, 86, 304), solid(flat(0, 303.5), 282, 73, 311, 304),
       solid(flat(0, 319.5), 161, 257, 207, 320), solid(flat(0, 303.5), 86, 265, 161, 304), solid(flat(0, 303.5), 207, 265, 282, 304)]
place('ice palace', 1, 385, 417, 40, 41, ice[1:], (100, 191 - 14, 32))

# Palace of darkness, the big one in the north east.
H, C = 50, 20
half = [solid(((58, H), (95, C), (98, C), (120, 0)), 0, 0, 15, 120), solid(((42, H), (48, H - 7), (95, C), (98, C), (120, 0)), 15, 0, 48, 120),
        solid(((74, H), (104, C), (155, C), (176, 0)), 48, 0, 64, 176), solid(((58, H), (64, H - 6), (111, C), (155, C), (176, 0)), 64, 0, 97, 176),
        solid(((58, H), (64, H - 6), (88, C), (155, C), (176, 0)), 97, 0, 112, 176)]
place('palace of darkness', 1, 476, 192, 30, 22, mirror(half, 240) + [solid(((58, H), (96, 16)), 112, 0, 128, 96)], (52, 156, 16))
H = 38
half = [solid(((90, H), (128, 0)), 0, 0, 14, 128), solid(((73, H), (79, H - 5), (128, 0)), 14, 0, 48, 128),
        solid(((90, H), (111, 20), (124, 20), (144, 0)), 48, 0, 96, 144)]
place('dark shrine', 1, 422, 246, 26, 18, mirror(half, 208) + [solid(((73, H), (79, H - 5), (80, 18), (98, 0)), 96, 0, 112, 98)], (52, 122, 8))

# The floodgate.
H, A = 26, 16
gate = [solid(((0, H), (108, H), (118, A)), 57, 54, 63, 118), solid(((0, H), (110, H), (128, 8)), 63, 54, 97, 128), solid(((0, H), (108, H), (118, A)), 97, 54, 104, 118),
        solid(((0, A), (172, A), (188, 0)), 49, 48, 64, 192), solid(((0, A), (172, A), (188, 0)), 97, 48, 112, 192), solid(((0, A), (100, A)), 49, 48, 112, 60)]
for k in (0, 1): place('floodgate %d' % k, k, 230, 464, 16, 24, gate, (66, 104, 8))

# Eastern Palace: the temple with its four statues, seen from the front.
H = 37
half = [solid(((43, H), (64, 16), (96, 16), (112, 0)), 0, 0, 14, 112), solid(((27, H), (32, H - 4), (80, 0)), 14, 0, 50, 80), solid(((43, H), (80, 0)), 50, 0, 62, 80),
        solid(((27, H), (32, H - 4), (80, 0)), 62, 0, 98, 80), solid(((43, H), (64, 16), (112, 16), (136, 8), (144, 0)), 98, 0, 112, 144)]
place('temple', 0, 476, 192, 30, 18, mirror(half, 240) + [solid(((43, H), (72, 8)), 112, 0, 128, 72)], (50, 48, 12))
# The hut west of it.
H = 28
place('hut', 0, 410, 224, 10, 10, [solid(((35, H), (63, 0)), 0, 0, 16, 64), solid(((52, H), (80, 0)), 16, 0, 64, 80), solid(((35, H), (63, 0)), 64, 0, 80, 64)], (0, 38, 16))

# The way into the secret passage beside Hyrule Castle: two pillars, a flat roof, and between them the entrance, a little further back.
place('passage', 0, 280, 216, 4, 6, [solid(((21, 27), (48, 0)), 0, 0, 8, 48), solid(((21, 27), (24, 24), (24, 18), (40, 2), (46, 2), (48, 0)), 8, 0, 24, 48),
      solid(((21, 27), (48, 0)), 24, 0, 32, 48)], (0, 24, 8))
