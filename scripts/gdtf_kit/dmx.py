"""DMX data of a fixture: what fixture/modes.py declares, what dmx_xml.py writes.

A Channel = one <DMXChannel> with a single <LogicalChannel> (the usual case; GDTF allows
several logical channels, never needed for a manual's DMX chart).
A Function = one <ChannelFunction>; its sets = <ChannelSet>.
DMX values are GDTF DMXValue strings "value/bytes": "128/1" = 8 bit 128 (byte mirrored
on 16 bit), "32768/2" = 16 bit. v(n) writes an 8 bit value.
"""
from dataclasses import dataclass, field
from typing import NamedTuple


def v(value):
    return f"{value}/1"


class ChannelSet(NamedTuple):
    name: str
    dmx_from: str
    phys_from: float | None = None
    phys_to: float | None = None
    slot: int | str | None = None    # WheelSlotIndex (1-based) or slot name of the function's wheel


@dataclass
class Function:
    name: str
    attr: str
    dmx_from: str = "0/1"
    default: str | None = None
    phys: tuple[float, float] | None = None       # PhysicalFrom, PhysicalTo
    original: str | None = None                   # OriginalAttribute: the manual's wording
    sets: list = field(default_factory=list)      # ChannelSet or plain tuples of its fields
    emitter: str | None = None
    filter: str | None = None
    wheel: str | None = None
    dmx_profile: str | None = None
    mode_master: tuple[str, str, str] | None = None   # (DMX channel name, ModeFrom, ModeTo)
    real_fade: float | None = None
    real_acceleration: float | None = None
    extra: dict = field(default_factory=dict)     # any other Table 60 attribute (Min, Max...)


@dataclass
class Channel:
    geometry: str
    attr: str                     # attribute of the logical channel
    functions: list
    snap: str | None = None       # Yes / No / On / Off
    master: str | None = None     # None / Grand / Group
    mib_fade: float | None = None
    dmx_change_time_limit: float | None = None
    highlight: str | None = None  # DMX value, or None for "None"
    initial: str | None = None    # name of the InitialFunction

    @property
    def name(self):
        """GDTF channel name rule: <Geometry>_<Attribute of the first logical channel>."""
        return f"{self.geometry}_{self.attr}"

    def function_link(self, function_name):
        return f"{self.name}.{self.attr}.{function_name}"


class Row(NamedTuple):
    offset: str | None            # "1" or "1,3" (coarse, fine) or None (virtual channel)
    channel: Channel
    dmx_break: int | str = 1      # int or "Overwrite"


class Relation(NamedTuple):
    name: str
    master: str                   # DMX channel name
    follower: str                 # "channel.logical.function" link
    type: str = "Multiply"        # Multiply / Override


class MacroStep(NamedTuple):
    duration: float               # seconds
    values: list                  # [(DMX channel name, DMXValue)]


class Macro(NamedTuple):
    name: str
    channel_function: str | None  # "channel.logical.function" link, optional
    steps: list                   # [MacroStep]


@dataclass
class Mode:
    name: str
    description: str
    rows: list                    # [Row]
    geometry: str = "Base"        # top-level geometry the mode drives
    relations: list = field(default_factory=list)
    macros: list = field(default_factory=list)


# ------------------------------------------------------------------ helpers
def fader(name, attr, byte_count=1, low="", high="", **kw):
    """0-max fader; optional named ends (like spec Listing 1: closed / open)."""
    sets = [(low, "0/1"), ("", f"1/{byte_count}"), (high, "255/1")] if low or high else []
    return Function(name, attr, sets=sets, **kw)


def ranged(name, attr, start, end=None, low="", high="", **kw):
    """Function over an 8 bit range [start, end]: named ends (slow / fast...)."""
    sets = [(low, v(start)), ("", v(start + 1)), (high, v(end))] if end is not None and (low or high) else []
    return Function(name, attr, v(start), sets=sets, **kw)


def control_macros(channel, hold_s=6, release_s=1, idle="0/1", skip_attr="NoFeature"):
    """One macro per setting of a "control / functions" channel: hold the value long enough
    for the fixture to accept it (manuals often say "after 3 / 5 seconds"), then idle."""
    macros = []
    for fn in channel.functions:
        if fn.attr == skip_attr:
            continue
        sets = [ChannelSet(*s) for s in fn.sets if (s[0] if isinstance(s, tuple) else s.name)]
        for setting in sets or [ChannelSet(fn.name, fn.dmx_from)]:
            steps = [MacroStep(hold_s, [(channel.name, setting.dmx_from)]),
                     MacroStep(release_s, [(channel.name, idle)])]
            macros.append(Macro(setting.name, channel.function_link(fn.name), steps))
    return macros


def rows(*pairs, dmx_break=1):
    """rows(("1,3", pan), ("2,4", tilt)) -> [Row] on one break."""
    return [Row(offset, channel, dmx_break) for offset, channel in pairs]
