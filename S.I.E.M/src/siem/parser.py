import re, ipaddress
from datetime import datetime


def parse_line(line: str, year: int) -> dict | None:
    parts = line.split(maxsplit=4)
    user = re.search(r"(?:for|user) (\S+) from", line)
    ip_address = re.search(r"from (\S+)", line)
    port = re.search(r"port (\d+)", line)

    if len(parts) < 5 or user is None or ip_address is None or port is None:
        return None

    port_number = int(port.group(1))

    try:
        ipaddress.ip_address(ip_address.group(1))
    except ValueError:
        return None

    if not 0 <= port_number <= 65535:
        return None

    month, day, clock = parts[0], parts[1], parts[2]

    try:
        timestamp = datetime.strptime(f"{year} {month} {day} {clock}", "%Y %b %d %H:%M:%S")
    except ValueError:
        return None

    return {"host" : parts[3],
            "username" : user.group(1),
            "source_ip": ip_address.group(1),
            "port" : port_number,
            "timestamp": timestamp
            }