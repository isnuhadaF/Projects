import pytest

from packet_sniffer.protocols.ipv6_extensions import (
    AH,
    DESTINATION_OPTIONS,
    FRAGMENT,
    HOP_BY_HOP,
    ROUTING,
    parse_ipv6_extensions,
)


def make_extension(next_header, length=0):
    """Create an 8-byte IPv6 options-style extension header."""
    return bytes([next_header, length]) + b"\x00" * 6


def make_fragment(next_header=6, fragment_offset=0, more_fragments=False):
    fragment_field = (fragment_offset << 3) | int(more_fragments)

    return (
        bytes([next_header, 0])
        + fragment_field.to_bytes(2, "big")
        + (12345).to_bytes(4, "big")
    )


def test_parses_without_extension_headers():
    result = parse_ipv6_extensions(6, b"\x01\x02")

    assert result.next_header == 6
    assert result.payload == b"\x01\x02"
    assert result.extensions == ()


def test_parses_hop_by_hop_header():
    payload = make_extension(6) + b"TCP"

    result = parse_ipv6_extensions(HOP_BY_HOP, payload)

    assert result.next_header == 6
    assert result.payload == b"TCP"
    assert result.extensions == (HOP_BY_HOP,)


def test_parses_routing_header():
    payload = make_extension(6) + b"TCP"

    result = parse_ipv6_extensions(ROUTING, payload)

    assert result.next_header == 6
    assert result.payload == b"TCP"


def test_parses_destination_options_header():
    payload = make_extension(17) + b"UDP"

    result = parse_ipv6_extensions(DESTINATION_OPTIONS, payload)

    assert result.next_header == 17
    assert result.payload == b"UDP"


def test_parses_multiple_extension_headers():
    payload = (
        make_extension(ROUTING)
        + make_extension(6)
        + b"TCP"
    )

    result = parse_ipv6_extensions(HOP_BY_HOP, payload)

    assert result.next_header == 6
    assert result.payload == b"TCP"
    assert result.extensions == (HOP_BY_HOP, ROUTING)


def test_parses_fragment_header():
    payload = make_fragment(more_fragments=True) + b"TCP"

    result = parse_ipv6_extensions(FRAGMENT, payload)

    assert result.next_header == 6
    assert result.fragment_offset == 0
    assert result.more_fragments is True
    assert result.fragment_identification == 12345


def test_stops_at_non_initial_fragment():
    payload = make_fragment(fragment_offset=2) + b"FRAGMENT"

    result = parse_ipv6_extensions(FRAGMENT, payload)

    assert result.next_header == 6
    assert result.fragment_offset == 2
    assert result.payload == b"FRAGMENT"


def test_parses_authentication_header():
    # AH length field 1 represents a 12-byte header.
    ah_header = bytes([6, 1]) + b"\x00" * 10

    result = parse_ipv6_extensions(AH, ah_header + b"TCP")

    assert result.next_header == 6
    assert result.payload == b"TCP"


def test_rejects_truncated_extension_header():
    with pytest.raises(ValueError, match="Truncated IPv6 extension header"):
        parse_ipv6_extensions(HOP_BY_HOP, b"\x06")


def test_rejects_truncated_fragment_header():
    with pytest.raises(ValueError, match="Truncated IPv6 fragment header"):
        parse_ipv6_extensions(FRAGMENT, b"\x06" * 4)


def test_rejects_invalid_extension_length():
    payload = bytes([6, 2]) + b"\x00" * 6

    with pytest.raises(ValueError, match="Invalid IPv6 extension header length"):
        parse_ipv6_extensions(HOP_BY_HOP, payload)


def test_rejects_invalid_ah_length():
    payload = bytes([6, 5]) + b"\x00" * 10

    with pytest.raises(ValueError, match="Invalid IPv6 extension header length"):
        parse_ipv6_extensions(AH, payload)

def test_stops_at_esp():
    payload = b"\x01\x02\x03\x04"

    result = parse_ipv6_extensions(50, payload)

    assert result.next_header == 50
    assert result.payload == payload
    assert result.extensions == ()


def test_handles_no_next_header():
    payload = b"\x01\x02"

    result = parse_ipv6_extensions(59, payload)

    assert result.next_header == 59
    assert result.payload == payload
    assert result.extensions == ()

def test_rejects_nonzero_fragment_reserved_byte():
    payload = (
        bytes([6, 1])
        + b"\x00" * 2
        + (12345).to_bytes(4, "big")
    )

    with pytest.raises(ValueError, match="reserved"):
        parse_ipv6_extensions(FRAGMENT, payload)


def test_rejects_nonzero_fragment_reserved_bits():
    payload = (
        bytes([6, 0])
        + b"\x00\x02"
        + (12345).to_bytes(4, "big")
    )

    with pytest.raises(ValueError, match="reserved"):
        parse_ipv6_extensions(FRAGMENT, payload)


def test_rejects_hop_by_hop_header_after_another_extension():
    payload = make_extension(HOP_BY_HOP) + make_extension(6)

    with pytest.raises(ValueError, match="Hop-by-Hop"):
        parse_ipv6_extensions(ROUTING, payload)

def test_handles_extension_header_consuming_entire_payload():
    payload = make_extension(6)

    result = parse_ipv6_extensions(HOP_BY_HOP, payload)

    assert result.next_header == 6
    assert result.payload == b""
    assert result.extensions == (HOP_BY_HOP,)

