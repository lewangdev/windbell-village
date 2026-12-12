#include "paint.h"
#include "bsp_display_rounding.h"
#include <string.h>
#include "village_art.inc"

static int smaller(int a, int b) { return a < b ? a : b; }
static int larger(int a, int b) { return a > b ? a : b; }
static const int wave[] = {0,3,6,7,8,7,6,3,0,-3,-6,-7,-8,-7,-6,-3};
static const image_t *const run[][4] = {
    {&art_front0, &art_front1, &art_front2, &art_front3},
    {&art_back0, &art_back1, &art_back2, &art_back3},
    {&art_right0, &art_right1, &art_right2, &art_right3},
};
static const image_t *const cells[] = {
    &art_cell0, &art_cell1, &art_cell2, &art_cell3, &art_cell4, &art_cell5
};

static void place(scene_t *s, int i, const image_t *art, int x, int y, bool flip)
{
    s->items[i] = (layer_t){art,x,y,flip};
}

static void village_life(scene_t *s, unsigned t)
{
    static const image_t *const ripples[] = {&art_wave0,&art_wave1,&art_wave2};
    for (int i = 0; i < 8; ++i) {
        int phase = (t/75 + i*23) % 92;
        int x = (i<4 ? -9 : 150) + phase, y = 224 + (i*11)%30;
        if (phase < 4 || phase > 84) continue;
        place(s,i,ripples[(phase/8)%3],x,y,false);
    }
    for (int i = 0; i < 4; ++i) {
        int phase = (t/80 + i*11) % 28;
        if (phase < 7)
            place(s,8+i,&art_twinkle,15+i*61+(i>1?27:0),226+(i*19)%29,false);
    }
    for (int i = 0; i < 2; ++i) {
        int phase = (t/105 + 8*i)%16;
        if (phase < 14)
            place(s,12+i,phase < 4 ? &art_puff0 : phase<10 ? &art_puff1 : &art_puff2,
                  24+phase/3,13-phase,false);
    }
    // Hen walks a few steps at a time, then pecks among the flowers.
    int p = (t/100)%100;
    int d = p < 50 ? p : 99-p;
    int x = 158 + smaller(30,d);
    bool peck = d > 31 && (d%8)<4;
    place(s,14,peck ? &art_hen1 : &art_hen0,x,171+(peck?2:d<30?p%2:0),p>=50);
    for (int i=0; i<2; ++i) {
        unsigned k = t/76 + i*13;
        place(s,15+i,k%3 ? &art_butterfly0 : &art_butterfly1,
              (i?154:26)+wave[(k/3)&15], (i?287:134)+wave[(k+4)&15]/2+wave[(k/6)&15],i);
    }
}

static void courier(scene_t *s, const village_t *v)
{
    int x=v->x, y=v->y, side=v->direction, ms=(int)v->reaction_ms;
    bool flip=v->facing==FACING_LEFT;
    const image_t *pose = run[flip ? FACING_RIGHT : v->facing][v->distance/5000];
    if (v->resting) {
        pose = v->time_ms%2840 < 145 ? &art_blink : &art_front0;
        flip=false;
    }
    int dx=0, dy=0;
    if (v->reaction!=WALK) {
        flip = side<0;
        if (v->reaction==STUMBLE) {
            pose = ms<440 ? &art_wobble : &art_front0;
            dx = wave[(ms/36)&15] * side / 2;
            if (ms<400) place(s,22,&art_alarm,x+side*15,y-48,false);
        } else if (ms<170) {
            pose=&art_wobble;
            dx=-side*ms/45;
            place(s,22,&art_alarm,x+side*15,y-48,false);
        } else if (ms<345) {
            pose=&art_trip;
            dx=side*(ms-220)/16;
            dy=-wave[(ms-170)/22]/2;
        } else {
            dx=side*smaller(7,(1780-ms)/65);
            pose=ms<1000 ? &art_down : ms<1510 ? &art_sit : ms<1660 ? &art_blink : &art_front0;
            if (ms<480) dy=-wave[(ms-345)/17]/3;
            if (ms<690) {
                int spread=(ms-345)/17;
                for(int j=0;j<4;++j) {
                    int sign = j<2 ? -1 : 1;
                    place(s,23+j,ms<530 ? &art_dust0 : &art_dust1,
                          x+dx-4+sign*(12+spread+(j%2)*7),y-5-spread*(1+j%2)/2,j%2);
                }
            }
            if (ms>420 && ms<1500) {
                for (int j=0;j<3;++j) {
                    int k=(ms/48+5*j)&15;
                    place(s,27+j, (k&3)==0 ? &art_twinkle : &art_star,
                          x+dx+(ms<1000?12*side:0)+wave[k]*3/2-4,
                          y-(ms<1000?42:47)+wave[(k+4)&15]/3,false);
                }
            }
        }
    }
    place(s,17,&art_shadow,x+dx-11,y-2,false);
    if (pose==&art_down) {
        place(s,18,&art_shadow,x+dx-20,y-2,false);
        place(s,19,&art_shadow,x+dx-2,y-2,false);
    }
    place(s,20,pose,x+dx-28,y+dy-45,flip);
}

