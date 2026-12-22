"""Shared state of the description.xml checks: errors (rule violations) and warnings
(allowed by the spec but likely wrong, or refused by a known reader)."""


class Report:
    def __init__(self):
        self.errors, self.warnings, self.lines = [], [], []

    def check(self, condition, message):
        if not condition:
            self.errors.append(message)

    def warn(self, condition, message):
        if not condition:
            self.warnings.append(message)


def dmx_int(value):
    """'n/b' -> (n, b); the optional 's' (byte shifting) suffix is ignored."""
    number, count = value.split("/")
    return int(number), int(count.rstrip("s"))


def dmx_16(value):
    """DMXValue on a common 16 bit scale ('n/1' is byte mirrored: n * 257)."""
    n, count = dmx_int(value)
    return n * 257 if count == 1 else n >> (8 * (count - 2)) if count > 2 else n


def channel_name(channel):
    return f"{channel.get('Geometry')}_{channel.find('LogicalChannel').get('Attribute')}"
