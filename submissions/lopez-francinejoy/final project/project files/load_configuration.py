"""Project-local manual load cases and combination selection."""
import math

LOAD_KINDS = {
    "nodal_force": "kN", "nodal_moment": "kN.m",
    "member_point": "kN", "member_uniform": "kN/m",
}
CONFIG_KEYS = ("manual_cases", "user_combinations", "execute_combination_ids")


def unique_json_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Duplicate JSON field {key!r}")
        fields[key] = value
    return fields


def finite(value):
    if type(value) not in (float, int):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def named_records(records, fields, label):
    if not isinstance(records, list):
        raise ValueError(f"{label} must be a list")
    ids = set()
    for record in records:
        if not isinstance(record, dict) or set(record) != fields:
            raise ValueError(f"Invalid {label} record. Expected {sorted(fields)}")
        identifier = record["id"]
        if type(identifier) is not int or identifier < 100 or identifier in ids:
            raise ValueError(f"{label} IDs must be unique integers of 100 or greater")
        if not isinstance(record["name"], str) or not record["name"].strip():
            raise ValueError(f"{label} requires a name")
        ids.add(identifier)
    return ids


def validate_load_configuration(settings, nodes=None, members=None):
    manual = settings.get("manual_cases", [])
    custom = settings.get("user_combinations", [])
    ids = named_records(manual, {"id", "name", "loads"}, "Manual case")
    combo_ids = named_records(custom, {"id", "name", "factors"}, "User combination")
    for case in manual:
        loads = case["loads"]
        if not isinstance(loads, list) or not loads:
            raise ValueError(f"Manual case {case['id']} requires at least one assignment")
        seen = set()
        for load in loads:
            if not isinstance(load, dict) or load.get("kind") not in tuple(LOAD_KINDS):
                raise ValueError("Unsupported manual load kind")
            kind = load["kind"]
            fields = {"kind", "target", "direction", "value"}
            if kind == "member_point":
                fields.add("position")
            if set(load) != fields:
                raise ValueError(f"{kind} requires {sorted(fields)}")
            direction, target, value = load["direction"], load["target"], load["value"]
            if direction not in ("X+", "X-", "Y+", "Y-", "Z+", "Z-"):
                raise ValueError("Manual direction must be X+, X-, Y+, Y-, Z+ or Z-")
            if not finite(value) or value <= 0:
                raise ValueError("Manual magnitude must be finite and positive; use direction for its sign")
            if kind.startswith("nodal"):
                if type(target) is not int or (nodes is not None and target not in nodes):
                    raise ValueError(f"Unknown manual load node {target!r}")
            elif (not isinstance(target, str) or not target
                  or (members is not None and target not in members)):
                raise ValueError(f"Unknown manual load member {target!r}")
            position = load.get("position")
            if kind == "member_point" and (not finite(position) or not 0 <= position <= 1):
                raise ValueError("Point position must be a fraction in [0, 1] from member end i")
            key = (kind, target, direction, position)
            if key in seen:
                raise ValueError(f"Duplicate assignment in case {case['id']}; edit the original magnitude")
            seen.add(key)
    bridge_profile = settings.get("load_profile", "bridge") == "bridge"
    valid_cases = ids | (set(range(1, 10)) if bridge_profile else set())
    case_keys = {str(identifier) for identifier in valid_cases}
    for combo in custom:
        factors = combo["factors"]
        if not isinstance(factors, dict) or not factors:
            raise ValueError("User combination needs case factors")
        for case, factor in factors.items():
            if case not in case_keys:
                raise ValueError(f"Unknown combination case {case!r}")
            if not finite(factor) or factor == 0:
                raise ValueError("Combination factors must be finite and nonzero")
    selected = settings.get("execute_combination_ids")
    if selected is not None:
        valid = combo_ids | (set(range(1, 31)) if bridge_profile else set())
        if (not isinstance(selected, list) or
                any(type(item) is not int or item not in valid for item in selected)
                or len(set(selected)) != len(selected)):
            raise ValueError("Execution selection must contain unique defined combination IDs")
    return {key: settings[key] for key in CONFIG_KEYS if key in settings}
