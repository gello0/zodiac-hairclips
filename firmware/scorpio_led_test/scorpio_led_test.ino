/*
  Scorpio clip - LED test (not the real firmware; flash scorpio_twinkle afterwards)
  ATtiny412, megaTinyCore, 5 MHz internal.

  Repeats forever:
    1. all 12 LEDs on together for 3 s (scanned fast, so they look steady)
    2. each LED alone for 0.8 s, in order D1 .. D12
  A dark LED in step 1, or the wrong star lighting in step 2, means that LED is backwards,
  has a bad joint, or two lines are bridged.
*/

const uint8_t LINE[4]   = {PIN6_bm, PIN7_bm, PIN1_bm, PIN2_bm};   // L0..L3
const uint8_t ALL_LINES = PIN6_bm | PIN7_bm | PIN1_bm | PIN2_bm;

struct Led { uint8_t a, k; };   // anode line, cathode line (same order as scorpio_twinkle)
const Led LED[12] = {
  {0, 1}, {1, 0}, {0, 2}, {2, 0}, {0, 3}, {3, 0},   // D1 Acrab .. D6 Larawag
  {1, 2}, {2, 1}, {1, 3}, {3, 1}, {2, 3}, {3, 2},   // D7 Xamidimura .. D12 Shaula
};

static inline void allOff() { PORTA.DIRCLR = ALL_LINES; PORTA.OUTCLR = ALL_LINES; }
static inline void lightLed(uint8_t i) {
  PORTA.OUTCLR = LINE[LED[i].k];
  PORTA.OUTSET = LINE[LED[i].a];
  PORTA.DIRSET = LINE[LED[i].a] | LINE[LED[i].k];
}

void setup() { allOff(); }

void loop() {
  // 1. all on: 12 slots of 250 us = 333 Hz refresh, each LED on ~40% of its slot (soft)
  for (uint16_t f = 0; f < 1000; f++) {
    for (uint8_t i = 0; i < 12; i++) {
      lightLed(i); delayMicroseconds(100); allOff(); delayMicroseconds(150);
    }
  }
  allOff(); delay(500);

  // 2. one at a time, D1 .. D12
  for (uint8_t i = 0; i < 12; i++) {
    for (uint16_t t = 0; t < 3200; t++) { lightLed(i); delayMicroseconds(100); allOff(); delayMicroseconds(150); }
    delay(150);
  }
  delay(500);
}
