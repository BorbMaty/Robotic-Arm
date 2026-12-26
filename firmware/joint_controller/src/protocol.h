// Serial protocol between the Pi and one Uno. The full description is in firmware/README.md.
// No Arduino calls in here, so the tests run the same code on a PC.
#pragma once

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "mover.h"

const uint8_t PROTOCOL_VERSION = 1;
const uint32_t WATCHDOG_MS = 500;  // no valid line for this long while moving: ramp down
const int32_t MAX_POSITION = 100000000L;  // far beyond any joint; keeps differences in 32 bits
const int32_t MIN_RAMP_MS = 50, MAX_RAMP_MS = 1000, MAX_MOVE_MS = 120000L;
const uint8_t LINE_SIZE = 72;  // longest line or reply, with the checksum and the final 0

class Protocol {
 public:
  Mover mover;

  explicit Protocol(char board) : board_(board) {}

  bool enabled() const { return enabled_; }

  /// Run one received line.
  /// @param line text without the line end; changed while parsing.
  /// @param now_ms clock, ms. @param reply answer with its checksum, no line end.
  void handle(char* line, uint32_t now_ms, char reply[LINE_SIZE]) {
    if (!checkSum(line)) {
      strcpy(reply, "err checksum");
    } else {
      last_ms_ = now_ms;
      run(line, reply);
    }
    uint8_t sum = 0;
    for (const char* c = reply; *c; c++) sum ^= *c;
    sprintf(reply + strlen(reply), "*%02X", sum);
  }

  /// Call often: stops the motion when the Pi has gone silent. The drivers stay on, because
  /// switching them off would drop the arm.
  void poll(uint32_t now_ms) {
    if (mover.moving() && now_ms - last_ms_ > WATCHDOG_MS) mover.stop();
  }

 private:
  /// Check and cut off the "*HH" at the end (XOR of all characters before it, hex).
  static bool checkSum(char* line) {
    char* star = strrchr(line, '*');
    if (!star || strlen(star) != 3) return false;
    char* end;
    const long given = strtol(star + 1, &end, 16);
    if (*end) return false;
    *star = 0;
    uint8_t sum = 0;
    for (const char* c = line; *c; c++) sum ^= *c;
    return given == sum;
  }

  /// Read exactly `n` whole numbers, nothing after them.
  static bool numbers(const char* text, int32_t out[], uint8_t n) {
    for (uint8_t i = 0; i < n; i++) {
      char* end;
      errno = 0;
      const long value = strtol(text, &end, 10);
      if (end == text || errno || value > MAX_POSITION || value < -MAX_POSITION) return false;
      out[i] = value;
      text = end;
    }
    return *text == 0;
  }

  void run(const char* line, char* reply) {
    const char* args = line + 1;
    int32_t n[AXES + 2];
    strcpy(reply, "ok");
    switch (line[0]) {
      case 'V':
        if (*args) break;
        sprintf(reply, "ok %c %u", board_, PROTOCOL_VERSION);
        return;
      case '?':
        if (*args) break;
        sprintf(reply, "ok %d %d %d %ld %ld %ld", mover.moving(), enabled_, known_,
                (long)mover.position(0), (long)mover.position(1), (long)mover.position(2));
        return;
      case 'S':
        if (*args) break;
        mover.stop();
        return;
      case 'E':
        if (!numbers(args, n, 1) || n[0] < 0 || n[0] > 1) break;
        if (mover.moving()) { strcpy(reply, "err moving"); return; }
        enabled_ = n[0];
        // Without holding current the arm can sag, so the counted position is worthless.
        if (!enabled_) known_ = false;
        return;
      case 'P':
        if (!numbers(args, n, AXES)) break;
        if (mover.moving()) { strcpy(reply, "err moving"); return; }
        mover.setPosition(n);
        known_ = true;
        return;
      case 'M': {
        if (!numbers(args, n, AXES + 2)) break;
        const int32_t ms = n[AXES], ramp_ms = n[AXES + 1];
        if (ramp_ms < MIN_RAMP_MS || ramp_ms > MAX_RAMP_MS || ms < 2 * ramp_ms || ms > MAX_MOVE_MS) break;
        if (mover.moving()) strcpy(reply, "err moving");
        else if (!enabled_) strcpy(reply, "err disabled");
        // After a reset the Uno counts from 0: an absolute target would be a wild move.
        else if (!known_) strcpy(reply, "err position unknown");
        else if (!mover.start(n, ms * TICKS_PER_MS, ramp_ms * TICKS_PER_MS)) strcpy(reply, "err too fast");
        return;
      }
    }
    strcpy(reply, "err syntax");
  }

  const char board_;
  bool enabled_ = false;
  bool known_ = false;  // has the Pi told us where the joints are?
  uint32_t last_ms_ = 0;
};
