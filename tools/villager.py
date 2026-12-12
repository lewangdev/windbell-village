"""Windbell Village courier. The 56x48 cells share a ground line at row 45.

The palette, pixel clusters and articulated poses live here, entirely off-device.
Only the compiled sprites are needed at runtime. Negative pixels are transparent.
"""

INK = {
    '#': 0x241A36, 'q': 0x312544, 'n': 0x464066, 'p': 0x72648C,
    'b': 0x882040, 'r': 0xCD2840, 'R': 0xF34A42, 'C': 0xFF7B58, 'H': 0xFFB579,
    'o': 0xDC7352, 's': 0xFFB072, 'S': 0xFFDA92, '%': 0xF17963,
    'W': 0xFFFDE1, 'Y': 0xFFF391, 'y': 0xFFCC38, 'g': 0xF18A22, 'a': 0xB54925,
    'f': 0x11525D, 't': 0x087873, 'T': 0x19A78A, 'U': 0x5CE2AB, 'V': 0xA3FFCA,
    'c': 0x693143, 'l': 0xA55037, 'L': 0xD88241,
}


def stamp(cell, x, y, pixels, flip=False):
    """Place a block at its top left, or its top right when mirrored."""
    for dy, row in enumerate(pixels.strip().splitlines()):
        for dx, p in enumerate(row.strip()):
            if p != '.':
                ix, iy = x + (-dx if flip else dx), y + dy
                assert 0 <= ix < 56 and 0 <= iy < 48, (p, ix, iy)
                cell[iy][ix] = INK[p]


# The cap has a berry stem, a two-tone wool band and a yellow-pinned plume.
CAP = """
...........###.............
..........#Rb#.............
.......####rb######........
.....##CCHCCCCCRRRR##......
...##CHCCCCCRRRRRRRRR##....
..#CHHCCCRRRRRRRRRRRRrr#...
.#CHCCCRRRRRRRRRRRRRRrrr#..
.#CCRRRRRRRRRRRRRrrrrrrrb#.
#CRRRRRRRRRRRRrrrrrrrbbbb#.
#RRRRRRRRrrrrrbbbbbbbbbbb#.
#Rrrrrrrrbbbbbrrrrrrrbb##..
#rrbbbbbbrrrRRCCCCRRRr#....
.#bbrrRRRCCCrrrrrrrrrb#....
..##bbrrrrrbbbbbbbbbb#.....
....#################......
"""

PLUME = """
####...........
#VVU###........
.#VUUUT##......
.#UTTUUTT#.....
..##TTTUTT#....
....#ttTYTT#...
.....##ftYt#...
.......##fg#...
.........#a##..
........#yYYy#.
........#Yygga#
........#ygga#.
.........####..
"""

FACE = """
....#################....
..##nppnnnnnnnppppnnn##..
.#nnnnnnnqqqnnnnnnnnnqq#.
.#nnqqqnnnqqqnnnnqnnnqq#.
.#nqqqnqqnnqqqqnnqqqnqq#.
#qqqqnq#qqqnqqq#nq#qqqqq#
#qqqqq#o#qq#qqq#oo#qqqqq#
.#qqqq#ss##s###sss#qqqq#.
.##qq#sSSSSSSSSSSss#qq##.
#so#q#S###SSSSS###S#q#os#
#so#q#S#W#SSSSS#W#S#q#os#
.#ss##S###SSSSS###S##ss#.
..#q#sS#n#SSSSS#n#Ss#q#..
.#qq#s%%SSSSSSSSS%%s#qq#.
..##q#sSSSScScSSSSs#q##..
...##q#ssSSScSSSss#q##...
.....###osssssssso###....
........#########........
"""

PROFILE = """
....#################....
..##nnppnnnppppnnnnnn##..
.#nnnnnnnnnnnnnnnpnnnqq#.
.#nnnnnnnqqnnnnnnnnnnqq#.
#nnqqqnnnnnqqnnnqqnnqqqq#
#nqqnnnqqnnnqqnnqqqqqnnq#
.#qqqqnnnqnqqqqnq#qqq#qq#
.#nqqqqqqqq#qqqqqso##ss##
#qqqnqq###qq#qqq#SSSSSs#.
.#qqqq#sssoq#qq#SSS###s#.
..#qqq#sooos#qq#SSS#W#Ss#
.#qqqqq#ssos#q#SSSS###Ss#
#nqqqqqq###s##sSSSS#n#Ss#
.#qqqqqqq#sssS%%%SSSSSs#.
..##qqqqq#osSSSSSSSSSsc#.
....##qqq##ossSSSSSSss#..
......###..##osssssso#...
.............########....
"""

