# angel-island

Firmware for **angel-island**, a Seeed XIAO ESP32-C6 that serves Christopher's four mechanical key switches and their LEDs as an HTTP API on the lab LAN (10.0.0.25, port 8090, Bearer token). Bay Board shows each key's toggle value as a split-flap tile.

The firmware started out as the ESP32-C6 port of the [posey-tube](https://github.com/nguyenchrisv/posey-tube) Pi service (posey-tube #12/#13, imported from 472b717). Its API is wire-compatible with posey-tube, so Bay Board's posey client works unchanged. posey-tube itself remains the Raspberry Pi 2 B general-purpose GPIO gateway.

- Firmware, wiring and OTA: [`firmware/README.md`](firmware/README.md)
- API surface vs. the Pi service: [`docs/ESP32C6.md`](docs/ESP32C6.md)
- Bring-up checklist: [`docs/BRINGUP.md`](docs/BRINGUP.md)
- USB provisioning (Wi-Fi, token, OTA password via hidden prompts): `scripts/provision.py`

## Tests
```
python -m pip install platformio==6.2.0 pytest
python -m platformio test -e native --project-dir firmware
python -m platformio run -e xiao_esp32c6 --project-dir firmware
python -m pytest -q tests/test_provision.py
```
