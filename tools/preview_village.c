#include "paint.h"
#include <stdio.h>

static uint16_t frame[SCENE_W*SCENE_H];

int main(int argc, char **argv)
{
    (void)argv;
    village_t v;
    detector_t sensor = {0};
    scene_t s;
    village_init(&v);
    // Feed the real shake detector with synthetic readings at 50 Hz.
    for (int n=0; n<(argc==1?750:411); ++n) {
        int16_t accel[3]={0,0,-8192}, gyro[3]={0};
        if (n>=48 && n<52) accel[1]=-4100;
        if (n>=168 && n<174) gyro[2]=19840;
        if (n>=533 && n<539) accel[1]=9700;
        int g=detect_gesture(&sensor, n*20, accel, gyro);
        if(g) {
            village_shake(&v,g);
            fprintf(stderr,"frame %d: gesture %d, position %d,%d\n",n,g,v.x,v.y);
        }
        scene_prepare(&s,&v,78);
        scene_draw(&s,frame,0,SCENE_H);
        if (fwrite(frame, sizeof(frame), 1, stdout)!=1) return 1;
        village_tick(&v,20);
    }
}