HAIR = """
....#################....
..##nnnnnnnnnnnnnnnnn##..
.#nnnnnnnnnnnnnnnnnnnqq#.
.#nnnnpppnnnpnnnnnnpnqq#.
#nnnppnnnnnnnnnnnnnppnnq#
#npnnnnnnnqqnnnnnnnnnqnq#
.#nnnnnqqnnnnnnnqqnnnqq#.
.#nqqnnnnnqqnnnnnnnnnqq#.
.#qqnnnqqnnnnnnqqnnqqqq#.
#sqnqqqqnnqqqqnnnqqqqnqs#
#so#qqqnnnnqqnqqqqnnq#os#
.#s#qqnnnqqqqnnnqqqqq#s#.
..#qqqqnnqqqqqqnnqqqqq#..
.#qqqqqqqqnnqqqqqqqqqqq#.
#nqqq#qqqqqqqqqqqqq#qqqn#
.###qqqq#qqqqqqq#qqqq###.
....###qqq#qqq#qqq###....
.......###.###.###.......
"""

TUNIC = """
....###########....
...#UTTTTTTTttf#...
..#UTTtttttttfTf#..
..#TTtUTTTTTtfTt#..
.#UTttTTTTTTtfTtf#.
.#Ttt#TTTTTTtf#tt#.
#Tttf#lllyylll#ttf#
#ttf#fcccYYcccf#tf#
#tf#ttTUTTTTttff#f#
#f#fTUUTTTTttttff##
##.#Ttttttttttff#..
....############...
"""

BAG = """
....######....
..##LLggLL##..
.#LlccccccLl#.
#LLLLLLLLLLLl#
#LgggLLLLLLll#
#LlllyYYylllc#
#cccclgglcccc#
#lLLlccccLLlc#
#lLLlLLLLlllc#
.#cllllllllc#.
..##########..
"""

SCARF = """
.#############.
#Yyyyyyyyyyyyg#
#gyYYyyyyygyga#
.#aggyyYYYyga#.
..#aagggggga#..
...#########...
"""

TAILS = (
    """
.....####.#####
...##YYyy#yyyg#
.##Yyygyyygga##
#yyggaaggga##..
.##aa######....
...##..........
""", """
.#####.........
#YYyyy####..###
.#yyYYyyyy##yy#
..#gggyyYyyggg#
..#aaggggyggga#
.##aa####aa###.
.####....##....
""", """
..##...........
##Yy##.....####
#yyYyy#####yyy#
.#ggyyyYYyyggg#
..#aggggggggaa#
.#aa###aaa####.
.###...###.....
""", """
..........#####
....######yyyy#
..##YYyyyyyggg#
##yyggggggaa##.
#ygaaaaaaa##...
.##a######.....
...#...........
""")

BOOT = """
.#####
.#nqq#
.#nnq#
#lllll#
#Lccc##
#llLl#
#Lccll#
#llccll#
.######
"""

BOOT_SHADE = BOOT.translate(str.maketrans('Llc', 'lcq'))

SLEEVE = """
..###..
.#UTT#.
#UTTt#.
#Ttttf#
#tf##f#
.##Ll#.
.#SSso#
.#sso#.
..###..
"""


def head(cell, x, y, facing, eyes='open', raised=False):
    stamp(cell, x-12, y+10, {'front': FACE, 'back': HAIR, 'right': PROFILE}[facing])
    offset = -2 if facing == 'right' else -1
    stamp(cell, x-12+offset, y, CAP)
    if facing == 'back':
        stamp(cell, x+16, y-2, PLUME, True)
    elif raised:
        stamp(cell, x-17+offset, y+2, """
#######........
#VUUUUU###.....
.#TTUTTTUT#....
..##fttTTYT#...
....####ftY#...
........#yYYy#.
........#Yygga#
........#ygga#.
.........####..
""")
    else:
        stamp(cell, x-17+offset, y-2, PLUME)
    if eyes == 'closed':
        for ex in (x-5, x+3):
            stamp(cell, ex, y+19, "SSS\nSSS\n###\nSSS")


def walk(facing, frame, blink=False):
    cell = [[-1] * 56 for _ in range(48)]
    side = facing == 'right'
    away = facing == 'back'
    stride = (0, 1, 0, -1)[frame]
    bob = abs(stride)
    x = 28 - (stride if not side else 0)
    if side:
        stamp(cell, 25 - stride * 6, 37 - max(0, stride), BOOT_SHADE)
        stamp(cell, 23 + stride * 6, 37 + min(0, stride), BOOT)
    else:
        stamp(cell, 27, 37 - max(0, stride*2), BOOT, True)
        stamp(cell, 29, 37 + min(0, stride*2), BOOT)
    if side:
        stamp(cell, 31 + stride * 4, 29 + bob, SLEEVE)
    stamp(cell, x-19, 29 + bob, TAILS[frame])
    stamp(cell, x-9, 29 + bob, TUNIC)
    if not side:
        stamp(cell, x-12, 29 + bob + stride*2, SLEEVE)
        stamp(cell, x+12, 29 + bob - stride*2, SLEEVE, True)
    if not away:
        stamp(cell, x-6, 29 + bob, """
........#Ll#
.......#Ll#.
......#Ll#..
.....#Ll#...
....#Ll#....
...#Ll#.....
..#Ll#......
.#Ll#.......
#Ll#........
""")
    if side:
        stamp(cell, x-12, 30 + bob, BAG)
        stamp(cell, x - 3 - stride * 7, 31 + bob, SLEEVE)
    if away:
        stamp(cell, x-7, 30 + bob, BAG)
    if not away:
        stamp(cell, x-7, 29 + bob, SCARF)
    head(cell, x, 4 + bob, facing, 'closed' if blink else 'open')
    return cell


