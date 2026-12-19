// ESP32-S3 board with native USB (header pins below are for the CADSE Core) as a SerialUPDI adapter for the hair clips.
//
// It turns the ESP32-S3's USB port into a plain USB-serial adapter: bytes from the PC go out on
// UART1 and back, in the 8E2 format SerialUPDI uses, at whatever baud the PC asks for (SerialUPDI
// changes baud while it works, so the bridge follows it).
//
// Arduino IDE, board "ESP32S3 Dev Module", Tools:
//   USB Mode: USB-OTG (TinyUSB)      USB CDC On Boot: Enabled
// Upload it once. To put the CADSE back on its course firmware later: hold the button on GPIO0
// (BOOT) while plugging in USB, then upload as usual with USB Mode back on "Hardware CDC and JTAG".
//
// Wiring to the clip's programming pads (coin cell OUT). On the CADSE Core (rev 5) headers:
//   H1 pin 5 or 6 (+3V3)          -> VCC pad
//   H1 pin 1 or 2 (GND)           -> GND pad
//   H2 pin 24 (GPIO15, UPDI_TX)   -> TX pad
//   H2 pin 25 (GPIO16, UPDI_RX)   -> RX pad
// GPIO15/16 go only to the header on the Core (GPIO17/18 are the SD card, 43/44 the boot UART).

#define UPDI_TX 15
#define UPDI_RX 16

#if ARDUINO_USB_MODE
#error "Set Tools > USB Mode to USB-OTG (TinyUSB) so the bridge can follow the PC's baud rate"
#endif

#include "tusb.h"

uint32_t baud = 115200;

void setup() {
  Serial.begin(baud);
  // SerialUPDI tools open the port with DTR and RTS low: don't treat their DTR/RTS changes as
  // "reboot into the bootloader", and don't stop sending when DTR is low (see loop)
  Serial.enableReboot(false);
  Serial1.begin(baud, SERIAL_8E2, UPDI_RX, UPDI_TX);
}

void loop() {
  // the PC sets the baud before it sends data, so check it before moving any bytes
  uint32_t b = Serial.baudRate();
  if (b && b != baud) {
    Serial1.flush();
    Serial1.updateBaudRate(b);
    baud = b;
  }
  while (Serial.available()) Serial1.write(Serial.read());
  // Serial.write() drops data while the PC holds DTR low, which pymcuprog does, so write to
  // TinyUSB directly
  uint8_t buf[64];
  size_t n = 0;
  while (Serial1.available() && n < sizeof(buf)) buf[n++] = Serial1.read();
  if (n) {
    tud_cdc_n_write(0, buf, n);
    tud_cdc_n_write_flush(0);
  }
}
