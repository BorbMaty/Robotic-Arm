// Phase-1 jog test for the A4988 drivers on a CNC Shield V3 (Arduino Uno).
//
// Purpose: prove that one motor, driver and Vref setting work before wiring the whole arm.
// Talk to it over serial at 115200 baud (`pio device monitor`), one command per line:
//   a x       select the driver slots to move: any of x, y, z, e.g. `a xyz` (default x)
//             selected motors turn together: same step count, speed and direction
//   + N       step N microsteps forward      - N   step N microsteps backward
//   v N       set speed in microsteps per second (default 1600 = 0.5 rev/s at 1/16 step)
//   e / d     enable / disable the drivers (disabled = motor limp, no holding current)
// Phase 2 replaces this with the multi-joint controller.

#include <Arduino.h>

// CNC Shield V3 pin map (fixed by the board's traces; same layout as GRBL 1.1).
const uint8_t STEP_PINS[] = {2, 3, 4};  // X, Y, Z
const uint8_t DIR_PINS[] = {5, 6, 7};   // X, Y, Z
const uint8_t ENABLE_PIN = 8;           // shared by all drivers, active LOW

// Speed limits in microsteps/s. No acceleration ramp in this test, so the top speed stays
// low enough for a NEMA 17 to start from standstill without skipping (~1.5 rev/s at 1/16).
// The minimum keeps the half period (10 ms) under delayMicroseconds()'s 16383 us accuracy limit.
const long MIN_SPEED_SPS = 50;
const long MAX_SPEED_SPS = 4800;

uint8_t axis_mask = 1;      // selected slots: bit 0 = X, bit 1 = Y, bit 2 = Z
long speed_sps = 1600;      // microsteps per second
bool drivers_enabled = false;

/// Enable or disable all drivers via the shared EN pin.
/// @param on true = coils powered (holding torque), false = motor free.
void setDriversEnabled(bool on) {
  digitalWrite(ENABLE_PIN, on ? LOW : HIGH);  // A4988 EN is active LOW
  drivers_enabled = on;
}

/// Write the same level to one pin of every selected axis.
/// @param pins STEP_PINS or DIR_PINS.
/// @param level HIGH or LOW.
void writeSelected(const uint8_t pins[], uint8_t level) {
  for (uint8_t i = 0; i < 3; i++) {
    if (bitRead(axis_mask, i)) digitalWrite(pins[i], level);
  }
}

/// Step the selected axes together at a constant rate.
/// @param steps signed number of microsteps; the sign selects the direction.
/// Blocks until done; a newline on serial aborts the move early.
void moveSteps(long steps) {
  if (!drivers_enabled) {
    Serial.println(F("err: drivers disabled, send 'e' first"));
    return;
  }
  writeSelected(DIR_PINS, steps >= 0 ? HIGH : LOW);
  delayMicroseconds(5);  // A4988 needs >=200 ns DIR setup before a STEP edge (datasheet)

  // Half the step period, in us: the pin is high for half, low for half.
  const unsigned long half_period_us = 500000UL / speed_sps;
  long remaining = labs(steps);
  while (remaining-- > 0) {
    if (Serial.available()) {  // any input stops the motor: a software "stop" key
      Serial.println(F("aborted"));
      return;
    }
    writeSelected(STEP_PINS, HIGH);
    delayMicroseconds(half_period_us);
    writeSelected(STEP_PINS, LOW);
    delayMicroseconds(half_period_us);
  }
  Serial.println(F("ok"));
}

/// Parse and run one command line (see the file header for the syntax).
void handleCommand(String line) {
  line.trim();
  if (line.length() == 0) return;
  const char cmd = line.charAt(0);
  String arg = line.substring(1);
  arg.trim();

  switch (cmd) {
    case 'a': {
      // Build the new selection first, so a typo leaves the old one unchanged.
      uint8_t mask = 0;
      for (unsigned int i = 0; i < arg.length(); i++) {
        const int idx = String("xyz").indexOf(arg.charAt(i));
        if (idx < 0) { mask = 0; break; }
        bitSet(mask, idx);
      }
      if (mask == 0) { Serial.println(F("err: axis must be any of x, y, z (e.g. a xyz)")); return; }
      axis_mask = mask;
      Serial.print(F("axis ")); Serial.println(arg);
      break;
    }
    case '+': moveSteps(arg.toInt()); break;
    case '-': moveSteps(-arg.toInt()); break;
    case 'v': {
      const long v = arg.toInt();
      if (v < MIN_SPEED_SPS || v > MAX_SPEED_SPS) {
        Serial.print(F("err: speed must be ")); Serial.print(MIN_SPEED_SPS);
        Serial.print(F("..")); Serial.println(MAX_SPEED_SPS);
        return;
      }
      speed_sps = v;
      Serial.print(F("speed ")); Serial.println(speed_sps);
      break;
    }
    case 'e': setDriversEnabled(true); Serial.println(F("enabled")); break;
    case 'd': setDriversEnabled(false); Serial.println(F("disabled")); break;
    default: Serial.println(F("err: unknown command"));
  }
}

void setup() {
  for (uint8_t i = 0; i < 3; i++) {
    pinMode(STEP_PINS[i], OUTPUT);
    pinMode(DIR_PINS[i], OUTPUT);
  }
  pinMode(ENABLE_PIN, OUTPUT);
  setDriversEnabled(false);  // start limp: nothing moves until the user sends 'e'
  Serial.begin(115200);
  Serial.println(F("jog test ready: a x (or a xyz), + N, - N, v N, e, d"));
}

void loop() {
  if (Serial.available()) handleCommand(Serial.readStringUntil('\n'));
}
