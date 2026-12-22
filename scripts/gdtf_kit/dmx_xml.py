"""<DMXModes>: channels, logical channels, functions and sets, relations, then macros."""
from gdtf_kit.dmx import ChannelSet
from gdtf_kit.xml_kit import fmt, sub


def number(value):
    return None if value is None else fmt(value) if isinstance(value, float) else value


def slot_index(wheels, wheel_name, slot):
    """WheelSlotIndex of a ChannelSet: an int as is, a slot name looked up in the wheel."""
    if slot is None or isinstance(slot, int):
        return slot
    names = [s.name for s in wheels[wheel_name].slots]
    if slot not in names:
        raise ValueError(f"slot '{slot}' not in wheel '{wheel_name}' ({names})")
    return names.index(slot) + 1


def channel_set(function_node, raw, fn, wheels):
    s = raw if isinstance(raw, ChannelSet) else ChannelSet(*raw)
    sub(function_node, "ChannelSet", Name=s.name, DMXFrom=s.dmx_from,
        PhysicalFrom=number(s.phys_from), PhysicalTo=number(s.phys_to),
        WheelSlotIndex=slot_index(wheels, fn.wheel, s.slot))


def channel_function(logical, fn, wheels):
    phys_from, phys_to = fn.phys or (None, None)
    master, mode_from, mode_to = fn.mode_master or (None, None, None)
    node = sub(logical, "ChannelFunction", Name=fn.name, Attribute=fn.attr,
               OriginalAttribute=fn.original, DMXFrom=fn.dmx_from, Default=fn.default,
               PhysicalFrom=number(phys_from), PhysicalTo=number(phys_to),
               RealFade=fn.real_fade, RealAcceleration=fn.real_acceleration, Wheel=fn.wheel,
               Emitter=fn.emitter, Filter=fn.filter, ModeMaster=master, ModeFrom=mode_from,
               ModeTo=mode_to, DMXProfile=fn.dmx_profile, **fn.extra)
    for raw in fn.sets:
        channel_set(node, raw, fn, wheels)


def dmx_channel(channels_node, row, wheels):
    channel = row.channel
    initial = channel.function_link(channel.initial) if channel.initial else None
    node = sub(channels_node, "DMXChannel", DMXBreak=row.dmx_break, Offset=row.offset or "None",
               InitialFunction=initial, Highlight=channel.highlight or "None",
               Geometry=channel.geometry)
    logical = sub(node, "LogicalChannel", Attribute=channel.attr, Snap=channel.snap,
                  Master=channel.master, MibFade=channel.mib_fade,
                  DMXChangeTimeLimit=channel.dmx_change_time_limit)
    for fn in channel.functions:
        channel_function(logical, fn, wheels)


def macros(mode_node, mode):
    if not mode.macros:
        return
    node = sub(mode_node, "FTMacros")
    for macro in mode.macros:
        macro_node = sub(node, "FTMacro", Name=macro.name, ChannelFunction=macro.channel_function)
        steps = sub(macro_node, "MacroDMX")
        for step in macro.steps:
            step_node = sub(steps, "MacroDMXStep", Duration=step.duration)
            for channel_name, value in step.values:
                sub(step_node, "MacroDMXValue", Value=value, DMXChannel=channel_name)


def dmx_modes(fixture, modes, wheels):
    """modes: [dmx.Mode]; wheels: {name: wheels.Wheel}, to resolve slot names."""
    node = sub(fixture, "DMXModes")
    for mode in modes:
        mode_node = sub(node, "DMXMode", Name=mode.name, Description=mode.description,
                        Geometry=mode.geometry)
        channels_node = sub(mode_node, "DMXChannels")
        for row in mode.rows:
            dmx_channel(channels_node, row, wheels)
        if mode.relations:
            relations = sub(mode_node, "Relations")
            for r in mode.relations:
                sub(relations, "Relation", Name=r.name, Master=r.master, Follower=r.follower, Type=r.type)
        macros(mode_node, mode)
