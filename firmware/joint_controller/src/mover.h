// Coordinated move of three stepper axes with a speed ramp at both ends.
//
// No Arduino calls in here, so tests/test_firmware.py compiles the same code on a PC.
//
// How it works: `tick` runs at a fixed rate. The axis with the most steps is the master. Its
// speed v (steps per tick) grows by a constant dv for R ticks, stays, then shrinks for R ticks
// (constant acceleration, a trapezoid). Over T ticks that covers v * (T - R) steps, which gives
// v. The other axes follow the master step by step with Bresenham's line algorithm, so all
// three stay in proportion, during a stop as well.
#pragma once

#include <stdint.h>

#ifdef __AVR__
#include <avr/interrupt.h>
// The tick interrupt changes 32-bit values that an 8-bit CPU reads in four parts. This blocks
// interrupts while it exists, so a value can't change halfway through reading it.
struct Lock {
  uint8_t sreg = SREG;
  Lock() { cli(); }
  ~Lock() { SREG = sreg; }
};
#else
struct Lock {
  Lock() {}
};
#endif

const uint8_t AXES = 3;
const uint32_t TICK_HZ = 10000;
const uint32_t TICKS_PER_MS = TICK_HZ / 1000;
// Highest step rate: at 1/8 step this is 2.5 motor rev/s. The Pi normally asks for less
// (max_step_rate_hz in config/arm.toml); this is the last check.
const uint32_t MAX_STEP_HZ = 4000;

class Mover {
 public:
  /// Start a move to absolute positions. Call only while not moving.
  /// @param target microsteps per axis.
  /// @param ticks total duration T; ramp_ticks: R, one ramp. Needs 0 < R and 2 R <= T.
  /// @return false if the fastest axis would exceed MAX_STEP_HZ (nothing starts).
  bool start(const int32_t target[AXES], uint32_t ticks, uint32_t ramp_ticks) {
    uint32_t most = 0;
    uint32_t count[AXES];
    uint8_t dirs = 0;
    for (uint8_t i = 0; i < AXES; i++) {
      const int32_t delta = target[i] - pos_[i];
      count[i] = delta < 0 ? -delta : delta;
      if (delta >= 0) dirs |= 1 << i;
      if (count[i] > most) most = count[i];
    }
    if (most == 0) return true;
    const uint32_t cruise = ticks - ramp_ticks;
    if ((uint64_t)most * TICK_HZ > (uint64_t)MAX_STEP_HZ * cruise) return false;

    // Speeds are fractions of a step per tick, scaled by 2^32: when the 32-bit phase
    // overflows, one step is due.
    dv_ = (((uint64_t)most << 32) / cruise) / ramp_ticks;
    if (dv_ == 0) dv_ = 1;
    v_ = 0;
    phase_ = 0x80000000UL;  // half a step, so rounding can't lose the last one
    for (uint8_t i = 0; i < AXES; i++) {
      count_[i] = count[i];
      error_[i] = most / 2;
    }
    most_ = left_ = most;
    t_ = 0;
    ticks_ = ticks;
    ramp_ = ramp_ticks;
    dirs_ = dirs;
    stopping_ = false;
    Lock lock;
    moving_ = true;  // last: from here on the interrupt uses everything above
    return true;
  }

  /// Ramp down to standstill. The position stays exact.
  void stop() {
    Lock lock;
    stopping_ = true;
  }

  /// Advance one tick. Called from the timer interrupt.
  /// @return bit i set = axis i makes one step now, in the direction of bit i of `dirs`.
  uint8_t tick() {
    if (!moving_) return 0;
    if (stopping_) {
      if (v_ <= dv_) {
        moving_ = false;
        return 0;
      }
      v_ -= dv_;
    } else if (t_ < ramp_) {
      v_ += dv_;
    } else if (t_ >= ticks_) {
      // Rounding can leave a step or two: finish them slowly, at 500 Hz.
      if ((t_++ - ticks_) % (TICK_HZ / 500)) return 0;
      return step();
    } else if (t_ >= ticks_ - ramp_) {
      v_ -= dv_;
    }
    t_++;
    const uint32_t before = phase_;
    phase_ += v_;
    return phase_ < before ? step() : 0;
  }

  bool moving() const { return moving_; }
  uint8_t dirs() const { return dirs_; }

  int32_t position(uint8_t axis) const {
    Lock lock;
    return pos_[axis];
  }

  /// Declare the current position. Call only while not moving.
  void setPosition(const int32_t pos[AXES]) {
    for (uint8_t i = 0; i < AXES; i++) pos_[i] = pos[i];
  }

 private:
  /// One master step, plus the steps of the other axes that fall on it.
  uint8_t step() {
    uint8_t bits = 0;
    for (uint8_t i = 0; i < AXES; i++) {
      error_[i] += count_[i];
      if (error_[i] < most_) continue;
      error_[i] -= most_;
      bits |= 1 << i;
      pos_[i] += (dirs_ >> i) & 1 ? 1 : -1;
    }
    if (--left_ == 0) moving_ = false;
    return bits;
  }

  int32_t pos_[AXES] = {0, 0, 0};
  uint32_t count_[AXES], error_[AXES];
  uint32_t most_, left_, phase_, v_, dv_, t_, ticks_, ramp_;
  uint8_t dirs_ = 0;
  volatile bool moving_ = false;
  volatile bool stopping_ = false;
};
