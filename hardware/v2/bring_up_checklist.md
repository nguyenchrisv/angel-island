# Angel Island v2 — bring-up checklist (circuit only)

Christopher only. **Do not** power this on for the first time without a clear bench, a current-limited supply, and no flammable material nearby.

**HAZARD: lithium cell, charging, and LED current.** Treat the battery and boost branch as energized. Never leave the pack connected unattended during bring-up.

## 0. Pre-flight
1. Confirm the pack has protection (PCM) or is explicitly approved for this build.
2. Confirm **F1 = 1.1 A hold** (battery-boost input), **F2 = 0.75 A hold** (LED rail), R2 gate pull-down and R10 GPIO37 isolation are installed.
3. Confirm Q1 is a 2N7002 SOT-23 wired **pad 1 = G / USB_5V, pad 2 = S / GND, pad 3 = D / BOOST_EN**. Do not rely on the symbol's D/S drawing positions; check the physical pads.
4. Confirm no solder bridges on D7/D8, Q1, U2, U3, and the ScreenKey header.
5. Bench supply set to **5 V, current limit 500 mA** for USB-side checks only.
6. Firmware must enable internal pull-ups on MX1–MX6, ENC_A, ENC_B, ENC_SW and LCD_KEY; these inputs switch to GND.
7. Configure GPIO37/BOOST_OFF as **open-drain only**: LOW disables the boost; HIGH releases the pad to high impedance. Never configure it as push-pull OUTPUT and drive it HIGH.
8. Whenever USB_5V is present (USB-only or USB+battery), firmware must cap total SK6812 current at **150 mA** unless Christopher has verified the host, cable and charging budget. Battery-only operation may use the 400 mA normal cap; the 500 mA stop condition remains.

## 1. USB-only bring-up (no battery, no boost)
1. USB only, no battery: measure **+3V3** at Feather and at the ScreenKey module. Expect 3.3 V.
2. Confirm **LCD_BL, LCD_RST, LCD_CS** idle high from pull-ups.
3. Program a minimal firmware test: backlight on, LCD init, one SK6812 dim white pixel.
4. Verify total SK6812 current stays at or below the **150 mA USB-present firmware cap** and that the complete USB input remains within the verified host/supply budget.
5. Confirm **Q1 gate** is at approximately USB_5V (not the former 2.5 V divided level) and **BOOST_EN** is below **0.4 V**.

## 2. Boost branch bring-up (battery installed, USB disconnected)
1. Battery only, USB disconnected: measure **BAT** at the Feather and F1 input.
2. Confirm Q1 gate is held low by R2. Set BOOST_OFF to open-drain HIGH (released/high-Z), then measure **BOOST_EN** near 3.3 V and **BOOST_5V** at U3 near 5.2 V.
3. Set BOOST_OFF to open-drain LOW. Confirm **BOOST_EN < 0.4 V** and **BOOST_5V** falls to 0 V; then release BOOST_OFF for the remaining checks.
4. Measure **LED_5V_COMMON** after D7. Expect roughly 4.9-5.0 V because of the Schottky drop.
5. Confirm the LED rail is fused and the total LED current stays at or below the **400 mA battery-only normal firmware cap**. Reconnect USB afterward and confirm firmware returns to the 150 mA USB-present cap.

## 3. USB + battery interaction
1. With battery installed, plug in USB.
2. Confirm **Q1 gate** rises to USB_5V and **BOOST_EN** is pulled low.
3. Confirm **BOOST_5V** drops or stops switching, so USB and boost do not fight.
4. Confirm the Feather still runs and the LCD/LEDs stay powered from USB.
5. With BOOST_OFF released, confirm Q1 continues to hold **BOOST_EN < 0.4 V**; USB must override the firmware enable. Do not drive GPIO37 push-pull.

## 4. Functional checks
- Six MX keys register on A5/MO/SCK/D5/D6/D9.
- Encoder A/B quadrature and push switch register on TX/RX/A4.
- LCD shows the test pattern and LCD_KEY reads correctly with its pull-up enabled. The Feather's onboard red LED shares **D13 / LCD_DC**, so red-LED flicker during LCD traffic is expected and is not a fault.
- SK6812 chain lights all six LEDs.
- Battery gauge reads over the Feather's onboard I2C bus.

## 5. Stop conditions
- Any part above room temperature: stop and disconnect.
- Boost output above ~5.5 V: stop and disconnect.
- LED current above 500 mA: stop and reduce brightness firmware before continuing.
