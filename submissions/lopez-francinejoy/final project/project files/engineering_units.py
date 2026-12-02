"""Unit conversions at presentation boundaries. The project and solver use SI."""
import re

METRIC = "Metric (SI)"
ENGLISH = "English (Imperial)"

# International foot, pound mass and standard gravity, as in the units reference.
FOOT = 0.3048
INCH = 0.0254
KIP = 0.45359237 * 9.80665
KSI = KIP / INCH ** 2 / 1000

# Each factor converts one English unit to the canonical quantity in the key.
ENGLISH_UNITS = {
    "m": ("ft", FOOT),
    "mm": ("in", 25.4),
    "m²": ("in²", INCH ** 2),
    "m⁴": ("in⁴", INCH ** 4),
    "m³": ("ft³", FOOT ** 3),
    "kg": ("lb", 0.45359237),
    "cm²": ("in²", 2.54 ** 2),
    "cm2": ("in²", 2.54 ** 2),
    "m^4": ("in⁴", INCH ** 4),
    "kN": ("kip", KIP),
    "kN/m": ("kip/ft", KIP / FOOT),
    "kN·m": ("kip·ft", KIP * FOOT),
    "kN.m": ("kip·ft", KIP * FOOT),
    "MPa": ("ksi", KSI),
    "kN/m³": ("pcf", KIP / 1000 / FOOT ** 3),
    "µ/°C": ("µ/°F", 1.8),
    "1e-6/C": ("µ/°F", 1.8),
    "Δ°C": ("Δ°F", 1 / 1.8),
}
MODEL_FIELD_UNITS = {
    **dict.fromkeys(("x_m", "y_m", "z_m", "x1_m", "y1_m", "z1_m", "x2_m", "y2_m", "z2_m"), "m"),
    "area_m2": "m²",
    **dict.fromkeys(("Iy_m4", "Iz_m4", "J_m4"), "m⁴"),
    **dict.fromkeys(("E_MPa", "G_MPa", "Fy_MPa", "Fu_MPa"), "MPa"),
    "unit_weight_kN_m3": "kN/m³",
    "alpha_micro_per_C": "µ/°C",
}
_QUANTITY_SUFFIXES = {
    "_kN_m3": ("_pcf", "kN/m³"), "_m3": ("_ft3", "m³"),
    "_m2": ("_in2", "m²"), "_kN": ("_kip", "kN"), "_kg": ("_lb", "kg"),
    "_m": ("_ft", "m"),
}
_HEADER = re.compile(r"^(.*) \(([^()]+)\)$")


def display_unit(unit, system):
    return ENGLISH_UNITS.get(unit, (unit, 1))[0] if system == ENGLISH else unit


def display_value(value, unit, system):
    if system == ENGLISH and unit in ENGLISH_UNITS:
        return value / ENGLISH_UNITS[unit][1]
    return value


def base_value(value, unit, system):
    if system == ENGLISH and unit in ENGLISH_UNITS:
        return value * ENGLISH_UNITS[unit][1]
    return value


def quantity_display(record, system):
    if system != ENGLISH:
        return record
    output = {}
    for key, value in record.items():
        suffix = next((end for end in _QUANTITY_SUFFIXES if key.endswith(end)), None)
        if suffix is not None:
            replacement, unit = _QUANTITY_SUFFIXES[suffix]
            key = key[:-len(suffix)] + replacement
            if isinstance(value, (float, int)):
                value = display_value(value, unit, system)
        output[key] = value
    return output


def display_header(header, system):
    match = _HEADER.fullmatch(header)
    if match and system == ENGLISH:
        label, unit = match.groups()
        return f"{label} ({display_unit(unit, system)})"
    return header


def display_rows(headers, rows, system):
    if system != ENGLISH:
        return headers, rows
    units = tuple(match[2] if (match := _HEADER.fullmatch(header)) else None for header in headers)
    converted = [
        tuple(display_value(value, unit, system) if isinstance(value, (float, int)) else value
              for value, unit in zip(row, units, strict=True)) for row in rows
    ]
    return tuple(display_header(header, system) for header in headers), converted


def write_quantities(writer, headers, system):
    """Write engineering CSV headers and return a writer for rows in canonical units."""
    suffixes = {"_kNm": ("_kipft", "kN·m"), "_kN": ("_kip", "kN"),
                "_m2": ("_in2", "m²"), "_m": ("_ft", "m")}
    conversions = []
    names = []
    for header in headers:
        suffix = next((key for key in suffixes if header.endswith(key)), None)
        match = _HEADER.fullmatch(header)
        if system == ENGLISH and suffix:
            replacement, unit = suffixes[suffix]
            names.append(header[:-len(suffix)] + replacement)
        else:
            unit = match[2] if match else None
            names.append(display_header(header, system))
        conversions.append(unit)
    writer.writerow(names)

    def convert(value, unit):
        if isinstance(value, (tuple, list)):
            return tuple(display_value(item, unit, system) for item in value)
        return display_value(value, unit, system) if value not in ("", None) else value

    def write(row):
        if system == ENGLISH:
            row = tuple(convert(value, unit) for value, unit in zip(row, conversions, strict=True))
        writer.writerow(row)

    return write
