#!/usr/bin/env python3
"""Hardware regression checks for the Angel Island v2 schematic.

Run after generate_schematic.py:
    python hardware/v2/tools/test_schematic.py

The Q1 check uses KiCad's exported netlist, not drawing coordinates. It prevents
assigning a real 2N7002 SOT-23 footprint with source and drain swapped.
"""
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def check_q1_sot23_pinout(schematic: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="angel-island-v2-test-") as tmp:
        netlist = Path(tmp) / "angel_island_v2.xml"
        subprocess.run(
            [
                "kicad-cli", "sch", "export", "netlist",
                "--format", "kicadxml", "--output", str(netlist),
                str(schematic),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        root = ET.parse(netlist).getroot()

    q1_nodes = {}
    for net in root.findall("./nets/net"):
        for node in net.findall("node"):
            if node.attrib.get("ref") == "Q1":
                pin = node.attrib["pin"]
                if pin in q1_nodes:
                    raise AssertionError(f"Q1 pin {pin} appears more than once")
                q1_nodes[pin] = (net.attrib["name"], node.attrib.get("pinfunction"))

    expected = {
        "1": ("/USB_5V", "G"),
        "2": ("/GND", "S"),
        "3": ("/BOOST_EN", "D"),
    }
    if q1_nodes != expected:
        raise AssertionError(
            "Q1 must match 2N7002 SOT-23 G1/S2/D3 and connect "
            f"1→USB_5V, 2→GND, 3→BOOST_EN; got {q1_nodes!r}"
        )
    print("PASS: Q1 SOT-23 pad 1=G/USB_5V, pad 2=S/GND, pad 3=D/BOOST_EN")


def main() -> None:
    default = Path(__file__).resolve().parents[1] / "angel_island_v2.kicad_sch"
    schematic = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
    if not schematic.is_file():
        raise SystemExit(f"Schematic not found: {schematic}")
    check_q1_sot23_pinout(schematic)


if __name__ == "__main__":
    main()
