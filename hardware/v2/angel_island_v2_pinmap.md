# Angel Island v2 — Feather ESP32-S3 pin map (draft)

Circuit scope only. The case, key spacing and mechanical layout are Christopher's work.

## Power and battery
- **+3V3** — Feather 3V3 rail to the ScreenKey module, encoder/switch pull-ups and boost-enable pull-up.
- **GND** — common ground.
- **BAT** — LiPo/LiIon positive to the Feather battery input; also feeds F1 into the MiniBoost VIN.
- **USB 5V** — Feather USB VBUS sense/power; diode-ORed into the LED rail through D8 and used to disable the boost through Q1.
- **Onboard gauge** — the Feather's battery gauge uses **SDA = GPIO3 / SCL = GPIO4**. Those pins stay on the Feather and are not broken out to the ScreenKey or encoder in this design.

## Feather header map
| Feather pin | GPIO | Function | Notes |
|---|---:|---|---|
| D0 | 0 | MX1 | key 1 |
| D1 | 1 | MX2 | key 2 |
| D2 | 2 | MX3 | key 3 |
| D5 | 5 | MX4 | key 4 |
| D6 | 6 | MX5 | key 5 |
| D9 | 9 | MX6 | key 6 |
| D10 | 10 | LCD_SCK | 33R series to ScreenKey SCK |
| D11 | 11 | LCD_MOSI | 33R series to ScreenKey MOSI |
| D12 | 12 | LCD_CS | 10k pull-up to 3V3 |
| D13 | 13 | LCD_DC | direct |
| A0 | 18 | LCD_RST | 10k pull-up to 3V3 |
| A1 | 17 | LCD_BL | 10k pull-up to 3V3 |
| A2 | 16 | LCD_KEY | ScreenKey integrated key output |
| A3 | 15 | LED_DATA | buffered by 74AHCT1G125 to SK6812 chain |
| MISO | 37 | BOOST_OFF | open-drain boost disable |
| TX | 39 | ENC_A | scroll encoder A |
| RX | 38 | ENC_B | scroll encoder B |
| A4 | 14 | ENC_SW | scroll encoder switch |

No GPIO is assigned twice.

## LED and boost power
- **USB 5V** and **MiniBoost 5.2 V** are diode-ORed (D8 from USB, D7 from boost) into a common LED rail, then fused with F2 to the SK6812 / 74AHCT1G125 supply.
- **GPIO37 / MISO** pulls the boost enable low through Q1 when USB power is present, so USB and boost cannot fight.
- Do **not** connect the boost output directly to the Feather USB pin.
