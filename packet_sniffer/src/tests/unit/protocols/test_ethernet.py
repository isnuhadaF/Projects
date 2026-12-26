import pytest

from packet_sniffer.protocols.ethernet import (
    ETHERNET_HEADER_LENGTH,
    parse_ethernet,
)


def make_ethernet_frame(
    ethertype=0x0800,
    payload=b"\x45\x00\x00\x14",
):
    dst_mac = bytes.fromhex("AABBCCDDEEFF")
    src_mac = bytes.fromhex("112233445566")

    return (
        dst_mac
        + src_mac
        + ethertype.to_bytes(2, "big")
        + payload
    )


def test_parses_destination_mac():
    frame = make_ethernet_frame()

    result = parse_ethernet(frame)

    assert result.dst_mac == "aa:bb:cc:dd:ee:ff"


def test_parses_source_mac():
    frame = make_ethernet_frame()

    result = parse_ethernet(frame)

    assert result.src_mac == "11:22:33:44:55:66"


def test_parses_ethertype():
    frame = make_ethernet_frame(ethertype=0x0800)

    result = parse_ethernet(frame)

    assert result.ethertype == 0x0800


def test_extracts_payload():
    payload = b"\x45\x00\x00\x14"
    frame = make_ethernet_frame(payload=payload)

    result = parse_ethernet(frame)

    assert result.payload == payload


def test_preserves_unknown_ethertype():
    frame = make_ethernet_frame(ethertype=0x88B5)

    result = parse_ethernet(frame)

    assert result.ethertype == 0x88B5


def test_rejects_truncated_ethernet_header():
    frame = b"\x00" * 13

    with pytest.raises(ValueError, match="Truncated Ethernet"):
        parse_ethernet(frame)


def test_accepts_minimum_ethernet_header():
    frame = make_ethernet_frame(payload=b"")

    result = parse_ethernet(frame)

    assert len(frame) == ETHERNET_HEADER_LENGTH
    assert result.payload == b""