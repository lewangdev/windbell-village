"""Windbell Village. Original pixel tiles drawn once at build time; RGB565 on Flash."""
from math import sqrt, sin, cos, pi
from random import Random
from pathlib import Path
from sys import argv

rng = Random(1947)
ri = rng.randint
pick = rng.choice
ink, plum, wood, oak, pine, straw, cream = (0x352d43, 0x533447, 0x804443, 0xab5940,
                                             0xd97b48, 0xfcb860, 0xffedb3)
trees = (0x163f47, 0x195455, 0x22705c, 0x288452, 0x56a94a, 0x92ca4a, 0xc9e761)
lawn = (0x4d9a4e, 0x6cb64d, 0x88c850, 0xa2d959, 0xb6df5b, 0xd6ec7d)
sand = (0xcc844d, 0xeda958, 0xf5bf6b, 0xffd684, 0xffdf96, 0xffe9a7)
pool = (0x235473, 0x207998, 0x2298b5, 0x31baca, 0x5cded3, 0x9df5da, 0xf3fff1)
grey = (0x433949, 0x67505c, 0x916966, 0xb38977, 0xdfad87, 0xffd894)
W, H = 240, 320
pixels = [[lawn[2]] * W for _ in range(H)]


def box(x, y, w, h, c):
    x0, x1 = max(x, 0), min(x + w, W)
    if x1 > x0:
        for yy in range(max(0, y), min(y + h, H)):
            pixels[yy][x0:x1] = [c] * (x1 - x0)


def oval(x, y, a, b, color):
    for dy in range(-b, b + 1):
        dx = round(a * sqrt(1 - (dy / (b + 0.36)) ** 2))
        box(x - dx, y + dy, dx * 2 + 1, 1, color)


def line(x, y, xx, yy, c, w=1):
    n = max(1, abs(xx-x), abs(yy-y))
    for i in range(n+1):
        box(x + round((xx-x)*i/n), y + round((yy-y)*i/n), w, w, c)


def board(x, y, w, h, outline=plum, dark=wood, light=pine, sheen=straw):
    box(x, y, w, h, outline)
    box(x+1, y+1, w-2, h-2, dark)
    box(x+1, y+1, w-3, h-3, light)
    box(x+1, y+1, w-3, 1, sheen)


def tuft(x, y, pal=lawn):
    box(x-2, y+1, 6, 1, pal[1])
    box(x-1, y, 4, 2, pal[0])
    box(x-2, y-2, 1, 2, pal[4])
    box(x+1, y-3, 1, 4, pal[4])
    box(x+3, y-1, 1, 1, pal[4])


def flower(x, y, kind=0):
    a, b = [(0xf44f41, 0xffae68), (0xfff7c8, 0xffffff), (0xf891ae, 0xffd9e0),
            (0xffb834, 0xffef66), (0x9279cb, 0xe9b4ee)][kind]
    box(x, y, 1, 4, trees[2])
    box(x-2, y+2, 5, 1, trees[2])
    box(x-2, y+1, 2, 1, trees[4])
    box(x+2, y, 1, 2, trees[5])
    box(x-2, y-1, 5, 2, a)
    box(x-1, y-2, 3, 4, a)
    box(x-1, y-2, 2, 1, b)
    box(x-2, y-1, 1, 1, b)
    box(x, y-1, 1, 1, 0xffec55 if kind != 1 else 0xff9425)