void scene_prepare(scene_t *s, const village_t *v, int battery)
{
    *s=(scene_t){0};
    village_life(s,v->time_ms);
    courier(s,v);
    if (battery>=0) place(s,30,cells[smaller(5,(battery+19)/20)],200,9,false);
}

static void paint(const scene_t *s, uint16_t *out, region_t r)
{
    int width=r.x1-r.x0;
    for(int row=r.y0;row<r.y1;++row)
        memcpy(out+(row-r.y0)*width, data_map+row*SCENE_W+r.x0, width*sizeof(*out));
    for(unsigned i=0; i<sizeof(s->items)/sizeof(s->items[0]); ++i) {
        const layer_t l = s->items[i];
        if(!l.art) continue;
        int w=l.art->w;
        int x0=larger(l.x,r.x0), x1=smaller(l.x+w,r.x1);
        int y0=larger(l.y,r.y0), y1=smaller(l.y+l.art->h,r.y1);
        if(x0>=x1 || y0>=y1) continue;
        for(int y=y0;y<y1;++y) {
            uint16_t *dst=out+(y-r.y0)*width;
            const uint16_t *src=l.art->data+(y-l.y)*w;
            for(int x=x0; x<x1; ++x) {
                uint16_t pixel = src[l.flip ? w-1-(x-l.x) : x-l.x];
                if(pixel) dst[x-r.x0]=pixel;
            }
        }
    }
    for(int y=r.y0;y<r.y1;++y) {
        if(y>=30 && y<SCENE_H-30) continue;
        int32_t a,b;
        if(bsp_display_rounded_row_span(y,SCENE_W,SCENE_H,30,&a,&b)) {
            uint16_t *dst=out+(y-r.y0)*width;
            for(int x=r.x0;x<smaller(a,r.x1);++x) dst[x-r.x0]=0;
            for(int x=larger(b+1,r.x0);x<r.x1;++x) dst[x-r.x0]=0;
        }
    }
}

void scene_draw(const scene_t *s, uint16_t *out, int y, int rows)
{
    paint(s,out,(region_t){0,y,SCENE_W,y+rows});
}

// Include the previous footprint as well, so a sprite can't leave a trail.
static void include(region_t *r, const layer_t *l, int first, int end)
{
    if (!l->art || l->y>=end || l->y+l->art->h<=first) return;
    r->x0=smaller(r->x0,larger(0,l->x));
    r->x1=larger(r->x1,smaller(SCENE_W,l->x+l->art->w));
    r->y0=smaller(r->y0,larger(first,l->y));
    r->y1=larger(r->y1,smaller(end,l->y+l->art->h));
}

bool scene_update(const scene_t *old, const scene_t *s, uint16_t *out,
                  int y, int rows, region_t *r)
{
    *r=(region_t){0,y,SCENE_W,y+rows};
    if(old) {
        *r=(region_t){SCENE_W,y+rows,0,y};
        for(unsigned i=0;i<sizeof(s->items)/sizeof(s->items[0]);++i) {
            const layer_t *a=&old->items[i], *b=&s->items[i];
            if(a->art==b->art && a->x==b->x && a->y==b->y && a->flip==b->flip) continue;
            include(r,a,y,y+rows);
            include(r,b,y,y+rows);
        }
        if(r->x0>=r->x1 || r->y0>=r->y1) return false;
        r->x0 &= ~1;
        r->x1 = (r->x1+1)&~1;
    }
    paint(s,out,*r);
    return true;
}
