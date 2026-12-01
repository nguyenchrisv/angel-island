#!/usr/bin/env python3
"""Generate hardware/v2/angel_island_v2.kicad_sch.

This is a reviewable native KiCad schematic for the Angel Island v2 macropad.
It intentionally uses simple, explicit symbols so that the file can be regenerated
and ERC-checked from source.  The six MX switches are shown logically; Christopher
owns the physical case and layout.
"""
from __future__ import annotations

import math
import uuid
from pathlib import Path

# ---------------------------------------------------------------------------
# Generic symbol builders
# ---------------------------------------------------------------------------

def prop(name: str, value: str, x: float, y: float, *, hide: bool = False) -> str:
    effect = '(effects (font (size 1.27 1.27))' + (' hide)' if hide else ')')
    return f'(property "{name}" "{value}" (at {x} {y} 0) {effect})'


def sym_def(name: str, ref: str, desc: str, body: str, pins: list[dict], *,
            width: float = 20, height: float = 20) -> str:
    """Build a simple rectangular KiCad symbol definition.

    Each pin dict: num,name,etype,x,y,rot.  Connection point is (x,y).
    """
    lib_name = f'AngelIsland:{name}'
    in_bom = 'no' if name == 'PWR_FLAG' else 'yes'
    items = [
        f'(symbol "{lib_name}"',
        '  (pin_names (offset 0.254))',
        f'  (exclude_from_sim no) (in_bom {in_bom}) (on_board yes)',
        prop('Reference', ref, width / 2, height / 2 + 2),
        prop('Value', name, width / 2, height / 2 + 5, hide=True),
        prop('Footprint', '', width / 2, height / 2 + 8, hide=True),
        prop('Datasheet', '', width / 2, height / 2 + 11, hide=True),
        prop('Description', desc, width / 2, height / 2 + 14, hide=True),
        f'  (symbol "{name}_0_1"',
        f'    (rectangle (start {-width/2} {height/2}) (end {width/2} {-height/2})',
        '      (stroke (width 0.254) (type default))',
        '      (fill (type background)))',
        body,
        '  )',
        '  (symbol "' + name + '_1_1"',
    ]
    for p in pins:
        items += [
            f'    (pin {p["etype"]} line',
            f'      (at {p["x"]} {p["y"]} {p["rot"]})',
            '      (length 7.62)',
            f'      (name "{p["name"]}" (effects (font (size 1.016 1.016)) hide))',
            f'      (number "{p["num"]}" (effects (font (size 1.016 1.016))))',
            '    )',
        ]
    items.append('  )')
    items.append(')')
    return '\n'.join(items)


def rect_module(name: str, ref: str, desc: str, width: float, height: float,
                left: list[tuple[str, str, str]], right: list[tuple[str, str, str]] = ()) -> str:
    """Build a module-like symbol.  left/right are (num,name,etype)."""
    pins = []
    n_left = len(left)
    for i, (num, name_, etype) in enumerate(left):
        y = (n_left - 1) * 10.16 / 2 - i * 10.16
        pins.append({'num': num, 'name': name_, 'etype': etype, 'x': -width / 2 - 7.62,
                     'y': y, 'rot': 0})
    n_right = len(right)
    for i, (num, name_, etype) in enumerate(right):
        y = (n_right - 1) * 10.16 / 2 - i * 10.16
        pins.append({'num': num, 'name': name_, 'etype': etype, 'x': width / 2 + 7.62,
                     'y': y, 'rot': 180})
    return sym_def(name, ref, desc, '', pins, width=width, height=height)


# Custom libraries ----------------------------------------------------------
LIB_SYMBOLS: list[str] = []