def path():
    # No runtime terrain synthesis. A network of overlapping tracks.
    for y in range(H):
        for x in range(W):
            d = min(abs(x-120 - 2*sin(y*.14)) - (17 if y < 120 else 21),
                    abs(y-158 - 4*cos(x*.06)) - 18 + max(0, 40-x, x-196),
                    abs(x-53)-19 + max(0, 96-y, y-157),
                    abs(x-185)-17 + max(0, 91-y, y-155),
                    abs(y-144)-17 + max(0, 65-x, x-175))
            d += round(1.6*sin(x*.32+y*.19) + 1.35*cos(x*.19-y*.26)) + ri(-1, 1)
            if d <= 0:
                pixels[y][x] = sand[3 if d < -4 else 2 if d < -1 else 1]
            elif d < 3:
                pixels[y][x] = lawn[1]
    for _ in range(920):
        x, y = ri(0,239), ri(0,319)
        c = pixels[y][x]
        if c in lawn:
            oval(x, y, ri(1,6), ri(1,2), pick(lawn[1:4]))
            if ri(0,2) == 0:
                tuft(x,y)
        elif c == sand[3]:
            box(x,y,ri(1,5),1,pick(sand[2:6]))
    for _ in range(116):
        x, y = ri(0,239), ri(0,319)
        if pixels[y][x] == sand[3]:
            a = ri(2,5)
            oval(x, y, a, 2, sand[1])
            oval(x, y-1, a, 1, sand[4])
            box(x-a+1, y-2, a, 1, sand[5])


def tuftball(x, y, w, h, pal=trees):
    # Stacked, scalloped clusters, dark undersides and sunlit north edges.
    oval(x, y+1, w+1, h+1, pal[0])
    oval(x, y, w+1, h, pal[1])
    oval(x-1, y-2, w, h-1, pal[2])
    for t in range(3):
        for i in range(8):
            xx = x + round((w-2-t)*cos(i*.79)) - 1
            yy = y + round((h-2-t)*sin(i*.79)) - 1 - t*2
            oval(xx, yy, 3, 3, pal[2+t])
        oval(x-1, y-2-t*2, w-2, h-2, pal[2+t])
    for _ in range(w*2):
        pitch = ri(-w+2,w-3)
        py = ri(-h-2, 0)
        if pitch*pitch/(w*w) + ((py+2)/h)**2 > 1:
            continue
        color = pal[pick([3,4,5,5,6]) if py < -3 else pick([2,3,4])]
        box(x+pitch, y+py-2, 3, 2, color)
        box(x+pitch+2, y+py-3, 2, 1, color)


