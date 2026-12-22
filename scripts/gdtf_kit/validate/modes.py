"""DMX mode checks: channel names, function order, InitialFunction, address coverage per
break (GeometryReference breaks included), mode links (ModeMaster, relations, macros)."""
import re

from gdtf_kit.validate.core import channel_name, dmx_16, dmx_int

DMX_VALUE = re.compile(r"^\d+/[1-4]s?$")


def reference_breaks(geos):
    """{(referenced geometry, break): [DMXOffset of each instance]}"""
    result = {}
    for el, _ in geos.values():
        if el.tag == "GeometryReference":
            for br in el.findall("Break"):
                key = (el.get("Geometry"), int(br.get("DMXBreak")))
                result.setdefault(key, []).append(int(br.get("DMXOffset")))
    return result


def check_dmx_values(report, lc, where):
    """True when every DMXValue of the logical channel is well formed ('n/bytes')."""
    well_formed = True
    for el in lc.iter():
        for attr in ("DMXFrom", "Default", "ModeFrom", "ModeTo"):
            value = el.get(attr)
            ok = value is None or bool(DMX_VALUE.match(value))
            report.check(ok, f"{attr}='{value}' in {where} (DMXValue is 'value/bytes')")
            well_formed &= ok
    return well_formed


def check_function_order(report, lc, where):
    values = [dmx_16(fn.get("DMXFrom", "0/1")) for fn in lc]
    report.check(values == sorted(values) and len(set(values)) == len(values), f"function order {where}")
    for fn in lc:
        sets = [dmx_16(s.get("DMXFrom")) for s in fn.findall("ChannelSet")]
        report.check(sets == sorted(sets), f"channel set order {where}/{fn.get('Name')}")


def channel_addresses(report, channel, breaks, used, mode_name):
    if channel.get("Offset") in (None, "None"):
        return
    geometry, raw_break = channel.get("Geometry"), channel.get("DMXBreak", "1")
    dmx_break = 1 if raw_break == "Overwrite" else int(raw_break)
    for start in breaks.get((geometry, dmx_break), [1]):
        for offset in map(int, channel.get("Offset").split(",")):
            key = (dmx_break, start + offset - 1)
            report.check(key not in used, f"address {key} used twice in {mode_name}")
            used[key] = channel_name(channel)


def check_mode(report, mode, geos, breaks):
    mode_name, seen, used = mode.get("Name"), set(), {}
    report.check(mode.get("Geometry") in geos and geos[mode.get("Geometry")][1],
                 f"mode {mode_name}: geometry {mode.get('Geometry')} is not top level")
    for channel in mode.iter("DMXChannel"):
        lc, name = channel.find("LogicalChannel"), channel_name(channel)
        where = f"{mode_name}/{name}"
        report.check(name not in seen, f"duplicate channel {name} in {mode_name}")
        seen.add(name)
        report.check(channel.get("Geometry") in geos, f"geometry {channel.get('Geometry')} of {where}")
        if check_dmx_values(report, lc, where):
            check_function_order(report, lc, where)
        initial = channel.get("InitialFunction")
        if initial:
            parts = initial.split(".")
            report.check(len(parts) == 3 and parts[0] == name and parts[1] == lc.get("Attribute")
                         and any(fn.get("Name") == parts[2] for fn in lc), f"InitialFunction {initial}")
        channel_addresses(report, channel, breaks, used, mode_name)
    return used


def report_coverage(report, mode, used):
    for dmx_break in sorted({b for b, _ in used}):
        addresses = sorted(a for b, a in used if b == dmx_break)
        missing = sorted(set(range(1, addresses[-1] + 1)) - set(addresses))
        report.check(not missing, f"gap in {mode.get('Name')} break {dmx_break}: no channel at {missing}")
        report.lines.append(f"{mode.get('Name')}: break {dmx_break} -> {len(addresses)} channels")


def mode_targets(mode):
    """Link targets of a mode: channel names and 'channel.logical.function' paths."""
    targets = set()
    for channel in mode.iter("DMXChannel"):
        lc, name = channel.find("LogicalChannel"), channel_name(channel)
        targets.add(name)
        targets.update(f"{name}.{lc.get('Attribute')}.{fn.get('Name')}" for fn in lc)
    return targets


def check_mode_links(report, mode):
    targets, where = mode_targets(mode), mode.get("Name")
    for fn in mode.iter("ChannelFunction"):
        master = fn.get("ModeMaster")
        if master is None:
            continue
        report.check(master in targets, f"ModeMaster {master} in {where}")
        report.check(fn.get("ModeFrom") and fn.get("ModeTo")
                     and dmx_int(fn.get("ModeFrom"))[0] <= dmx_int(fn.get("ModeTo"))[0],
                     f"ModeFrom / ModeTo of {fn.get('Name')} in {where}")
    for relation in mode.iter("Relation"):
        report.check(relation.get("Master") in targets, f"relation master {relation.get('Master')} in {where}")
        report.check(relation.get("Follower") in targets, f"relation follower {relation.get('Follower')} in {where}")
    for macro in mode.iter("FTMacro"):
        report.check(macro.get("ChannelFunction") in targets | {None},
                     f"macro {macro.get('Name')} function link in {where}")
        for value in macro.iter("MacroDMXValue"):
            report.check(value.get("DMXChannel") in targets, f"macro {macro.get('Name')} channel in {where}")


def check_modes(report, fixture, geos):
    breaks = reference_breaks(geos)
    mode_names = [m.get("Name") for m in fixture.iter("DMXMode")]
    report.check(len(mode_names) == len(set(mode_names)), f"duplicate mode names {mode_names}")
    for mode in fixture.iter("DMXMode"):
        used = check_mode(report, mode, geos, breaks)
        report_coverage(report, mode, used)
        check_mode_links(report, mode)
