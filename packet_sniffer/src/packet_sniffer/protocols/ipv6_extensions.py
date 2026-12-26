"""Traverses IPv6 extension headers."""

from dataclasses import dataclass


HOP_BY_HOP = 0
ROUTING = 43
FRAGMENT = 44
ESP = 50
AH = 51
DESTINATION_OPTIONS = 60
NO_NEXT_HEADER = 59

EXTENSION_HEADERS = {
    HOP_BY_HOP,
    ROUTING,
    FRAGMENT,
    AH,
    DESTINATION_OPTIONS,
}


@dataclass(frozen=True, slots=True)
class IPv6ExtensionResult:
    """Result of traversing an IPv6 extension-header chain."""

    next_header: int
    payload: bytes
    fragment_offset: int | None
    more_fragments: bool
    fragment_identification: int | None
    extensions: tuple[int, ...]


def parse_ipv6_extensions(
    next_header: int,
    payload: bytes,
) -> IPv6ExtensionResult:
    """Traverse supported IPv6 extension headers."""

    extensions = []
    offset = 0
    first_header = True

    fragment_offset = None
    more_fragments = False
    fragment_identification = None

    while next_header in EXTENSION_HEADERS:
        if next_header == HOP_BY_HOP and not first_header:
            raise ValueError(
                "Hop-by-Hop Options header must appear first."
            )

        if next_header == FRAGMENT:
            if len(payload) - offset < 8:
                raise ValueError("Truncated IPv6 fragment header.")

            following_header = payload[offset]

            reserved_byte = payload[offset + 1]

            fragment_field = int.from_bytes(
                payload[offset + 2:offset + 4], "big"
            )

            reserved_bits = fragment_field & 0x0006

            if reserved_byte != 0 or reserved_bits != 0:
                raise ValueError("IPv6 fragment header contains nonzero reserved fields.")

            fragment_offset = (fragment_field >> 3) & 0x1FFF
            more_fragments = bool(fragment_field & 0x01)

            fragment_identification = int.from_bytes(
                payload[offset + 4:offset + 8], "big"
            )

            header_length = 8

        elif next_header == AH:
            if len(payload) - offset < 2:
                raise ValueError("Truncated IPv6 AH header.")

            following_header = payload[offset]
            header_length = (payload[offset + 1] + 2) * 4

        else:
            if len(payload) - offset < 2:
                raise ValueError("Truncated IPv6 extension header.")

            following_header = payload[offset]
            header_length = (payload[offset + 1] + 1) * 8

        if header_length > len(payload) - offset:
            raise ValueError("Invalid IPv6 extension header length.")

        extensions.append(next_header)

        offset += header_length
        next_header = following_header
        first_header = False

        # Non-initial fragments do not contain the start
        # of the original transport-layer header.
        if fragment_offset:
            break

    return IPv6ExtensionResult(
        next_header=next_header,
        payload=payload[offset:],
        fragment_offset=fragment_offset,
        more_fragments=more_fragments,
        fragment_identification=fragment_identification,
        extensions=tuple(extensions),
    )



