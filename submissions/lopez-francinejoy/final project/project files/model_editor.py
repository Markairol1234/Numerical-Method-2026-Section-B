"""Complete model editor helpers with validation and disconnected-component detection.

All structural assumptions remain conceptual and subject to instructor approval.
"""
from __future__ import annotations

import csv
import shutil
from tempfile import TemporaryDirectory
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

import numpy as np


def write_nodes_csv(path: Path, nodes: Dict[int, Tuple[float, float, float]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["node_id", "x_m", "y_m", "z_m"])
        for nid in sorted(nodes):
            x, y, z = nodes[nid]
            writer.writerow([nid, x, z, y])


def write_members_csv(path: Path, members: List[Tuple[str, int, int]],
                      groups: Dict[str, str],
                      sections: Dict[str, str],
                      materials: Dict[str, str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["member_id", "start_node", "end_node", "group", "section_id", "material_id"])
        for mid, ni, nj in members:
            writer.writerow([mid.lstrip("M"), ni, nj, groups.get(mid, ""),
                             sections.get(mid, ""), materials.get(mid, "")])


def write_supports_csv(path: Path, supports: Dict[int, Tuple[int, ...]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["node_id", "UX", "UY", "UZ", "RX", "RY", "RZ", "status", "notes"])
        for nid in sorted(supports):
            flags = supports[nid]
            writer.writerow([nid, *flags[:6], "PROVISIONAL", "Provisional — instructor approval required."])


def find_disconnected_components(nodes: Dict[int, Tuple[float, float, float]],
                                 members: List[Tuple[str, int, int]]) -> List[Set[int]]:
    """Return list of connected components (node ID sets)."""
    adj: Dict[int, Set[int]] = defaultdict(set)
    for _, ni, nj in members:
        adj[ni].add(nj)
        adj[nj].add(ni)
    visited: Set[int] = set()
    components: List[Set[int]] = []
    for start in nodes:
        if start in visited:
            continue
        component: Set[int] = set()
        stack = [start]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            component.add(node)
            stack.extend(adj[node] - visited)
        components.append(component)
    return components


def validate_model_data(nodes: Dict[int, Tuple[float, float, float]],
                        members: List[Tuple[str, int, int]],
                        supports: Dict[int, Tuple[int, ...]],
                        sections: Dict[str, str],
                        materials: Dict[str, str],
                        valid_sections: Set[str],
                        valid_materials: Set[str]) -> List[str]:
    errors: List[str] = []
    if len(nodes) != len(set(nodes)):
        errors.append("Duplicate node IDs")
    mids = [m[0] for m in members]
    if len(mids) != len(set(mids)):
        errors.append("Duplicate member IDs")
    for mid, ni, nj in members:
        if ni not in nodes or nj not in nodes:
            errors.append(f"Member {mid}: missing node reference")
        elif ni == nj or np.linalg.norm(np.array(nodes[nj]) - np.array(nodes[ni])) < 1e-9:
            errors.append(f"Member {mid}: zero length")
        if sections.get(mid) not in valid_sections:
            errors.append(f"Member {mid}: invalid section_id")
        if materials.get(mid) not in valid_materials:
            errors.append(f"Member {mid}: invalid material_id")
    for nid, flags in supports.items():
        if nid not in nodes:
            errors.append(f"Support {nid}: node does not exist")
        if len(flags) != 6 or not all(f in (0, 1) for f in flags):
            errors.append(f"Support {nid}: invalid restraint flags")
    if all(ni in nodes and nj in nodes for _, ni, nj in members):
        components = find_disconnected_components(nodes, members)
        if len(components) > 1:
            errors.append(f"Disconnected components detected ({len(components)} components)")
    return errors


def save_member_assignment(directory: Path, member_id: str, section_id: str,
                           material_id: str) -> None:
    """Save one assignment after validating the candidate in an isolated directory."""
    from bridge_core import load_model_database
    from model_database import DatabaseError, fingerprint

    original = fingerprint(directory)
    with TemporaryDirectory(prefix=".forth-model-", dir=directory) as folder:
        staged = Path(folder)
        copy_project(directory, staged)
        path = staged / "members.csv"
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            rows = list(reader)
            fields = list(reader.fieldnames or [])
        for key in ("section_id", "material_id"):
            if key not in fields:
                fields.append(key)
        matches = [row for row in rows if f"M{int(row['member_id'])}" == member_id]
        if len(matches) != 1:
            raise DatabaseError(f"members.csv: expected a unique member {member_id!r}")
        matches[0].update(section_id=section_id, material_id=material_id)
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fields)
            writer.writeheader()
            writer.writerows(rows)
        load_model_database(staged)
        if fingerprint(directory) != original:
            raise DatabaseError("members.csv: model inputs changed during editing; reopen first")
        path.replace(directory / "members.csv")


def copy_project(src: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("nodes.csv", "members.csv", "supports.csv",
                 "sections.csv", "materials.csv", "visual_context.csv"):
        src_file = src / name
        if src_file.exists():
            shutil.copy(src_file, dest / name)
