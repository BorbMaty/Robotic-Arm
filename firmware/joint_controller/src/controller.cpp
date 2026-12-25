// Joint controller for one Uno + CNC Shield V3: moves three axes on commands from the Pi.
// Logic: protocol.h and mover.h. This file only connects them to the pins, timer and serial.

#include <Arduino.h>

#include "protocol.h"

// CNC Shield V3 pin map, all on port D: STEP X/Y/Z = D2-D4, DIR X/Y/Z = D5-D7.
const uint8_t STEP_SHIFT = 2, DIR_SHIFT = 5;
const uint8_t DIR_MASK = 0b111 << DIR_SHIFT;
const uint8_t ENABLE_PIN = 8;  // shared by all drivers, active LOW

Protocol protocol(BOARD);  // ASCII code of A or B, from platformio.ini

/// Runs TICK_HZ times a second and makes the steps that are due.
ISR(TIMER2_COMPA_vect) {
  const uint8_t steps = protocol.mover.tick();
  // The direction is set from the first tick of a move, which never steps, so it is stable
  // far longer than the 200 ns the A4988 needs before a step (datasheet).
  PORTD = (PORTD & ~DIR_MASK) | (protocol.mover.dirs() << DIR_SHIFT);
  if (steps) {
    PORTD |= steps << STEP_SHIFT;
    delayMicroseconds(2);  // the A4988 needs a pulse of at least 1 us (datasheet)
    PORTD &= ~(steps << STEP_SHIFT);
  }
}

void setup() {
  digitalWrite(ENABLE_PIN, HIGH);  // off before the pin becomes an output: no glitch
  pinMode(ENABLE_PIN, OUTPUT);
  for (uint8_t pin = 2; pin <= 7; pin++) pinMode(pin, OUTPUT);
  Serial.begin(115200);

  // Timer 2, because the Servo library (gripper, later) takes timer 1.
  // 16 MHz / 8 / 200 = 10 kHz, cleared on compare match (ATmega328P datasheet, CTC mode).
  static_assert(TICK_HZ == 10000, "change OCR2A too");
  noInterrupts();
  TCCR2A = _BV(WGM21);
  TCCR2B = _BV(CS21);
  OCR2A = 199;
  TIMSK2 = _BV(OCIE2A);
  interrupts();
}

void loop() {
  static char line[LINE_SIZE];
  static uint8_t length = 0;

  protocol.poll(millis());
  while (Serial.available()) {
    const char c = Serial.read();
    if (c != '\n') {
      // A line that is too long keeps its start only, and then fails the checksum.
      if (c != '\r' && length < LINE_SIZE - 1) line[length++] = c;
      continue;
    }
    line[length] = 0;
    length = 0;
    char reply[LINE_SIZE];
    protocol.handle(line, millis(), reply);
    digitalWrite(ENABLE_PIN, protocol.enabled() ? LOW : HIGH);
    Serial.println(reply);
  }
}