# Feather ESP32-S3 breakout
feather_left = [
    ('1', '+3V3', 'power_out'),
    ('2', 'GND', 'passive'),
    ('3', 'BAT', 'passive'),
    ('4', 'USB_5V', 'power_out'),
    ('5', 'GAUGE_SDA', 'no_connect'),
    ('6', 'GAUGE_SCL', 'no_connect'),
    ('7', 'EN', 'input'),
    ('8', 'GPIO7_NC', 'no_connect'),
]
feather_right = [
    ('A5', 'MX1_SW', 'bidirectional'),
    ('MO', 'MX2_SW', 'bidirectional'),
    ('SCK', 'MX3_SW', 'bidirectional'),
    ('D5', 'MX4_SW', 'bidirectional'),
    ('D6', 'MX5_SW', 'bidirectional'),
    ('D9', 'MX6_SW', 'bidirectional'),
    ('D10', 'LCD_SCK_F', 'output'),
    ('D11', 'LCD_MOSI_F', 'output'),
    ('D12', 'LCD_CS_F', 'output'),
    ('D13', 'LCD_DC_F', 'output'),
    ('A0', 'LCD_RST_F', 'output'),
    ('A1', 'LCD_BL_F', 'output'),
    ('A2', 'LCD_KEY_F', 'input'),
    ('A3', 'LED_DATA', 'output'),
    ('MISO', 'BOOST_OFF', 'open_collector'),
    ('TX', 'ENC_A_SW', 'bidirectional'),
    ('RX', 'ENC_B_SW', 'bidirectional'),
    ('A4', 'ENC_SW_SW', 'bidirectional'),
]
LIB_SYMBOLS.append(rect_module(
    'Feather_ESP32S3', 'U1',
    'Adafruit 5477 Feather ESP32-S3 (circuit block only; case and placement by Christopher)',
    91.44, 220, feather_left, feather_right))

# Waveshare 34168 ScreenKey Module B
screen_left = [
    ('1', '+3V3', 'power_in'),
    ('2', 'GND', 'power_in'),
    ('3', 'LCD_SCK', 'passive'),
    ('4', 'LCD_MOSI', 'passive'),
    ('5', 'LCD_CS', 'input'),
    ('6', 'LCD_DC', 'input'),
    ('7', 'LCD_RST', 'input'),
    ('8', 'LCD_BL', 'input'),
    ('9', 'LCD_KEY', 'output'),
]
LIB_SYMBOLS.append(rect_module(
    'Waveshare_34168', 'J1',
    'Waveshare ScreenKey Module B, 128x128 LCD + integrated key; not MX-compatible',
    53.34, 100, screen_left))

# Scroll encoder (mechanical block, circuit signal only)
encoder_left = [
    ('1', 'ENC_A', 'passive'),
    ('2', 'ENC_B', 'passive'),
    ('3', 'ENC_COMMON', 'passive'),
    ('4', 'ENC_SW1', 'passive'),
    ('5', 'ENC_SW2', 'passive'),
]
LIB_SYMBOLS.append(rect_module(
    'Scroll_Encoder', 'SW1',
    'Scroll wheel: EVQWGD001 (breadboard pair preferred) or SRBE110301 via carrier',
    50.8, 55, encoder_left))

# MX switch
LIB_SYMBOLS.append(sym_def(
    'MX_Switch', 'SW',
    'Cherry MX2A-L1NW or equivalent tactile switch; logical representation',
    '', [
        {'num': '1', 'name': 'ROW', 'etype': 'passive', 'x': -7.62, 'y': 0, 'rot': 0},
        {'num': '2', 'name': 'COL', 'etype': 'passive', 'x': 7.62, 'y': 0, 'rot': 180},
    ], width=17.78, height=12))

# Passive parts
LIB_SYMBOLS.append(sym_def(
    'R', 'R', 'Resistor', '', [
        {'num': '1', 'name': '~', 'etype': 'passive', 'x': -7.62, 'y': 0, 'rot': 0},
        {'num': '2', 'name': '~', 'etype': 'passive', 'x': 7.62, 'y': 0, 'rot': 180},
    ], width=17.78, height=10))
LIB_SYMBOLS.append(sym_def(
    'C', 'C', 'Capacitor', '', [
        {'num': '1', 'name': '~', 'etype': 'passive', 'x': -7.62, 'y': 0, 'rot': 0},
        {'num': '2', 'name': '~', 'etype': 'passive', 'x': 7.62, 'y': 0, 'rot': 180},
    ], width=17.78, height=10))
LIB_SYMBOLS.append(sym_def(
    'C_Polarized', 'C', 'Polarized capacitor', '', [
        {'num': '1', 'name': '+', 'etype': 'passive', 'x': -7.62, 'y': 0, 'rot': 0},
        {'num': '2', 'name': '-', 'etype': 'passive', 'x': 7.62, 'y': 0, 'rot': 180},
    ], width=17.78, height=12))
LIB_SYMBOLS.append(sym_def(
    'D_Schottky', 'D', 'Schottky diode', '', [
        {'num': '1', 'name': 'K', 'etype': 'passive', 'x': -7.62, 'y': 0, 'rot': 0},
        {'num': '2', 'name': 'A', 'etype': 'passive', 'x': 7.62, 'y': 0, 'rot': 180},
    ], width=17.78, height=10))
