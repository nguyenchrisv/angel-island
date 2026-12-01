# Angel Island v2 — Feather ESP32-S3 pin map (rev A2)

Circuit scope only. The case, key spacing and mechanical layout are Christopher's work.

## Power and battery
- **+3V3** — Feather 3V3 rail to the ScreenKey module, encoder/switch pull-ups and boost-enable pull-up.
- **GND** — common ground.
- **BAT** — LiPo/LiIon positive to the Feather battery input; also feeds F1 (1.1 A hold) into the MiniBoost VIN.
- **USB 5V** — Feather USB VBUS sense/power; diode-ORed into the LED rail through D8 and drives Q1's gate directly to disable the boost. R2 (100 kΩ) holds the gate low when USB is absent.
- **Onboard gauge** — the Feather's battery gauge uses **SDA = GPIO3 / SCL = GPIO4**. Those pins stay on the Feather and are not broken out to the ScreenKey or encoder in this design.

## Feather header map
| Feather pin | GPIO | Function | Notes |
|---|---:|---|---|
| A5 | 8 | MX1 | key 1 |
| MO | 35 | MX2 | key 2 |
| SCK | 36 | MX3 | key 3 |
| D5 | 5 | MX4 | key 4 |
| D6 | 6 | MX5 | key 5 |
| D9 | 9 | MX6 | key 6 |
| D10 | 10 | LCD_SCK | 33R series to ScreenKey SCK |
| D11 | 11 | LCD_MOSI | 33R series to ScreenKey MOSI |
| D12 | 12 | LCD_CS | 10k pull-up to 3V3 |
| D13 | 13 | LCD_DC | direct; also drives the Feather's onboard red LED, which may flicker with LCD traffic |
| A0 | 18 | LCD_RST | 10k pull-up to 3V3 |
| A1 | 17 | LCD_BL | 10k pull-up to 3V3 |
| A2 | 16 | LCD_KEY | ScreenKey integrated key output; key switches to GND |
| A3 | 15 | LED_DATA | buffered by 74AHCT1G125 to SK6812 chain |
| MISO | 37 | BOOST_OFF | through R10 (1 kΩ) to BOOST_EN; open-drain firmware required |
| TX | 39 | ENC_A | scroll encoder A |
| RX | 38 | ENC_B | scroll encoder B |
| A4 | 14 | ENC_SW | scroll encoder switch |

No GPIO is assigned twice. MX1–MX3 use real Feather header pins A5/MO/SCK, not the non-existent D0/D1/D2 header positions.

## Firmware requirements
- Enable internal pull-ups on MX1–MX6, ENC_A, ENC_B, ENC_SW and LCD_KEY. All of these inputs switch to GND; Waveshare's own schematic confirms the integrated key is a switch to GND.
- Drive BOOST_OFF as open-drain. R10 limits current if GPIO37 is accidentally push-pull while Q1 is on.
- Whenever USB_5V is present (USB-only or USB+battery), cap total SK6812 current at **150 mA** unless Christopher has verified the host, cable and charging budget. Battery-only operation may use the 400 mA normal cap; stop at 500 mA until actual chain current has been measured.
- TX/RX are used for the encoder, so those header pins are not available for an external UART device. Native USB CDC/JTAG remains available.

## LED and boost power
- **USB 5V** and **MiniBoost 5.2 V** are diode-ORed (D8 from USB, D7 from boost) into a common LED rail, then fused with F2 (0.75 A hold) to the SK6812 / 74AHCT1G125 supply.
- **Q1 gate** is driven directly by USB_5V; R2 provides the off-state pull-down. This gives a full USB-level gate drive rather than the previous 2.5 V divider.
- **GPIO37 / MISO** reaches the boost-enable node only through R10 (1 kΩ), so it cannot be hard-tied into Q1's ground path.
- Do **not** connect the boost output directly to the Feather USB pin.

## Design verification
- After regenerating the schematic, run `python hardware/v2/tools/test_schematic.py`. It exports the KiCad netlist and requires Q1 pad 1 = G / USB_5V, pad 2 = S / GND and pad 3 = D / BOOST_EN.
