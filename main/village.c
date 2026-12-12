#include "village.h"
#include <stdlib.h>

static int maximum(int a, int b) { return a > b ? a : b; }

int detect_gesture(detector_t *m, uint32_t now, const int16_t a[3], const int16_t w[3])
{
    // Restart the estimate after an I2C outage. Slowly changing gravity and
    // hand tremor should not look like shaking the whole village.
    if (!m->ready || now - m->last_ms > 125) {
        *m = (detector_t){ .ready = true, .start_ms = now, .last_ms = now };
        for (int i = 0; i < 3; ++i) m->gravity[i] = a[i];
        return 0;
    }
    m->last_ms = now;
    int peak = 0, turn = 0;
    int lateral = a[1] - m->gravity[1];  // display right = native Y
    for (int i = 0; i < 3; ++i) {
        int d = a[i] - m->gravity[i];
        // Cap adaptation so a single spike leaves less than a mild tap.
        m->gravity[i] += (d > 6000 ? 6000 : d < -6000 ? -6000 : d) / 6;
        peak = maximum(peak, abs(d));
        turn = maximum(turn, abs((int)w[i]));
    }
    if (now - m->start_ms < 300) return 0;
    if (m->locked) {
        if (peak > 1500 || turn > 50 * 64) m->quiet_since = now;
        if (now - m->quiet_since >= 350) {
            m->locked = false;
            m->taps = m->strong = 0;
            m->active = false;
        }
        return 0;
    }
    // Two samples in the same short burst. A lone outlier cannot trip the
    // courier. A mild reaction can escalate immediately as the motion builds.
    if (m->taps && now - m->window_ms > (m->active ? 260u : 90u)) {
        if (m->active) {
            m->locked = true;
            m->quiet_since = now;
            return 0;
        }
        m->taps = m->strong = 0;
    }
    if (peak < 2800 && turn < 120 * 64) return 0;
    if (!m->taps) {
        m->window_ms = now;
        m->direction = (abs(lateral) > 1200 ? -lateral : w[2]) < 0 ? -1 : 1;
    }
    ++m->taps;
    if (peak > 6200 || turn > 260 * 64 || (peak > 3900 && turn > 160 * 64)) {
        if (++m->strong >= 2) {
            m->locked = true;
            m->quiet_since = now;
            return 2 * m->direction;
        }
    }
    if (m->taps == 2) {
        m->active = true;
        return m->direction;
    }
    return 0;
}

// Each edge length in pixels is rounded once, never in the real-time loop.
// Positions retain thousandths of a pixel. Reversing halfway preserves phase.
typedef struct { int x, y, length; } stop_t;
static const stop_t path[] = {
    {120, 165, 45}, {165, 165, 31}, {184, 141, 16}, {184, 125, 37},
    {149, 137, 37}, {120, 160, 133}, {120, 293, 100}, {120, 193, 37},
    {100, 162, 46}, {54, 160, 35}, {54, 125, 34}, {85, 139, 44},
};
enum { STOPS = sizeof(path) / sizeof(path[0]) };

static void position(village_t *v)
{
    const stop_t a = path[v->segment], b = path[(v->segment + 1) % STOPS];
    int dx = b.x - a.x, dy = b.y - a.y;
    int length = a.length * 1000;
    v->x = (a.x * length + dx * v->offset + length / 2) / length;
    v->y = (a.y * length + dy * v->offset + length / 2) / length;
    if (abs(dx) > abs(dy)) v->facing = v->step * dx > 0 ? FACING_RIGHT : FACING_LEFT;
    else v->facing = v->step * dy > 0 ? FACING_DOWN : FACING_UP;
}

void village_init(village_t *v)
{
    *v = (village_t){ .speed = 1, .step = 1, .direction = 1 };
    position(v);
}

void village_shake(village_t *v, int gesture)
{
    if (!gesture || v->cooldown_ms || v->reaction == FALL) return;
    reaction_t next = abs(gesture) >= 2 ? FALL : STUMBLE;
    if (next == v->reaction) return;
    v->direction = gesture < 0 ? -1 : 1;
    v->reaction = next;
    v->reaction_ms = 0;
}

void village_action(village_t *v, action_t action)
{
    switch (action) {
    case FASTER: v->speed = (v->speed + 1) % 3; break;
    case REVERSE: v->step *= -1; position(v); break;
    case REST: v->resting = !v->resting; break;
    case DEMO_FALL: village_shake(v, v->facing == FACING_LEFT ? -2 : 2); break;
    }
}

void village_tick(village_t *v, uint32_t ms)
{
    static const int speeds[] = { 24, 39, 57 };
    if (ms > 100) ms = 100;
    v->time_ms += ms;
    v->cooldown_ms = maximum(v->cooldown_ms - (int)ms, 0);
    if (v->reaction != WALK) {
        v->reaction_ms += ms;
        if (v->reaction_ms < (v->reaction == FALL ? 1780u : 620u)) return;
        v->reaction = WALK;
        v->cooldown_ms = 620;
    }
    if (v->resting) return;
    int delta = speeds[v->speed] * (int)ms;
    v->distance = (v->distance + delta) % 20000;
    v->offset += delta * v->step;
    if (v->offset < 0) {
        v->segment = (v->segment + STOPS - 1) % STOPS;
        v->offset += path[v->segment].length * 1000;
    } else if (v->offset >= path[v->segment].length * 1000) {
        v->offset -= path[v->segment].length * 1000;
        v->segment = (v->segment + 1) % STOPS;
    }
    position(v);
}