LIB_SYMBOLS.append(sym_def(
    'PTC_Resettable', 'F', 'Resettable fuse', '', [
        {'num': '1', 'name': 'IN', 'etype': 'passive', 'x': -7.62, 'y': 0, 'rot': 0},
        {'num': '2', 'name': 'OUT', 'etype': 'passive', 'x': 7.62, 'y': 0, 'rot': 180},
    ], width=17.78, height=10))
LIB_SYMBOLS.append(sym_def(
    'Battery_Cell', 'BT', 'LiPo / LiIon cell', '', [
        {'num': '1', 'name': '+', 'etype': 'passive', 'x': -7.62, 'y': 3.81, 'rot': 0},
        {'num': '2', 'name': '-', 'etype': 'passive', 'x': -7.62, 'y': -3.81, 'rot': 0},
    ], width=17.78, height=12))
LIB_SYMBOLS.append(sym_def(
    'PWR_FLAG', 'FLG', 'ERC power flag', '', [
        {'num': '1', 'name': 'PWR', 'etype': 'power_out', 'x': 0, 'y': -7.62, 'rot': 0},
    ], width=14, height=14))

# Q1 boost-disable NMOS. Match the physical 2N7002 SOT-23 pinout:
# pad 1 = gate, pad 2 = source, pad 3 = drain. Do not swap D/S here.
LIB_SYMBOLS.append(sym_def(
    'NMOS_GDS', 'Q', 'N-channel MOSFET; 2N7002 SOT-23 G1/S2/D3', '', [
        {'num': '1', 'name': 'G', 'etype': 'passive', 'x': -7.62, 'y': 5.08, 'rot': 0},
        {'num': '2', 'name': 'S', 'etype': 'passive', 'x': 7.62, 'y': -5.08, 'rot': 180},
        {'num': '3', 'name': 'D', 'etype': 'passive', 'x': 7.62, 'y': 5.08, 'rot': 180},
    ], width=17.78, height=16))

# SK6812MINI-E
sk_left = [
    ('1', 'VDD', 'power_in'),
    ('2', 'GND', 'power_in'),
]
sk_right = [
    ('3', 'DIN', 'passive'),
    ('4', 'DOUT', 'output'),
]
LIB_SYMBOLS.append(rect_module(
    'SK6812MINI_E', 'D',    'SK6812MINI-E RGB LED; hand-solderable package',
    35.56, 25, sk_left, sk_right))

# 74AHCT1G125 buffer
ahct_left = [
    ('1', 'OE', 'input'),
    ('2', 'A_IN', 'input'),
    ('3', 'GND', 'power_in'),
]
ahct_right = [
    ('4', 'Y_OUT', 'output'),
    ('5', 'VCC', 'power_in'),
]
LIB_SYMBOLS.append(rect_module(
    '74AHCT1G125', 'U2',
    '74AHCT1G125DBVR non-inverting buffer, active-low output enable',
    40.64, 35, ahct_left, ahct_right))

# MiniBoost 5.2 V
boost_left = [
    ('1', 'VIN', 'power_in'),
    ('2', 'GND', 'power_in'),
]
boost_right = [
    ('3', 'VOUT', 'power_out'),
    ('4', 'EN', 'passive'),
]
LIB_SYMBOLS.append(rect_module(
    'MiniBoost_5V2', 'U3',
    'Adafruit 4654 MiniBoost 5.2 V (TPS61023); high-current LED supply branch',
    40.64, 35, boost_left, boost_right))

# ---------------------------------------------------------------------------
# Schematic helpers
# ---------------------------------------------------------------------------

ROOT_UUID = str(uuid.uuid5(uuid.NAMESPACE_DNS, 'angel-island-v2-schematic'))


class Inst:
    def __init__(self, lib_id: str, ref: str, value: str, x: float, y: float):
        self.lib_id = lib_id
        self.ref = ref
        self.value = value
        # Snap all placement to the KiCad 1.27 mm grid.
        self.x = round(x / 1.27) * 1.27
        self.y = round(y / 1.27) * 1.27
        self.sym_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f'{lib_id}:{ref}:{x}:{y}'))
        self.pin_names: list[str] = []

    def pin(self, name: str) -> str:
        self.pin_names.append(name)
        return f'pin:{self.ref}:{name}'


