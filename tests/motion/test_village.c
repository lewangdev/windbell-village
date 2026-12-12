#include "village.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

// A face-up board, 50 Hz poll rate. Inputs are native XYZ counts.
typedef struct {
    detector_t detector;
    uint32_t now;
} motion_t;

static int sample(motion_t *m, int axis, int acceleration, int gyro)
{
    int16_t a[] = {0, 0, -8192}, w[] = {0, 0, 0};
    a[axis] += acceleration;
    w[axis] = gyro;
    m->now += 20;
    return detect_gesture(&m->detector, m->now, a, w);
}

static void still(motion_t *m, unsigned frames)
{
    for (unsigned i = 0; i < frames; ++i) assert(sample(m, 0, 0, 0) == 0);
}

static motion_t calibrated(uint32_t start)
{
    motion_t m = {.now = start};
    still(&m, 20);
    return m;
}

static void test_quiet_and_tilt(void)
{
    motion_t m = {0};
    for (int i = 0; i < 10; ++i) assert(sample(&m, 0, 0, 320 * 64) == 0);
    still(&m, 20);
    for (int i = 0; i < 300; ++i) {
        int sign = i % 2 ? 1 : -1;
        assert(sample(&m, i % 3, sign * 300, sign * 20 * 64) == 0);
    }
    // Rotate from face up to portrait and back over four seconds.
    for (int i = 0; i <= 200; ++i) {
        double angle = (100 - abs(100 - i)) * 1.57079632679 / 100;
        int16_t a[] = {(int16_t)(8192 * sin(angle)), 0, (int16_t)(-8192 * cos(angle))};
        int16_t w[] = {0, (i < 100 ? -45 : 45) * 64, 0};
        m.now += 20;
        assert(detect_gesture(&m.detector, m.now, a, w) == 0);
    }
    // A large glitch must not contaminate the gravity estimate enough for
    // the next ordinary sample to be mistaken for another impulse.
    for (int sign = -1; sign <= 1; sign += 2) {
        assert(sample(&m, 1, 24000 * sign, 0) == 0);
        still(&m, 15);
    }
}

static void test_axes_and_direction(void)
{
    for (int axis = 0; axis < 3; ++axis) {
        for (int sign = -1; sign <= 1; sign += 2) {
            motion_t m = calibrated(0);
            assert(sample(&m, axis, sign * 8500, 0) == 0);
            int event = sample(&m, axis, -sign * 8500, 0);
            assert(abs(event) == 2);
            if (axis == 1) assert(event == -2 * sign); // Native Y is screen right.

            m = calibrated(0);
            assert(sample(&m, axis, 0, sign * 310 * 64) == 0);
            event = sample(&m, axis, 0, -sign * 310 * 64);
            assert(abs(event) == 2);
            if (axis == 2) assert(event == 2 * sign);
        }
    }
    // Neither channel alone is strong. Together they exceed the fall threshold.
    motion_t m = calibrated(0);
    assert(sample(&m, 1, -4200, 180 * 64) == 0);
    assert(sample(&m, 1, 4200, -180 * 64) == 2);
}

static void test_escalation_and_rearm(void)
{
    motion_t m = calibrated(0);
    assert(sample(&m, 1, 3500, 0) == 0);
    assert(sample(&m, 1, -3500, 0) == -1);
    assert(sample(&m, 1, 0, 300 * 64) == 0);
    assert(sample(&m, 1, 0, 300 * 64) == -2);
    // Continuous shaking and short pauses must not start repeated falls.
    for (int i = 0; i < 40; ++i) assert(sample(&m, 2, 0, 300 * 64) == 0);
    still(&m, 15);
    assert(sample(&m, 2, 0, 300 * 64) == 0);
    assert(sample(&m, 2, 0, 300 * 64) == 0);
    still(&m, 20);
    assert(sample(&m, 2, 0, 140 * 64) == 0);
    assert(sample(&m, 2, 0, 140 * 64) == 1);
    still(&m, 40); // Mild burst expires without escalating.
    assert(sample(&m, 2, 0, INT16_MIN) == 0);
    assert(sample(&m, 2, 0, INT16_MIN) == -2);
}

