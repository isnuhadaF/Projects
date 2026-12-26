"""Entry point: read options, wire the parts together, start."""

import argparse
import sys
from scapy.error import Scapy_Exception
from packet_sniffer.capture.capture import frames
from packet_sniffer.core.sniffer import Sniffer


def main() -> None:
    parser = argparse.ArgumentParser(description="Passive anomaly sniffer")
    parser.add_argument("-i", "--index", type=int, help="adapter index")
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="print every packet, not only alerts"
    )
    args = parser.parse_args()

    print("Listening... Press Ctrl+C to stop.")

    try:
        Sniffer(frames(args.index), args.verbose).run()
    except (OSError, ValueError, Scapy_Exception) as error:
        sys.exit(f"Capture failed: {error}")


if __name__ == "__main__":
    main()