def pin_point(inst: Inst, pin_name: str) -> tuple[float, float]:
    # Schematic transform: (x + lib_x, y - lib_y).  Positions mirror the symbol definitions.
    if inst.lib_id == 'AngelIsland:Feather_ESP32S3':
        for i, (_num, name, _t) in enumerate(feather_left):
            if name == pin_name:
                return inst.x - 45.72 - 7.62, inst.y - ((len(feather_left)-1)*10.16/2 - i*10.16)
        for i, (_num, name, _t) in enumerate(feather_right):
            if name == pin_name:
                return inst.x + 45.72 + 7.62, inst.y - ((len(feather_right)-1)*10.16/2 - i*10.16)
    if inst.lib_id == 'AngelIsland:Waveshare_34168':
        for i, (_num, name, _t) in enumerate(screen_left):
            if name == pin_name:
                return inst.x - 26.67 - 7.62, inst.y - ((len(screen_left)-1)*10.16/2 - i*10.16)
    if inst.lib_id == 'AngelIsland:Scroll_Encoder':
        for i, (_num, name, _t) in enumerate(encoder_left):
            if name == pin_name:
                return inst.x - 25.4 - 7.62, inst.y - ((len(encoder_left)-1)*10.16/2 - i*10.16)
    if inst.lib_id == 'AngelIsland:MX_Switch':
        if pin_name == '1': return inst.x - 7.62, inst.y
        if pin_name == '2': return inst.x + 7.62, inst.y
    if inst.lib_id in ('AngelIsland:R', 'AngelIsland:C', 'AngelIsland:C_Polarized',
                       'AngelIsland:D_Schottky', 'AngelIsland:PTC_Resettable'):
        if pin_name in ('1', '+', 'K', 'IN'): return inst.x - 7.62, inst.y
        if pin_name in ('2', '-', 'A', 'OUT'): return inst.x + 7.62, inst.y
    if inst.lib_id == 'AngelIsland:Battery_Cell':
        if pin_name == '+': return inst.x - 7.62, inst.y - 3.81
        if pin_name == '-': return inst.x - 7.62, inst.y + 3.81
    if inst.lib_id == 'AngelIsland:PWR_FLAG':
        return inst.x, inst.y + 7.62
    if inst.lib_id == 'AngelIsland:NMOS_GDS':
        if pin_name == 'G': return inst.x - 7.62, inst.y - 5.08
        if pin_name == 'D': return inst.x + 7.62, inst.y - 5.08
        if pin_name == 'S': return inst.x + 7.62, inst.y + 5.08
    if inst.lib_id == 'AngelIsland:SK6812MINI_E':
        if pin_name in ('1', '2'): return inst.x - 17.78 - 7.62, inst.y - 5.08 + (0 if pin_name == '1' else 10.16)
        if pin_name in ('3', '4'): return inst.x + 17.78 + 7.62, inst.y - 5.08 + (0 if pin_name == '3' else 10.16)
    if inst.lib_id == 'AngelIsland:74AHCT1G125':
        if pin_name in ('1', '2', '3'): return inst.x - 20.32 - 7.62, inst.y - 10.16 + (0 if pin_name == '1' else (10.16 if pin_name == '2' else 20.32))
        if pin_name in ('4', '5'): return inst.x + 20.32 + 7.62, inst.y - 5.08 + (0 if pin_name == '4' else 10.16)
    if inst.lib_id == 'AngelIsland:MiniBoost_5V2':
        if pin_name in ('1', '2'): return inst.x - 20.32 - 7.62, inst.y - 5.08 + (0 if pin_name == '1' else 10.16)
        if pin_name in ('3', '4'): return inst.x + 20.32 + 7.62, inst.y - 5.08 + (0 if pin_name == '3' else 10.16)
    raise KeyError((inst.lib_id, pin_name))


def label(net: str, x: float, y: float, *, left: bool = False) -> str:
    rot = 180 if left else 0
    justify = 'right bottom' if left else 'left bottom'
    return (f'(label "{net}" (at {x} {y} {rot}) '
            f'(effects (font (size 1.27 1.27)) (justify {justify})) (uuid '
            f'"{uuid.uuid5(uuid.NAMESPACE_DNS, f"label:{net}:{x}:{y}")}"))')


def wire(x1: float, y1: float, x2: float, y2: float) -> str:
    return (f'(wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) '
            f'(type default)) (uuid "{uuid.uuid5(uuid.NAMESPACE_DNS, f"wire:{x1}:{y1}:{x2}:{y2}")}"))')


def connect(inst: Inst, pin_name: str, net: str, *, direction: str = 'left', length: float = 5.08) -> list[str]:
    x, y = pin_point(inst, pin_name)
    if direction == 'left':
        lx, ly = x - length, y
        out = [wire(x, y, lx, ly), label(net, lx, ly, left=True)]
    elif direction == 'right':
        lx, ly = x + length, y
        out = [wire(x, y, lx, ly), label(net, lx, ly)]
    else:
        out = []
    return out


