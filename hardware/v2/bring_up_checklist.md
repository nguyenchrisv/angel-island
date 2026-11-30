# Angel Island v2 — bring-up checklist (circuit only)

Christopher only. **Do not** power this on for the first time without a clear bench, a current-limited supply, and no flammable material nearby.

**HAZARD: lithium cell, charging, and LED current.** Treat the battery and boost branch as energized. Never leave the pack connected unattended during bring-up.

## 0. Pre-flight
1. Confirm the pack has protection (PCM) or is explicitly approved for this build.
2. Confirm F1 and F2 are installed and the boost enable pull-up R4 is present.
3. Confirm no solder bridges on D7/D8, Q1, U2, U3, and the ScreenKey header.
4. Bench supply set to **5 V, current limit 500 mA** for USB-side checks only.

## 1. USB-only bring-up (no battery, no boost)
1. USB only, no battery: measure **+3V3** at Feather and at the ScreenKey module. Expect 3.3 V.
2. Confirm **LCD_BL, LCD_RST, LCD_CS** idle high from pull-ups.
3. Program a minimal firmware test: backlight on, LCD init, one SK6812 dim white pixel.
4. Verify LED current with USB only stays well below the USB supply current limit.

## 2. Boost branch bring-up (battery installed, USB disconnected)
1. Battery only, USB disconnected: measure **BAT** at the Feather and F1 input.
2. Measure **BOOST_5V** at U3. Expect about 5.2 V only when Q1 is off.
3. Measure **LED_5V_COMMON** after D7. Expect roughly 4.9-5.0 V because of the Schottky drop.
4. Confirm the LED rail is fused and the total LED current is within the 0.75 A hold rating.

## 3. USB + battery interaction
1. With battery installed, plug in USB.
2. Confirm **Q1 gate** rises and **BOOST_EN** is pulled low.
3. Confirm **BOOST_5V** drops or stops switching, so USB and boost do not fight.
4. Confirm the Feather still runs and the LCD/LEDs stay powered from USB.

## 4. Functional checks
- Six MX keys register.
- Encoder A/B quadrature and push switch register.
- LCD shows the test pattern.
- SK6812 chain lights all six LEDs.
- Battery gauge reads over the Feather's onboard I2C bus.

## 5. Stop conditions
- Any part above room temperature: stop and disconnect.
- Boost output above ~5.5 V: stop and disconnect.
- LED current above 0.5 A: stop and reduce brightness firmware before continuing.
