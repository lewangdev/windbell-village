#include "paint.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static uint16_t lcd[SCENE_W * SCENE_H], complete[SCENE_W * SCENE_H];
static uint16_t strip[SCENE_W * 16];

int main(int argc, char **argv)
{
    int frames = argc > 1 && !strcmp(argv[1],"--stress") ? 7000 : 1800;
    unsigned long long words = 0;
    scene_t s, prev;
    village_t v;
    village_init(&v);
    for (int n=0; n<frames; ++n) {
        if (n%359==218) village_action(&v, REVERSE);
        if (n%281==60) village_action(&v, FASTER);
        if (n%302==23) village_shake(&v,-1);
        if (n%281==83) village_shake(&v,2);
        if (n%491==214) village_shake(&v,-2);
        if (n%609==210 || n%609==399) village_action(&v, REST);
        scene_prepare(&s, &v, ((n/47)*31)%113-7);
        scene_draw(&s, complete, 0, SCENE_H);
        for (int y=0; y<SCENE_H; y+=16) {
            region_t r;
            if (!scene_update(n ? &prev : NULL, &s, strip, y, 16, &r)) continue;
            assert(r.x0>=0 && r.x0<r.x1 && r.x1<=SCENE_W);
            assert(r.y0>=y && r.y0<r.y1 && r.y1<=y+16);
            assert(!(r.x0 & 1) && !(r.x1 & 1));
            int w=r.x1-r.x0;
            for (int i=r.y0; i<r.y1; ++i) {
                memcpy(lcd+i*SCENE_W+r.x0, strip+(i-r.y0)*w, w*sizeof(*lcd));
                words+=w;
            }
            assert(!scene_update(&s, &s, strip, y, 16, &r));
        }
        assert(!memcmp(lcd,complete,sizeof(lcd)));
        prev=s;
        village_tick(&v, (n%17==0) ? 34 : 20);
    }
    printf("Windbell Village: %d differential frames passed, %.2f%% LCD area per frame\n",
           frames, 100.0*words/(frames*SCENE_W*SCENE_H));
}