static void test_gaps_and_rollover(void)
{
    motion_t m = calibrated(0);
    assert(sample(&m, 2, 0, 310 * 64) == 0);
    still(&m, 4); // Next impulse comes 100 ms later, outside the pairing window.
    assert(sample(&m, 2, 0, 310 * 64) == 0);
    m.now += 150; // I2C outage. Restart warm-up without reporting a gesture.
    for (int i = 0; i < 8; ++i) assert(sample(&m, 2, 0, 310 * 64) == 0);
    still(&m, 20);
    assert(sample(&m, 2, 0, 310 * 64) == 0);
    m.now += 40; // Two dropped frames are still within the same burst.
    assert(sample(&m, 2, 0, 310 * 64) == 2);

    m = calibrated(UINT32_MAX - 430);
    assert(sample(&m, 2, 0, -300 * 64) == 0);
    assert(sample(&m, 2, 0, 300 * 64) == -2); // Millisecond counter wrapped.
    still(&m, 20);
    assert(sample(&m, 2, 0, 300 * 64) == 0);
    assert(sample(&m, 2, 0, 300 * 64) == 2);
}

static void advance(village_t *v, unsigned ms)
{
    while (ms >= 20) {
        village_tick(v, 20);
        ms -= 20;
    }
    if (ms) village_tick(v, ms);
}

static void test_walk_and_reverse(void)
{
    village_t v;
    village_init(&v);
    int x = v.x, y = v.y, speed = v.speed;
    unsigned seen = 0;
    for (unsigned i = 0; i < 1100; ++i) {
        int old_x = v.x, old_y = v.y;
        village_tick(&v, 20);
        assert(v.x >= 0 && v.x < 240 && v.y >= 0 && v.y < 320);
        assert(abs(v.x - old_x) <= 2 && abs(v.y - old_y) <= 2);
        seen |= 1u << v.facing;
    }
    assert(seen == 15); // All four facing directions were visible.
    int turn_x = v.x, turn_y = v.y;
    village_action(&v, REVERSE);
    assert(v.x == turn_x && v.y == turn_y);
    advance(&v, 22000);
    assert(v.x == x && v.y == y && v.offset == 0 && v.segment == 0);
    for (int i = 0; i < 3; ++i) village_action(&v, FASTER);
    assert(v.speed == speed);
    v.time_ms = UINT32_MAX - 10;
    village_tick(&v, 20);
    assert(v.time_ms == 9);
}

static void test_reactions(void)
{
    village_t v;
    village_init(&v);
    village_shake(&v, 0);
    assert(v.reaction == WALK);
    village_shake(&v, -1);
    advance(&v, 200);
    village_shake(&v, 1); // A duplicate cannot restart or redirect the stumble.
    assert(v.reaction == STUMBLE && v.direction == -1 && v.reaction_ms == 200);
    village_shake(&v, -2);
    assert(v.reaction == FALL && v.reaction_ms == 0);
    advance(&v, 1779);
    village_shake(&v, 2);
    assert(v.reaction == FALL && v.direction == -1 && v.distance == 0);
    advance(&v, 1);
    assert(v.reaction == WALK && v.cooldown_ms == 620);
    advance(&v, 619);
    village_shake(&v, 2);
    assert(v.reaction == WALK);
    advance(&v, 1);
    village_shake(&v, 1);
    advance(&v, 620);
    assert(v.reaction == WALK && v.cooldown_ms == 620);
    village_action(&v, REST);
    uint32_t saved = v.distance;
    advance(&v, 700);
    village_action(&v, DEMO_FALL);
    assert(v.reaction == FALL);
    advance(&v, 2000);
    assert(v.resting && v.distance == saved && v.reaction == WALK);
    village_action(&v, REST);
    advance(&v, 100);
    assert(v.distance != saved);
}

int main(void)
{
    test_quiet_and_tilt();
    test_axes_and_direction();
    test_escalation_and_rearm();
    test_gaps_and_rollover();
    test_walk_and_reverse();
    test_reactions();
    puts("Village gestures, route and reactions: PASS");
    return 0;
}