def shrub(x, y, size=10, blossoms=False):
    oval(x+2,y-1,size+4,4,trees[2])
    tuftball(x,y-size//2,size,size//2+2)
    if blossoms:
        for i in range(5):
            flower(x+ri(-size+1,size-1),y-ri(4,size+2),pick([1,2,3]))


def tree(x, y, apple=False):
    oval(x+4, y, 26, 8, trees[2])
    oval(x+3, y, 16, 5, trees[1])
    for direction in (-1,1):
        line(x,y-9,x+direction*11,y-1,ink,4)
        line(x,y-9,x+direction*10,y-1,wood,3)
    board(x-7,y-36,15,37,ink,plum,wood,wood)
    box(x-4,y-14,3,13,oak)
    line(x+1,y-15,x-1,y-5,plum,2)
    oval(x, y-34, 26, 20, trees[0])
    for xx,yy,r in [(0,-19,13),(-15,-24,12),(15,-25,12),(-20,-36,11),(0,-32,13),
                    (18,-38,12),(-10,-45,13),(7,-47,13),(0,-56,11)]:
        tuftball(x+xx,y+yy,r,r-3)
    if apple:
        for dx, dy in [(-13,-33),(4,-51),(17,-27),(-2,-23),(13,-40)]:
            oval(x+dx,y+dy,3,3,0x9e303b)
            oval(x+dx-1,y+dy-1,2,2,0xee4831)
            box(x+dx-2,y+dy-2,2,1,cream)
            box(x+dx,y+dy-5,1,3,ink)


def fence(x,y,n):
    for dy in (-12,-6):
        board(x,y+dy,n*14,5)
    for i in range(n+1):
        u = x+i*14
        board(u-3,y-17,7,18)
        box(u-2,y-18,5,2,wood)
        box(u-2,y-17,5,2,straw)
        box(u-1,y-11,2,2,wood)
        box(u-1,y-5,2,1,wood)
        tuft(u+3,y)


def river():
    for x in range(240):
        a = 215 + round(3*sin(x*.10) + 2*cos(x*.24))
        b = 264 + round(4*sin(x*.07) + 3*cos(x*.21))
        for y in range(a-9,b+4):
            t = min(y-a, b-y)
            if t < -2 and y < a:
                c = grey[1+((x+4*((y-a)//4))//9)%3] if y>a-8 else lawn[0]
            elif t <= 2:
                c = pool[0] if y < a+3 else trees[2]
            elif t <= 5:
                c = pool[1] if y < a+6 else pool[5]
            else:
                c = pool[2] if t<11 else pool[3]
            pixels[y][x] = c
        box(x,a-12,1,3,lawn[2])
        if x%4 == 0:
            box(x,a-10,ri(1,5),ri(2,5),trees[3])
            box(x,b+1,ri(1,6),ri(2,4),lawn[4])
    for _ in range(116):
        x,y = ri(0,239),ri(213,263)
        if pixels[y][x] in pool[2:5]:
            box(x,y,ri(2,10),1,pick(pool[2:6]))
    for x,y in [(22,237),(34,243),(191,224),(201,233),(179,249),(54,225)]:
        oval(x,y+1,6,3,pool[1])
        oval(x,y,6,3,trees[3])
        oval(x,y-1,5,2,lawn[2])
        line(x,y,x+5,y-2,trees[3])
        if x%2:
            flower(x,y-3,2)
    for x,y in [(0,252),(68,263),(226,255),(77,220),(156,220),(210,267),(33,267)]:
        oval(x,y+1,10,4,pool[4])
        oval(x,y-1,8,5,ink)
        oval(x-1,y-3,7,4,grey[2])
        oval(x-2,y-5,5,2,grey[4])
        box(x-6,y-5,6,1,grey[5])
    # Oak footbridge, with posts and pegs.
    box(91,213,62,52,pool[1])
    box(92,206,56,66,ink)
    for i in range(11):
        y = 206+i*6
        board(93,y,54,7,plum,oak,pick([0xdd8849,0xee9e57]),0xffcf7b)
        for j in range(2):
            box(ri(100,129),y+ri(2,4),ri(4,11),1,pick([straw,0xc77141]))
        for x in (100,138):
            box(x,y+2,2,2,wood)
    for x in (95,145):
        board(x-3,198,7,71,ink,wood,oak,pine)
        for y in (204,225,247,268):
            board(x-5,y-14,11,17,ink,wood,pine,straw)
            board(x-6,y-15,13,9,ink,oak,straw,cream)
            box(x-3,y-12,6,2,pine)
            box(x-1,y-12,2,1,straw)


def window(x, y):
    for i in (-1,1):
        board(x+9*i-2,y-9,6,18,plum,wood,oak,pine)
        for row in range(4):
            box(x+9*i-1,y+row*4-7,3,1,pine)
    board(x-8,y-11,17,20,plum,wood,oak,pine)
    box(x-6,y-9,13,16,ink)
    for col in (-5,1):
        for row in (-8,0):
            box(x+col,y+row,5,6,0xe37c36)
            box(x+col,y+row+1,5,5,0xffc649)
            box(x+col,y+row+3,4,3,0xffef8b)
            box(x+col,y+row+2,2,2,cream)
    board(x-11,y+7,23,5)
    board(x-9,y+10,19,7,plum,wood,oak,pine)
    for u in range(-9,10,3):
        oval(x+u,y+8,3,2,trees[2])
    for u in range(-8,9,4):
        flower(x+u,y+ri(4,7),pick([0,1,2]))


def house(x, y, blue=False):
    # x = door center, y = doorstep. Clay shingles and a half-timbered gable.
    tile = ([0x272d4c,0x2d4762,0x2f6978,0x358994,0x45acac,0x69c7b8,0xa4e4bc] if blue
            else [0x622e42,0x893548,0xb3433f,0xd44b36,0xf76a36,0xff9649,0xffbe63])
    oval(x+3,y+1,45,9,trees[2])
    box(x-41,y-52,83,53,ink)
    box(x-39,y-48,79,46,0xd28b5b)
    box(x-38,y-38,74,32,0xffd899)
    box(x-36,y-35,70,26,cream)
    for i in range(27):
        box(x+ri(-36,30),y-ri(7,35),ri(2,6),ri(1,2),0xf9c082)
    for i in range(10):
        board(x-41+i*8,y-6,10,7,grey[0],grey[1],grey[3],grey[4])
    for i in (-39,-13,13,39):
        board(x+i-2,y-45,6,41,plum,wood,oak,pine)
    for side in (-1,1):
        window(x+side*26,y-23)
    # Curved cottage door, inset boards, brass hinges and diamond glass.
    for i,c in enumerate([ink,wood,straw,plum,ink,oak]):
        oval(x,y-24,12-i,11-i,c)
        box(x-12+i,y-24,25-i*2,25,c)
    for xx in (-6,-2,2,6):
        box(x+xx,y-25,1,23,wood)
        box(x+xx+1,y-23,1,18,pine)
    for yy in (-18,-7):
        box(x-8,y+yy,6,2,plum)
        box(x-7,y+yy,1,1,straw)
    oval(x+5,y-12,2,2,plum)
    oval(x+5,y-13,1,1,straw)
    for v in range(-5,6):
        i = 5-abs(v)
        box(x-i,y-24+v,2*i+1,1,plum)
        if i >= 2:
            box(x-i+2,y-24+v,2*i-3,1,0xffdc60)
    for j in range(3):
        board(x-12-j*2,y+j*3,25+4*j,5,grey[1],grey[2],grey[4],grey[5])
    for side in (-44,43):
        board(x+side-2,y-44,6,13,ink,plum,wood,oak)
    # Overhanging eave and individually staggered tiles.
    board(x-49,y-47,99,9,ink,wood,oak,pine)
    for yy in range(35,-1,-1):
        row = yy//6
        inset = (35-yy)//4
        for xx in range(-48+inset,49-inset):
            u = (xx + 4*row)%9
            t = (yy + (1 if u in (0,8) else 0))%6
            color = (0,2,3,4,4,3)[t] if u != 0 else 1
            if color>1:
                color += ((xx+4*row)//9*17+row*3)%5 == 1
                color += t==4 and u in (2,3)
            if yy < 4: color = max(1,color-1)
            box(x+xx,y-44-yy,1,1,tile[color])
    for d in (-1,1):
        line(x+d*47-1,y-45,x+d*39-1,y-79,ink,3)
        line(x+d*46,y-45,x+d*38,y-79,tile[5])
    for n in range(-4,5):
        board(x+n*9-5,y-84,11,7,ink,tile[2],tile[4],tile[6])
    # Little chimney stack.
    cx=x-26
    board(cx-6,y-94,14,24,plum,grey[2],grey[3],grey[4])
    for i in range(5):
        box(cx-5,y-91+4*i,11,1,grey[1])
        box(cx-4+(i%2)*6,y-90+4*i,1,3,grey[2])
    board(cx-8,y-95,18,7,ink,grey[2],grey[4],grey[5])
    # Projecting gable and round attic window.
    for dy in range(26):
        r=round(dy*.87)
        box(x-r,y-68+dy,2*r+1,1,cream if dy>11 else straw)
    board(x-21,y-46,43,6)
    for d in (-1,1):
        line(x-3,y-72,x+d*24-3,y-47,ink,7)
        line(x-2,y-71,x+d*24-2,y-46,tile[2],5)
        line(x-1,y-71,x+d*24-1,y-46,tile[5],3)
        line(x,y-71,x+d*24,y-46,tile[6])
    for r,c in [(8,ink),(7,oak),(6,straw),(5,plum),(4,0xffc448)]:
        oval(x,y-52,r,r,c)
    box(x-4,y-51,9,1,wood)
    box(x,y-56,1,9,wood)
    box(x-2,y-54,2,2,cream)
    # Copper bell above the door.
    line(x,y-40,x,y-37,ink)
    oval(x,y-36,3,3,plum)
    oval(x,y-36,2,2,straw)
    box(x-4,y-35,9,2,wood)
    box(x-3,y-35,7,1,cream)
    box(x,y-33,2,2,straw)


def sign(x,y):
    oval(x+2,y+1,11,3,trees[3])
    board(x-3,y-27,7,28)
    for dy in range(-6,7):
        a = 16-abs(dy)
        box(x-13,y-19+dy,14+a,1,plum if abs(dy)==6 else oak)
        if abs(dy)<6:
            box(x-12,y-20+dy,11+a,1,straw if dy==-5 else pine)
    box(x-8,y-21,13,3,wood)
    for i in range(-4,5):
        box(x+6-abs(i),y-20+i,2,1,cream)
    box(x-7,y-21,12,2,cream)
    for u in (-8,4):
        tuft(x+u,y)


def landscape():
    path()
    for i in range(100):
        x,y=ri(0,239),ri(7,318)
        if pixels[y][x] in lawn:
            for j in range(ri(2,5)):
                flower(x+ri(-6,6),y+ri(-4,4),pick([0,1,1,2,3,4]))
    river()
    # Wooded stairs behind the village.
    for j in range(7):
        board(101,24+j*5,39,6,trees[1],trees[2],0x99a468,0xd4cd83)
    for x in range(-5,253,28):
        tree(x,ri(16,35),x%3==0)
    for x in (7,48,90,154,206,233):
        tree(x,ri(46,71))
    for y in range(50,100,10):
        shrub(98,y,10)
        shrub(146,y,11)
    house(52,111)
    house(188,102,True)
    # Wind-bells and triangular bunting between the eaves.
    for i in range(56):
        dy = int(8*sin(pi*i/56))
        box(92+i,53+dy,1,2,plum)
        if i%9 == 5:
            c=pick([0xf65043,0xffbd3d,0x46d6c7,0xff8455,cream])
            for j in range(8):
                hh = 3-j//2
                box(92+i-hh,55+j+dy,hh*2+1,1,c)
            box(90+i,55+dy,5,1,cream)
    for x,y in [(7,115),(21,117),(85,115),(96,112),(154,108),(221,108),(235,114)]:
        shrub(x,y,11,True)
    fence(-2,143,2)
    fence(211,138,2)
    tree(-8,160,True)
    tree(246,171,True)
    fence(12,198,4)
    fence(174,195,4)
    for x,y in [(3,203),(48,205),(61,204),(186,203),(200,206),(237,204)]:
        shrub(x,y,10,True)
    sign(76,197)
    tree(10,214,True)
    tree(235,219)
    for x in [37,84,153,205]:
        for dx in (-5,1,6):
            flower(x+dx,ri(197,203),pick([0,1,2,3]))
    for x in [14,33,54,174,195,209,229]:
        shrub(x,282+ri(0,7),ri(8,13),True)
    fence(30,302,4)
    fence(157,307,5)
    tree(8,319)
    tree(235,318,True)
    for x in [7,49,189,239]:
        tree(x,353,True)
    for x in (65,76,154,169,179):
        shrub(x,324,12,True)
    return pixels


def tile(rows, inkmap):
    assert len(set(map(len, rows))) == 1
    return [[inkmap.get(p,-1) for p in row] for row in rows]


def extras():
    colors = dict(k=ink, d=plum, w=0xfff8ce, h=0xffffff, s=0xf7ce8a, o=0xfc8d26, r=0xe93c35,
                  b=0x56939a, t=0x67e5e7, y=0xffe859, m=0x91eee6, u=0xfff3ae,
                  f=0xffa34e, g=0x7dcb70, a=0x513a49, c=0xff6439, p=0xff95aa, l=0x409699)
    result = {}

    def asset(name, *rows):
        result[name] = tile([s.ljust(max(map(len, rows)),'.') for s in rows], colors)
    asset('hen0', '.........kk.k','........krrkrk','.......krrcrrk','..kk...kwwwwk',
          '.khwk.khhwhwhk','kwshkkhhwwwkwk','kwwwhhhwwwskokk','.kwwhhhwwwwkoo',
          '..khwwwwwwsrk','..kswwwwssrkk','...kssssssk','....kkkkkk','....o...o',
          '...oo...oo')
    asset('hen1', '.kk','khwk', 'kwshkkk','.kwshhhkk','..khhhhhwk..kk',
          '..khhwwwhwkkcrk','..khwwwwhwhwrrk','..kswwwwwshwwwk','...kssssswwwwkwk',
          '....kkkkkswwssok','....o...okkrrko','...oo...ookkk.o')
    asset('butterfly0','kk.....kk','kwwk.kwwk','kypwkwwyk','.kcwkwwk','..kkakk',
          '.kpykypk','.kkk.kkk')
    asset('butterfly1','...k.k','..kwkwk','..kykyk','..kpkk','...kak','...kyk','...kkk')
    asset('dust0','...uuuu','..uwwwwu','uwwhwsswu','swwws.ssu','.sss')
    asset('dust1','...w','..wwu','...u')
    asset('puff0','..www','.wwwww','..wuw')
    asset('puff1','...www','..whhww','.wwhhwwww','wwwwwwwww','.uwwwwwu','..uuuuu')
    asset('puff2','.....w','..wwwww','.wwwwwwww','wwwwwwwwww','..wwwwww')
    asset('star','....o','...oyo','..oyyyo','ooyyhyyoo','.oyyyyyo','..oyyyo','..oyoyo','.oo...oo')
    asset('twinkle','...h','...h','..whw','hhhhhhh','..whw','...h','...h')
    asset('wave0','...mmmm','mm.....mm')
    asset('wave1','..wwww','mm....mmm')
    asset('wave2','..mm','....mm')
    asset('alarm','..dd','.dyyd','.dyd','.dyd','dd','dd')
    asset('shadow','....aaaaaaaaaaaaaa','..aaaaaaaaaaaaaaaaaa','aaaaaaaaaaaaaaaaaaaaaa',
          '..aaaaaaaaaaaaaaaaaa','....aaaaaaaaaaaaaa')
    for i in range(6):
        asset('cell'+str(i),'k'*19,'k'+'w'*17+'k',*(['kw'+'g'*3*i+'a'*3*(5-i)+'wkkk']*5),
              'k'+'w'*17+'k','k'*19)
    return result


def export(atlas):
    def panel(c):
        if c < 0:
            return 0
        d = ((c >> 8) & 0xf800) | ((c >> 5) & 0x7e0) | ((c >> 3) & 31)
        return (d >> 8) | ((d & 255) << 8)

    with open('main/village_art.inc','w') as f:
        print('// Generated by tools/village_art.py. Each immutable row is in LCD wire order.',file=f)
        for name, rows in atlas.items():
            assert all(len(row) == len(rows[0]) for row in rows)
            print('static const uint16_t data_%s[] = {' % name,file=f)
            for row in rows:
                print(','.join('0x%04x' % panel(c) for c in row)+',',file=f)
            print('};',file=f)
            if name != 'map':
                print('static const image_t art_%s = {%d,%d,data_%s};' % (name,len(rows[0]),len(rows),name),file=f)


if __name__ == '__main__':
    from villager import sprites
    atlas = dict(map=landscape(), **sprites(), **extras())
    export(atlas)
    if '--check' in argv:
        for y,row in enumerate(atlas['right0']):
            for x,v in enumerate(row):
                if v>=0:
                    pixels[120+y][92+x]=v
        with open('build/town.ppm','wb') as f:
            f.write(b'P6 240 320 255\n')
            for row in pixels:
                for c in row:
                    f.write(c.to_bytes(3,'big'))