def no_connect(inst: Inst, pin_name: str) -> str:
    x, y = pin_point(inst, pin_name)
    return (f'(no_connect (at {x} {y}) (uuid '
            f'"{uuid.uuid5(uuid.NAMESPACE_DNS, f"nc:{inst.ref}:{pin_name}")}"))')


def instance(inst: Inst, page: int = 1) -> str:
    fields = [
        prop('Reference', inst.ref, inst.x, inst.y - 10),
        prop('Value', inst.value, inst.x, inst.y - 14),
        prop('Footprint', '', inst.x, inst.y - 18, hide=True),
        prop('Datasheet', '', inst.x, inst.y - 22, hide=True),
        prop('Description', '', inst.x, inst.y - 26, hide=True),
    ]
    pins = ' '.join(f'(pin "{p}" (uuid "{uuid.uuid5(uuid.NAMESPACE_DNS, f"pinuuid:{inst.ref}:{p}")}"))'
                    for p in inst.pin_names)
    in_bom = 'no' if inst.lib_id == 'AngelIsland:PWR_FLAG' else 'yes'
    return (
        f'(symbol (lib_id "{inst.lib_id}") (at {inst.x} {inst.y} 0) (unit 1)\n'
        f'  (exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (dnp no)\n'
        f'  (uuid "{inst.sym_uuid}")\n' + '\n'.join(fields) + '\n' + pins + '\n'
        f'  (instances (project "angel-island-v2" (path "/{ROOT_UUID}" '
        f'(reference "{inst.ref}") (unit 1))))\n'
        ')'
    )


# ---------------------------------------------------------------------------
# Circuit netlist (labels only; ERC follows the labels)
# ---------------------------------------------------------------------------

INSTRUCTIONS = [
    'CIRCUIT ONLY. Case and mechanical layout are Christopher\'s work.',
    'Key decision: Waveshare ScreenKey Module B (34168). Not MX-compatible.',
    'Native Feather I2C is SDA GPIO3 / SCL GPIO4 for the onboard battery gauge.',
    'Do not put the LCD rail or boost output directly on the Feather USB pin.',
    'LED power is diode-ORed: USB 5V through D8 and MiniBoost through D7.',
    'Q1 gate is driven directly by USB_5V; R2 holds it low when USB is absent.',
    'All switch inputs need firmware internal pull-ups (~45 k); switches short to GND.',
    'R10 (1 k) isolates GPIO37 from BOOST_EN; open-drain firmware is mandatory.',
    'F1 is 1.1 A hold; firmware caps LEDs at 400 mA battery-only / 150 mA on USB; stop at 500 mA.',
    'Q1 SOT-23 pads: 1=G (USB_5V), 2=S (GND), 3=D (BOOST_EN).',
    'HAZARD: lithium cell, charging, and high LED current; bring-up by Christopher only.',
]


