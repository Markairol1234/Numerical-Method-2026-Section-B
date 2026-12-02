"""Validated CSV inputs for the academic frame solver."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from hashlib import sha256
from math import dist, isfinite
from pathlib import Path


FILES = ("nodes.csv", "members.csv", "supports.csv", "sections.csv",
         "materials.csv", "visual_context.csv")
FLAGS = ("UX", "UY", "UZ", "RX", "RY", "RZ")
DRAWN_FRAME = "DRAWN_FRAME"
LEGACY_SUPPORTS = frozenset((638, 639, 640, 641, 642, 643, 426, 510,
                             856, 857, 858, 859, 860, 861, 644, 728))


class DatabaseError(ValueError):
    """A critical input diagnostic. Analysis cannot proceed."""


def fingerprint(directory):
    """Detect changes to the loaded inputs without relying on timestamps."""
    return tuple((name, sha256(path.read_bytes()).hexdigest() if path.is_file() else None)
                 for name in (*FILES, "project.json") if (path := Path(directory) / name))


@dataclass(frozen=True)
class ModelDatabase:
    nodes: dict
    members: list
    groups: dict
    supports: dict
    support_status: dict
    sections: dict
    materials: dict
    section_ids: dict
    material_ids: dict
    visual_context: list
    warnings: tuple[str, ...]


def _table(directory, name, required):
    path = directory / name
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            header = reader.fieldnames or []
            missing = sorted(set(required) - set(header))
            if missing or len(set(header)) != len(header) or "" in header:
                raise DatabaseError(f"{name}: header missing {missing} or contains blank/duplicate fields")
            records = []
            for row in reader:
                label = f"{name}:{reader.line_num}"
                if None in row or any(value is None for value in row.values()):
                    raise DatabaseError(f"{label}: malformed CSV record (column count)")
                records.append((label, {key: value.strip() for key, value in row.items()}))
            return header, records
    except (OSError, UnicodeError, csv.Error) as error:
        raise DatabaseError(f"{name}: {error}") from error


def _value(row, key, label):
    value = row.get(key)
    if not value:
        raise DatabaseError(f"{label}: {key} is required")
    return value


def _number(row, key, label, *, bounds=None, optional=False):
    if optional and not row.get(key):
        return None
    try:
        value = float(_value(row, key, label))
    except ValueError as error:
        raise DatabaseError(f"{label}: {key} must be numeric") from error
    if not isfinite(value) or (bounds is not None and not bounds(value)):
        raise DatabaseError(f"{label}: {key} has invalid value {value}")
    return value


def _id(row, key, label, *, numeric=False):
    value = _value(row, key, label)
    if numeric:
        if not value.isascii() or not value.isdecimal() or int(value) < 1:
            raise DatabaseError(f"{label}: {key} must be a positive integer")
        return int(value)
    return value


def _unique(table, key, label, field):
    if key in table:
        raise DatabaseError(f"{label}: duplicate {field} {key!r}")


def _reference(table, key, label, field):
    if key not in table:
        raise DatabaseError(f"{label}: {field} {key!r} does not exist")


def _sections(directory, allow_incomplete=False):
    result = {}
    fields = ("section_id", "name", "shape_classification", "area_m2", "Iy_m4",
              "Iz_m4", "J_m4", "torsion_basis", "source", "verification_status", "notes")
    for label, row in _table(directory, "sections.csv", fields)[1]:
        key = _id(row, "section_id", label)
        _unique(result, key, label, "section_id")
        a, iy, iz, j = (_number(row, field, label, bounds=lambda x: x > 0)
                       for field in ("area_m2", "Iy_m4", "Iz_m4", "J_m4"))
        mode = _value(row, "torsion_basis", label)
        if mode not in {"legacy_polar", "catalog_J"}:
            raise DatabaseError(f"{label}: unsupported torsion_basis {mode!r}")
        result[key] = {
            "type": _value(row, "shape_classification", label),
            "label_metric": _value(row, "name", label),
            "A": a, "Iy": iy, "Iz": iz, "J": j, "torsion_basis": mode,
            "A_mm2": a * 1e6, "Ix_1e6mm4": iz * 1e6, "Iy_1e6mm4": iy * 1e6,
            "A_in2": a / 0.0254**2, "Ix_in4": iz / 0.0254**4, "W_kgm": None,
            "source": _value(row, "source", label),
            "verification_status": _value(row, "verification_status", label),
            "notes": row["notes"],
        }
    if not result and not allow_incomplete:
        raise DatabaseError("sections.csv: no section records")
    return result


def _materials(directory, allow_incomplete=False):
    result = {}
    fields = ("material_id", "name", "designation", "E_MPa", "G_MPa",
              "poisson_ratio", "Fy_MPa", "Fu_MPa", "unit_weight_kN_m3",
              "alpha_micro_per_C", "source", "verification_status", "notes")
    for label, row in _table(directory, "materials.csv", fields)[1]:
        key = _id(row, "material_id", label)
        _unique(result, key, label, "material_id")
        values = {
            k: _number(row, k, label, bounds=lambda x: x > 0)
            for k in ("E_MPa", "G_MPa", "Fy_MPa", "Fu_MPa")
        }
        if values["Fu_MPa"] < values["Fy_MPa"]:
            raise DatabaseError(f"{label}: Fu_MPa must be at least Fy_MPa")
        result[key] = {
            **values, "name": _value(row, "name", label),
            "type": _value(row, "designation", label),
            "Nu": _number(row, "poisson_ratio", label, bounds=lambda x: -1 < x < 0.5,
                          optional=True),
            "density_kNm3": _number(row, "unit_weight_kN_m3", label, bounds=lambda x: x > 0),
            "therm_1e-6_C": _number(row, "alpha_micro_per_C", label),
            "source": _value(row, "source", label),
            "verification_status": _value(row, "verification_status", label),
            "notes": row["notes"],
        }
    if not result and not allow_incomplete:
        raise DatabaseError("materials.csv: no material records")
    return result


def load_database(directory, legacy_sections, legacy_materials, group_sections,
                  group_materials, *, allow_incomplete=False):
    directory = Path(directory)
    nodes, supports, support_status, groups, sections_by_member, materials_by_member = (
        {}, {}, {}, {}, {}, {}
    )
    warnings = []
    for label, row in _table(directory, "nodes.csv", ("node_id", "x_m", "y_m", "z_m"))[1]:
        key = _id(row, "node_id", label, numeric=True)
        _unique(nodes, key, label, "node_id")
        nodes[key] = tuple(_number(row, field, label) for field in ("x_m", "z_m", "y_m"))
    if not nodes and not allow_incomplete:
        raise DatabaseError("nodes.csv: analytical nodes are required")

    header, rows = _table(directory, "supports.csv", ("node_id", "status"))
    legacy_supports = set(header) == {"node_id", "restraint", "status"}
    for label, row in rows:
        key = _id(row, "node_id", label, numeric=True)
        _unique(supports, key, label, "support node_id")
        _reference(nodes, key, label, "node_id")
        if legacy_supports:
            if key not in LEGACY_SUPPORTS or row["restraint"] != "TBD":
                raise DatabaseError(f"{label}: unrecognized legacy support definition")
            flags = (1, 1, 1, 0, 0, 0)
        else:
            if "notes" not in header:
                raise DatabaseError("supports.csv: notes field is required")
            flags = tuple(_value(row, flag, label) for flag in FLAGS)
            for name, value in zip(FLAGS, flags):
                if value not in {"0", "1"}:
                    raise DatabaseError(f"{label}: {name} must be 0 or 1")
            flags = tuple(map(int, flags))
        if not any(flags):
            raise DatabaseError(f"{label}: a support must restrain at least one degree of freedom")
        supports[key] = flags
        support_status[key] = (_value(row, "status", label), row.get("notes", ""))
    if not allow_incomplete and (not supports or sum(map(sum, supports.values())) >= len(nodes) * 6):
        raise DatabaseError("supports.csv: model requires restraints and at least one free DOF")
    if legacy_supports:
        if supports.keys() != LEGACY_SUPPORTS:
            raise DatabaseError("supports.csv: legacy TBD requires the complete verified support set")
        warnings.append("supports.csv: verified legacy restraints used in memory")

    member_header, member_rows = _table(directory, "members.csv",
                                        ("member_id", "start_node", "end_node", "group"))
    release_columns = [field for field in member_header if "release" in field.casefold()]
    orientation_columns = [field for field in member_header
                           if field.casefold() in {"beta", "beta_deg", "roll", "roll_deg", "orientation"}]
    for label, row in member_rows:
        for field in release_columns:
            if row[field].casefold() not in {"", "0", "none", "false"}:
                raise DatabaseError(f"{label}: {field}: member end releases are unsupported")
        for field in orientation_columns:
            if row[field].casefold() not in {"", "0", "0.0", "default"}:
                raise DatabaseError(f"{label}: {field}: explicit CSV member roll is unsupported")
    legacy_catalogs = legacy_supports and not any((directory / name).exists()
                                                   for name in ("sections.csv", "materials.csv"))
    if legacy_catalogs:
        sections = {key: dict(value) for key, value in legacy_sections.items()}
        materials = {key: dict(value) for key, value in legacy_materials.items()}
        warnings.append("sections.csv/materials.csv: verified legacy catalogs used in memory")
    else:
        sections = _sections(directory, allow_incomplete)
        materials = _materials(directory, allow_incomplete)

    members = []
    fallback_fields = set()
    for label, row in member_rows:
        key = f"M{_id(row, 'member_id', label, numeric=True)}"
        _unique(groups, key, label, "member_id")
        ni, nj = (_id(row, name, label, numeric=True) for name in ("start_node", "end_node"))
        _reference(nodes, ni, label, "start_node")
        _reference(nodes, nj, label, "end_node")
        if dist(nodes[ni], nodes[nj]) < 1e-9:
            raise DatabaseError(f"{label}: {key} has zero length")
        group = _value(row, "group", label)
        if group != DRAWN_FRAME:
            _reference(group_sections, group, label, "group")
        for field, mapping, catalog, resolved in (
            ("section_id", group_sections, sections, sections_by_member),
            ("material_id", group_materials, materials, materials_by_member),
        ):
            value = row.get(field)
            if value in (None, "", "UNASSIGNED") and legacy_supports and group != DRAWN_FRAME:
                value = mapping[group]
                fallback_fields.add(field)
            _reference(catalog, value, label, field)
            resolved[key] = value
        members.append((key, ni, nj))
        groups[key] = group
    if not members and not allow_incomplete:
        raise DatabaseError("members.csv: analytical members are required")
    if fallback_fields:
        warnings.append(f"members.csv: verified legacy group mapping used for {', '.join(sorted(fallback_fields))}")

    coordinates = ("x1_m", "z1_m", "y1_m", "x2_m", "z2_m", "y2_m")
    visual = []
    for label, row in _table(directory, "visual_context.csv", coordinates)[1]:
        values = tuple(_number(row, field, label) for field in coordinates)
        visual.append((values[:3], values[3:]))
    return ModelDatabase(nodes, members, groups, supports, support_status, sections,
                         materials, sections_by_member, materials_by_member, visual,
                         tuple(warnings))
