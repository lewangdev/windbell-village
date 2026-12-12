#pragma once
#include "village.h"

#define SCENE_W 240
#define SCENE_H 320
typedef struct { int w, h; const uint16_t *data; } image_t;
typedef struct { const image_t *art; int16_t x, y; bool flip; } layer_t;
typedef struct { layer_t items[36]; } scene_t;
typedef struct { int x0, y0, x1, y1; } region_t;

void scene_prepare(scene_t *scene, const village_t *v, int battery_percent);
// The same renderer feeds the LCD and the offline animation. Buffer holds
// SCENE_W * rows RGB565 words. Rectangle right/bottom edges are exclusive.
void scene_draw(const scene_t *scene, uint16_t *out, int y, int rows);
bool scene_update(const scene_t *old, const scene_t *scene, uint16_t *out,
                  int y, int rows, region_t *r);