def build() -> str:
    u1 = Inst('AngelIsland:Feather_ESP32S3', 'U1', 'Adafruit 5477 Feather ESP32-S3', 120, 150)
    j1 = Inst('AngelIsland:Waveshare_34168', 'J1', 'Waveshare 34168 ScreenKey B', 270, 110)
    sw_enc = Inst('AngelIsland:Scroll_Encoder', 'SW1', 'EVQWGD001 (or SRBE carrier)', 270, 205)
    u2 = Inst('AngelIsland:74AHCT1G125', 'U2', '74AHCT1G125DBVR', 425, 205)
    u3 = Inst('AngelIsland:MiniBoost_5V2', 'U3', 'Adafruit 4654 MiniBoost 5.2V', 425, 255)
    bt1 = Inst('AngelIsland:Battery_Cell', 'BT1', 'LiPo 1200 mAh protected', 340, 275)
    q1 = Inst('AngelIsland:NMOS_GDS', 'Q1', '2N7002-7-F', 470, 190)
    flg_gnd = Inst('AngelIsland:PWR_FLAG', 'FLG1', 'PWR_FLAG', 30, 220)
    d7 = Inst('AngelIsland:D_Schottky', 'D7', 'SD1206S020S1R0', 500, 275)
    d8 = Inst('AngelIsland:D_Schottky', 'D8', 'SD1206S020S1R0', 500, 305)
    f1 = Inst('AngelIsland:PTC_Resettable', 'F1', 'MF-NSMF110-2 1.1A', 445, 300)
    f2 = Inst('AngelIsland:PTC_Resettable', 'F2', '1206L075THYR 0.75A', 445, 325)
    r1 = Inst('AngelIsland:R', 'R1', '330R LED data', 360, 145)
    r2 = Inst('AngelIsland:R', 'R2', '100K Q1 gate pulldown', 470, 360)
    r4 = Inst('AngelIsland:R', 'R4', '10K boost-enable pullup', 470, 215)
    r10 = Inst('AngelIsland:R', 'R10', '1K GPIO37 isolation', 550, 215)
    r5 = Inst('AngelIsland:R', 'R5', '33R LCD SCK', 330, 110)
    r6 = Inst('AngelIsland:R', 'R6', '33R LCD MOSI', 385, 110)
    r7 = Inst('AngelIsland:R', 'R7', '10K LCD BL pullup', 440, 110)
    r8 = Inst('AngelIsland:R', 'R8', '10K LCD RST pullup', 495, 110)
    r9 = Inst('AngelIsland:R', 'R9', '10K LCD CS pullup', 550, 110)
    c1 = Inst('AngelIsland:C', 'C1', '100nF LCD bulk', 270, 75)
    c2 = Inst('AngelIsland:C', 'C2', '100nF LCD bypass', 300, 75)
    c3 = Inst('AngelIsland:C', 'C3', '100nF LED VDD', 330, 75)
    c4 = Inst('AngelIsland:C', 'C4', '100nF LED VDD', 360, 75)
    c5 = Inst('AngelIsland:C', 'C5', '100nF LED VDD', 390, 75)
    c6 = Inst('AngelIsland:C', 'C6', '100nF LED VDD', 420, 75)
    c7 = Inst('AngelIsland:C_Polarized', 'C7', '470uF 10V LED bulk', 450, 75)
    c8 = Inst('AngelIsland:C', 'C8', '100nF buffer bypass', 480, 75)
    sws = [Inst('AngelIsland:MX_Switch', f'SW{i+2}', 'Cherry MX2A-L1NW', 30, 60 + 20 * i) for i in range(6)]
    leds = [Inst('AngelIsland:SK6812MINI_E', f'D{i}', 'SK6812MINI-E', 270, 250 + 15 * (i - 1)) for i in range(1, 7)]

    items: list[str] = []
    # Main module connections
    items += connect(u1, '+3V3', '+3V3', direction='left')
    items += connect(u1, 'GND', 'GND', direction='left')
    items += connect(u1, 'BAT', 'BAT', direction='left')
    items += connect(u1, 'USB_5V', 'USB_5V', direction='left')
    items.append(no_connect(u1, 'GAUGE_SDA'))
    items.append(no_connect(u1, 'GAUGE_SCL'))
    items.append(no_connect(u1, 'EN'))
    items.append(no_connect(u1, 'GPIO7_NC'))
    for pin, net in [
        ('MX1_SW', 'MX1_SW'), ('MX2_SW', 'MX2_SW'), ('MX3_SW', 'MX3_SW'),
        ('MX4_SW', 'MX4_SW'), ('MX5_SW', 'MX5_SW'), ('MX6_SW', 'MX6_SW'),
        ('LCD_SCK_F', 'LCD_SCK_F'), ('LCD_MOSI_F', 'LCD_MOSI_F'),
        ('LCD_CS_F', 'LCD_CS'), ('LCD_DC_F', 'LCD_DC'),
        ('LCD_RST_F', 'LCD_RST'), ('LCD_BL_F', 'LCD_BL'),
        ('LCD_KEY_F', 'LCD_KEY'), ('LED_DATA', 'LED_DATA'),
        ('BOOST_OFF', 'BOOST_OFF_GPIO'), ('ENC_A_SW', 'ENC_A_SW'),
        ('ENC_B_SW', 'ENC_B_SW'), ('ENC_SW_SW', 'ENC_SW_SW'),
    ]:
        items += connect(u1, pin, net, direction='right')

    for pin, net in [
        ('+3V3', '+3V3'), ('GND', 'GND'), ('LCD_SCK', 'LCD_SCK'), ('LCD_MOSI', 'LCD_MOSI'),
        ('LCD_CS', 'LCD_CS'), ('LCD_DC', 'LCD_DC'), ('LCD_RST', 'LCD_RST'), ('LCD_BL', 'LCD_BL'),
        ('LCD_KEY', 'LCD_KEY'),
    ]:
        items += connect(j1, pin, net, direction='left')

    for pin, net in [
        ('ENC_A', 'ENC_A_SW'), ('ENC_B', 'ENC_B_SW'), ('ENC_COMMON', 'GND'),
        ('ENC_SW1', 'ENC_SW_SW'), ('ENC_SW2', 'GND'),
    ]:
        items += connect(sw_enc, pin, net, direction='left')

    for i, sw in enumerate(sws, start=1):
        items += connect(sw, '1', f'MX{i}_SW', direction='left')
        items += connect(sw, '2', 'GND', direction='right')

    for i, led in enumerate(leds, start=1):
        items += connect(led, '1', '+5V_FUSED', direction='left')
        items += connect(led, '2', 'GND', direction='left')
        items += connect(led, '3', f'LED_D{i-1}', direction='right')
        if i < 6:
            items += connect(led, '4', f'LED_D{i}', direction='right')
        else:
            items.append(no_connect(led, '4'))

    items += connect(u2, '1', 'GND', direction='left')
    items += connect(u2, '2', 'LED_DATA', direction='left')
    items += connect(u2, '3', 'GND', direction='left')
    items += connect(u2, '4', 'LED_BUF', direction='right')
    items += connect(u2, '5', '+5V_FUSED', direction='right')

    items += connect(r1, '1', 'LED_BUF', direction='left')
    items += connect(r1, '2', 'LED_D0', direction='right')

    items += connect(f1, 'IN', 'BAT', direction='left')
    items += connect(f1, 'OUT', 'BOOST_VIN', direction='right')
    items += connect(u3, '1', 'BOOST_VIN', direction='left')
    items += connect(u3, '2', 'GND', direction='left')
    items += connect(u3, '3', 'BOOST_5V', direction='right')
    items += connect(u3, '4', 'BOOST_EN', direction='right')

    items += connect(bt1, '+', 'BAT', direction='left')
    items += connect(bt1, '-', 'GND', direction='left')

    # Power ORing and fusing
    items += connect(d7, 'K', 'LED_5V_COMMON', direction='left')
    items += connect(d7, 'A', 'BOOST_5V', direction='right')
    items += connect(d8, 'K', 'LED_5V_COMMON', direction='left')
    items += connect(d8, 'A', 'USB_5V', direction='right')
    items += connect(f2, 'IN', 'LED_5V_COMMON', direction='left')
    items += connect(f2, 'OUT', '+5V_FUSED', direction='right')

    # USB directly drives Q1's gate; R10 limits GPIO37/Q1 contention current.
    items += connect(r2, '1', 'USB_5V', direction='left')
    items += connect(r2, '2', 'GND', direction='right')
    items += connect(r4, '1', '+3V3', direction='left')
    items += connect(r4, '2', 'BOOST_EN', direction='right')
    items += connect(r10, '1', 'BOOST_OFF_GPIO', direction='left')
    items += connect(r10, '2', 'BOOST_EN', direction='right')

    # Pull-ups / series resistors on LCD control lines
    items += connect(r5, '1', 'LCD_SCK_F', direction='left')
    items += connect(r5, '2', 'LCD_SCK', direction='right')
    items += connect(r6, '1', 'LCD_MOSI_F', direction='left')
    items += connect(r6, '2', 'LCD_MOSI', direction='right')
    items += connect(r7, '1', '+3V3', direction='left')
    items += connect(r7, '2', 'LCD_BL', direction='right')
    items += connect(r8, '1', '+3V3', direction='left')
    items += connect(r8, '2', 'LCD_RST', direction='right')
    items += connect(r9, '1', '+3V3', direction='left')
    items += connect(r9, '2', 'LCD_CS', direction='right')

    # Decoupling / bulk
    for c in (c1, c2, c3, c4, c5, c6, c7, c8):
        items += connect(c, '1', '+5V_FUSED' if c is not c1 and c is not c2 else '+3V3',
                         direction='left')
        items += connect(c, '2', 'GND', direction='right')

    # Q1 USB-present boost disable
    items += connect(q1, 'G', 'USB_5V', direction='left')
    items += connect(q1, 'D', 'BOOST_EN', direction='right')
    items += connect(q1, 'S', 'GND', direction='right')

    # Power flags
    items += connect(flg_gnd, '1', 'GND', direction='right', length=12.7)
    flg_bat = Inst('AngelIsland:PWR_FLAG', 'FLG2', 'PWR_FLAG', 30, 245)
    flg_5v = Inst('AngelIsland:PWR_FLAG', 'FLG3', 'PWR_FLAG', 30, 270)
    flg_boost = Inst('AngelIsland:PWR_FLAG', 'FLG4', 'PWR_FLAG', 30, 295)
    items += connect(flg_bat, '1', 'BAT', direction='right', length=12.7)
    items += connect(flg_5v, '1', '+5V_FUSED', direction='right', length=12.7)
    items += connect(flg_boost, '1', 'BOOST_VIN', direction='right', length=12.7)

    for inst in [u1, j1, sw_enc, u2, u3, bt1, q1, d7, d8, f1, f2, r1, r2, r4, r10,
                 r5, r6, r7, r8, r9, c1, c2, c3, c4, c5, c6, c7, c8, flg_bat, flg_5v,
                 *sws, *leds]:
        inst.pin_names = [p['name'] for p in []]  # pins auto-populated below

    # Instance pin names must exist for stable uuids.
    pin_name_map = {
        'AngelIsland:Feather_ESP32S3': [p[1] for p in feather_left] + [p[1] for p in feather_right],
        'AngelIsland:Waveshare_34168': [p[1] for p in screen_left],
        'AngelIsland:Scroll_Encoder': [p[1] for p in encoder_left],
        'AngelIsland:MX_Switch': ['1', '2'],
        'AngelIsland:R': ['1', '2'],
        'AngelIsland:C': ['1', '2'],
        'AngelIsland:C_Polarized': ['+', '-'],
        'AngelIsland:D_Schottky': ['K', 'A'],
        'AngelIsland:PTC_Resettable': ['IN', 'OUT'],
        'AngelIsland:Battery_Cell': ['+', '-'],
        'AngelIsland:PWR_FLAG': ['1'],
        'AngelIsland:NMOS_GDS': ['G', 'D', 'S'],
        'AngelIsland:SK6812MINI_E': ['1', '2', '3', '4'],
        'AngelIsland:74AHCT1G125': ['1', '2', '3', '4', '5'],
        'AngelIsland:MiniBoost_5V2': ['1', '2', '3', '4'],
    }
    all_insts = [u1, j1, sw_enc, u2, u3, bt1, q1, d7, d8, f1, f2, r1, r2, r4, r10, flg_gnd,
                 r5, r6, r7, r8, r9, c1, c2, c3, c4, c5, c6, c7, c8, flg_bat, flg_5v,
                 flg_boost, *sws, *leds]
    for inst in all_insts:
        inst.pin_names = pin_name_map[inst.lib_id]

    text_blocks = []
    y = 340
    for text in INSTRUCTIONS:
        text_blocks.append(
            f'(text "{text}" (exclude_from_sim no) (at 25 {y} 0) '
            '(effects (font (size 1.27 1.27)) (justify left bottom)) (uuid '
            f'"{uuid.uuid5(uuid.NAMESPACE_DNS, f"text:{y}")}"))'
        )
        y += 7

    lib_symbols = '\n'.join(LIB_SYMBOLS)
    instances = '\n'.join(instance(i) for i in all_insts)
    return (
        '(kicad_sch\n'
        '  (version 20241209)\n'
        '  (generator "eeschema")\n'
        '  (generator_version "9.0")\n'
        f'  (uuid "{ROOT_UUID}")\n'
        '  (paper "A2")\n'
        '  (title_block\n'
        '    (title "Angel Island v2 Macropad — Feather ESP32-S3 circuit")\n'
        '    (date "2026-12-01")\n'
        '    (rev "A2")\n'
        '    (company "Onyx")\n'
        '  )\n'
        f'  (lib_symbols\n{lib_symbols}\n  )\n'
        + '\n'.join(text_blocks) + '\n'
        + '\n'.join(items) + '\n'
        + instances + '\n'
        '  (sheet_instances (path "/" (page "1")))\n'
        '  (embedded_fonts no)\n'
        ')\n'
    )


if __name__ == '__main__':
    base = Path(__file__).resolve().parents[1]
    out = base / 'angel_island_v2.kicad_sch'
    out.write_text(build())
    (base / 'AngelIsland.kicad_sym').write_text(
        '(kicad_symbol_lib\n'
        '  (version 20241209)\n'
        '  (generator "AngelIsland")\n'
        '  (generator_version "9.0")\n'
        + '\n'.join(LIB_SYMBOLS) + '\n'
        ')\n'
    )
    (base / 'sym-lib-table').write_text(
        '(sym_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "AngelIsland")(type "KiCad")(uri "${KIPRJMOD}/AngelIsland.kicad_sym")(options "")(descr "Angel Island custom symbols"))\n'
        ')\n'
    )
    print(f'wrote {out}')
