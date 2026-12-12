#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef enum { WALK, STUMBLE, FALL } reaction_t;
typedef enum { FACING_DOWN, FACING_UP, FACING_RIGHT, FACING_LEFT } facing_t;
typedef enum { FASTER, REVERSE, REST, DEMO_FALL } action_t;
typedef struct {
    uint32_t last_ms, start_ms, quiet_since, window_ms;
    int gravity[3], direction, taps, strong;
    bool ready, active, locked;
} detector_t;

// A positive/negative value indicates which way the courier loses balance.
// Magnitude 1 = stumble, 2 = fall. Native QMI8658A units and axis order.
int detect_gesture(detector_t *m, uint32_t now_ms, const int16_t a[3], const int16_t w[3]);

typedef struct {
    uint32_t time_ms, distance, reaction_ms;
    int x, y, direction, speed, cooldown_ms;
    int segment, offset, step;
    facing_t facing;
    reaction_t reaction;
    bool resting;
} village_t;
void village_init(village_t *v);
void village_action(village_t *v, action_t action);
void village_shake(village_t *v, int gesture);
void village_tick(village_t *v, uint32_t ms);