# The hand and foot poses keep their outlines when the courier loses balance.
REACH = """
.........###.
........#SSs#
....####SSso#
..##UTtl#so#.
.#UTTttl#o#..
#UTTtttf##...
#Ttttff#.....
.#######.....
"""

HEEL = """
..###...
.#lLl#..
#clLll#.
#ccllc#.
#lcll#..
#lccl###
.#lllLnn#
..#llllq#
...#####
"""

FALLEN = """
.......######.........
....###UTTTTT#########
.###TYYTttTttttttflll#
.#ttTTYfllTttTUUttllc#
#UUttffflLTUTUTtttlcc#
#TttftfflLTTtttffflc##
#ttffffffltttffffff#..
#f##fffffllffftff##...
##..##ffffffffff#.....
......##########......
"""


def tipped(cell, x, y, sine, cosine, eyes):
    """Draw the head around the neck joint, angles in fixed point / 16."""
    source = [[-1] * 56 for _ in range(48)]
    head(source, 28, 4, 'front', raised=0 < sine < 16)
    if eyes == 'startled':
        stamp(source, 26, 27, "S###S\nS#c#S\ns###s")
    else:
        stamp(source, 22, 23, "S#SSS\nSS##S\nSSS##\nS##SS")
        stamp(source, 34, 23, "S#SSS\nSS##S\nSSS##\nS##SS", True)
        stamp(source, 26, 27, "SSSSS\nScccS\nsssss")
    for cy, row in enumerate(cell):
        for cx in range(len(row)):
            # Source anchor at the bottom of the chin.
            u = 28 + ((cx-x)*cosine + (cy-y)*sine + 8) // 16
            v = 31 + ((cy-y)*cosine - (cx-x)*sine + 8) // 16
            if 0 <= v < 48 and 0 <= u < 56 and source[v][u] >= 0:
                row[cx] = source[v][u]


def stumble(pose):
    cell = [[-1] * 56 for _ in range(48)]
    if pose == 'wobble':
        stamp(cell, 22, 37, BOOT)
        stamp(cell, 43, 32, HEEL, True)
        stamp(cell, 19, 28, TUNIC)
        stamp(cell, 10, 25, TAILS[1])
        stamp(cell, 19, 29, SCARF)
        stamp(cell, 21, 27, REACH, True)
        stamp(cell, 35, 26, REACH)
        tipped(cell, 29, 31, 3, 16, 'startled')
        # A one-pixel highlight gets lost in a shallow diagonal. Redraw it.
        stamp(cell, 25, 22, "###\n#W#\n###\n#n#\n%SS")
        stamp(cell, 28, 27, "S###S\nS#c#S\ns###s")
    elif pose == 'trip':
        stamp(cell, 13, 37, BOOT)
        stamp(cell, 6, 27, HEEL)
        stamp(cell, 10, 29, FALLEN)
        stamp(cell, 26, 32, REACH)
        stamp(cell, 16, 21, BAG)
        stamp(cell, 24, 29, SCARF)
        stamp(cell, 19, 35, SLEEVE)
        tipped(cell, 28, 33, 11, 12, 'shut')
    elif pose == 'down':
        stamp(cell, 3, 31, HEEL)
        stamp(cell, 1, 37, HEEL)
        stamp(cell, 6, 36, FALLEN)
        stamp(cell, 10, 28, BAG)
        stamp(cell, 18, 36, SCARF)
        stamp(cell, 21, 38, REACH)
        tipped(cell, 23, 32, 16, 0, 'shut')
        stamp(cell, 18, 38, REACH)
    else:  # sitting with both heels in front
        stamp(cell, 10, 33, TAILS[0])
        stamp(cell, 18, 33, TUNIC)
        stamp(cell, 15, 37, SLEEVE)
        stamp(cell, 35, 37, SLEEVE)
        stamp(cell, 21, 33, SCARF)
        stamp(cell, 20, 37, HEEL)
        stamp(cell, 36, 37, HEEL, True)
        tipped(cell, 28, 35, -2, 16, 'shut')
    return cell


def sprites():
    couriers = {f'{facing}{i}': walk(facing, i) for facing in ('front', 'back', 'right')
                for i in range(4)}
    for pose in ('wobble', 'trip', 'down', 'sit'):
        couriers[pose] = stumble(pose)
    couriers['blink'] = walk('front', 0, True)
    return couriers
