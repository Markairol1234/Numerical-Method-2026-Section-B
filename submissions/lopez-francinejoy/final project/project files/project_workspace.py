"""Editor working copy and recoverable persistence for the six model CSVs."""
from __future__ import annotations

from contextlib import suppress
import csv
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from load_configuration import CONFIG_KEYS, finite, unique_json_fields, validate_load_configuration
from model_database import DRAWN_FRAME, DatabaseError, FILES, FLAGS, _table

META = "project.json"
PROJECT_SUFFIX = ".strx"
PROJECT_FILTER = "STRUX Project (*.strx)"
PROJECT_FORMAT = "STRUX_PROJECT"
PROJECT_VERSION = 1
PROJECT_UNITS = {"length": "m", "force": "kN", "stress": "MPa", "temperature": "°C"}
_project_files = {}
RECOVERY = ".forth-save"
LOAD_DEFAULTS = {
    "deck_dead_kNm": 5.0, "railway_live_kNm": 3.0, "point_total_kN": 20.0,
    "cf_wind": 1.3, "cs": 0.1, "self_weight_factor": -1.0,
    "temperature_change_C": 15.0,
}
LOAD_BOUNDS = {
    "deck_dead_kNm": (0, 50), "railway_live_kNm": (0, 50),
    "point_total_kN": (0, 500), "cf_wind": (0.1, 5), "cs": (0.01, 1),
    "self_weight_factor": (-2, 0), "temperature_change_C": (-1000, 1000),
}
HEADERS = {
    "nodes.csv": ("node_id", "x_m", "y_m", "z_m", "geometry_status"),
    "members.csv": ("member_id", "start_node", "end_node", "group", "section_id", "material_id"),
    "supports.csv": ("node_id", *FLAGS, "status", "notes"),
    "sections.csv": ("section_id", "name", "shape_classification", "area_m2", "Iy_m4",
                     "Iz_m4", "J_m4", "torsion_basis", "source", "verification_status", "notes"),
    "materials.csv": ("material_id", "name", "designation", "E_MPa", "G_MPa", "poisson_ratio",
                      "Fy_MPa", "Fu_MPa", "unit_weight_kN_m3", "alpha_micro_per_C",
                      "source", "verification_status", "notes"),
    "visual_context.csv": ("x1_m", "y1_m", "z1_m", "x2_m", "y2_m", "z2_m", "status"),
}


def check_export_destination(path):
    """Reject project-input names and existing file aliases before an export."""
    target = Path(path)
    resolved = target.resolve()
    protected = {name.casefold() for name in (*FILES, META)}
    for candidate in (target, resolved):
        if candidate.name.casefold() in protected or candidate.suffix.lower() == PROJECT_SUFFIX:
            raise ValueError(f"Choose a name other than the project database file {candidate.name}.")
    if target.is_symlink() or (resolved.is_file() and resolved.stat().st_nlink > 1):
        raise ValueError(f"Choose an export destination that is not a file link: {target}")


def database_directory(path):
    path = Path(path).resolve()
    if (path / "model_data").is_dir() and not (path / "nodes.csv").exists():
        return path / "model_data"
    return path


ASSESSMENT_LENGTHS = {"effective_length_m", "unbraced_length_m"}
ASSESSMENT_TEXT = {"method", "reference", "edition", "source", "material_status",
                   "section_status", "restraints", "section_classification",
                   "connections", "input_source", "verification_status", "notes"}


def validate_assessment_settings(settings, members=None):
    """Validate optional candidate metadata without granting applicability."""
    if not isinstance(settings, dict) or set(settings) - {"reference", "edition", "source", "members"}:
        raise ValueError("Invalid steel assessment settings.")
    validated = {}
    for key, value in settings.items():
        if key != "members":
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key} must be nonempty text.")
            validated[key] = value.strip()
            continue
        if not isinstance(value, dict):
            raise ValueError("Assessment members must be an object keyed by member ID.")
        validated[key] = {}
        for member, fields in value.items():
            if (not isinstance(member, str) or not member
                    or (members is not None and member not in members)):
                raise ValueError(f"Unknown assessment member {member!r}.")
            if not isinstance(fields, dict) or set(fields) - (ASSESSMENT_LENGTHS | ASSESSMENT_TEXT):
                raise ValueError(f"Invalid assessment fields for {member}.")
            clean = {}
            for field, item in fields.items():
                if item is None:
                    continue
                if field in ASSESSMENT_LENGTHS:
                    if not finite(item) or item <= 0:
                        raise ValueError(f"{member} {field} must be a finite positive length in metres.")
                elif not isinstance(item, str) or not item.strip():
                    raise ValueError(f"{member} {field} must be nonempty text.")
                clean[field] = item.strip() if isinstance(item, str) else item
            validated[key][member] = clean
    return validated


def project_settings(directory):
    path = Path(directory) / META
    if not path.exists():
        return {"schema_version": 1, "name": Path(directory).name,
                "load_profile": "bridge", "load_parameters": {}}
    try:
        result = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_json_fields)
        if not isinstance(result, dict) or result.get("schema_version") != 1:
            raise ValueError("expected schema_version 1")
        if not isinstance(result.get("name"), str) or not result["name"].strip():
            raise ValueError("name is required")
        if result.get("load_profile") not in {"bridge", "model_only"}:
            raise ValueError("unsupported load_profile")
        result["load_parameters"] = validated_load_settings(result.get("load_parameters", {}))
        validate_load_configuration(result)
        validate_assessment_settings(result.get('steel_assessment', {}))
        return result
    except (OSError, ValueError, TypeError) as error:
        raise DatabaseError(f"{META}: {error}") from error


def validated_load_settings(values):
    if not isinstance(values, dict) or set(values) - LOAD_BOUNDS.keys():
        raise ValueError("load_parameters must contain only supported load-control keys")
    valid = {}
    for key, value in values.items():
        low, high = LOAD_BOUNDS[key]
        if not finite(value) or not low <= value <= high:
            raise ValueError(f"{key} must be finite and within [{low}, {high}]")
        if round(value, 2) != value:
            raise ValueError(f"{key} must fit the load control's two decimal places")
        valid[key] = float(value)
    return valid


def revision(directory):
    """Hash only project configuration, never generated outputs."""
    return tuple((name, sha256(path.read_bytes()).hexdigest() if path.is_file() else None)
                 for name in (*FILES, META) for path in [Path(directory) / name])


def project_location(path):
    directory = Path(path).resolve()
    return _project_files[directory][0] if directory in _project_files else directory


def unpack_project(path):
    """Materialize a STRUX file for the existing CSV-based model loader."""
    source = Path(path).resolve()
    raw = source.read_bytes()
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_json_fields)
        if (data["format"] != PROJECT_FORMAT or type(data["version"]) is not int
                or data["version"] != PROJECT_VERSION or data["units"] != PROJECT_UNITS):
            raise ValueError("unsupported format, version or units")
        if not isinstance(data["settings"], dict) or not isinstance(data["loadCases"], dict):
            raise ValueError("invalid project settings or load cases")
        settings = {**data["settings"], **data["loadCases"], "name": data["projectName"]}
        if set(data["loadCases"]) - {"load_parameters", *CONFIG_KEYS}:
            raise ValueError("unsupported load case configuration")
        workspace = ProjectWorkspace.new(settings["name"])
        workspace.settings = settings
        if any(not isinstance(data["tableHeaders"][key], list) for key in FILES):
            raise ValueError("expected an array of column names for each model table")
        workspace.headers = {key: tuple(data["tableHeaders"][key]) for key in FILES}
        for key in FILES:
            field = {"nodes.csv": "nodes", "members.csv": "members"}.get(key)
            records = data[field] if field else data["tables"][key]
            headers = workspace.headers[key]
            if (not headers or any(not isinstance(column, str) or not column for column in headers)
                    or len(headers) != len(set(headers)) or not isinstance(records, list)
                    or any(not isinstance(row, dict) or set(row) != set(headers)
                           or any(not isinstance(value, str) for value in row.values()) for row in records)):
                raise ValueError(f"invalid records or columns for {key}")
            workspace.rows[key] = records
        equilibrium = data["equilibriumCheck"]
        if (not isinstance(equilibrium, dict)
                or equilibrium.get("status") not in {"not_run", "pass", "warning", "fail"}
                or (equilibrium["status"] != "not_run" and any(
                    not finite(equilibrium.get(key)) or equilibrium[key] < 0
                    for key in ("maxForceResidual_kN", "maxMomentResidual_kNm")))):
            raise ValueError("invalid equilibrium check")
    except (KeyError, AttributeError, TypeError, ValueError) as error:
        raise DatabaseError(f"{source.name}: {error}") from error
    storage = TemporaryDirectory(prefix="strux-project-")
    directory = Path(storage.name).resolve()
    try:
        workspace._write(directory)
    except (OSError, ValueError):
        storage.cleanup()
        raise
    _project_files[directory] = (source, sha256(raw).digest(), equilibrium, storage)
    return directory


class ProjectWorkspace:
    """A mutable draft with a verified path and an independent saved revision."""

    def __init__(self, path, headers, rows, settings):
        self.path = path
        self.headers = headers
        self.rows = rows
        self.settings = settings
        self.dirty = path is None
        self._saved = revision(path) if path else None
        self.equilibrium_check = None

    @classmethod
    def new(cls, name):
        if not name.strip():
            raise DatabaseError("A project name is required")
        return cls(None, dict(HEADERS), {name: [] for name in FILES},
                   {"schema_version": 1, "name": name.strip(), "load_profile": "model_only",
                    "load_parameters": {}})

    @classmethod
    def open(cls, path):
        if Path(path).suffix.lower() == PROJECT_SUFFIX and not Path(path).is_dir():
            path = unpack_project(path)
        directory = database_directory(path)
        if (directory / RECOVERY).exists():
            raise DatabaseError(f"{directory}: interrupted save; recover the .forth-save journal before opening")
        original_revision = revision(directory)
        settings = project_settings(directory)
        from bridge_core import load_model_database
        model = load_model_database(directory, allow_incomplete=True)
        validate_load_configuration(settings, model.nodes, {m for m, _, _ in model.members})
        validate_assessment_settings(settings.get("steel_assessment", {}),
                                     {m for m, _, _ in model.members})
        headers, rows = {}, {}
        for key in FILES:
            if not (directory / key).is_file():
                # Only verified legacy catalog omissions are accepted by the loader.
                headers[key], rows[key] = HEADERS[key], []
                continue
            header, entries = _table(directory, key, ())
            headers[key] = tuple(dict.fromkeys((*header, *HEADERS[key])))
            rows[key] = [{field: row.get(field, "") for field in headers[key]} for _, row in entries]
        if rows["supports.csv"] and "restraint" in headers["supports.csv"]:
            headers["supports.csv"] = HEADERS["supports.csv"]
            rows["supports.csv"] = [
                {"node_id": str(node), **dict(zip(FLAGS, map(str, flags))),
                 "status": model.support_status[node][0], "notes": "Verified legacy academic mapping"}
                for node, flags in model.supports.items()
            ]
        for row in rows["members.csv"]:
            member = f"M{int(row['member_id'])}"
            row.update(section_id=model.section_ids[member], material_id=model.material_ids[member])
        if not rows["sections.csv"]:
            for key, section in model.sections.items():
                rows["sections.csv"].append(dict(zip(HEADERS["sections.csv"], map(str, (
                    key, section["label_metric"], section["type"], section["A"],
                    section["Iy"], section["Iz"], section["J"],
                    section.get("torsion_basis", "legacy_polar"), "Verified legacy catalog",
                    "PROVISIONAL_ACADEMIC", "",
                )))))
        if not rows["materials.csv"]:
            for key, material in model.materials.items():
                fields = ("E_MPa", "G_MPa", "Nu", "Fy_MPa", "Fu_MPa", "density_kNm3", "therm_1e-6_C")
                rows["materials.csv"].append(dict(zip(HEADERS["materials.csv"], map(str, (
                    key, key, material["type"], *(material[field] for field in fields),
                    "Verified legacy catalog", "PROVISIONAL_ACADEMIC", "",
                )))))
        workspace = cls(directory, headers, rows, settings)
        if workspace._saved != original_revision or (directory / RECOVERY).exists():
            raise DatabaseError(f"{directory}: project changed during open; try again")
        return workspace

    def set_load_parameters(self, values):
        values = validated_load_settings(values)
        if values != self.settings["load_parameters"]:
            self.settings = {**self.settings, "load_parameters": values}
            self.dirty = True

    def set_assessment_settings(self, settings):
        settings = validate_assessment_settings(
            settings, {f"M{int(row['member_id'])}" for row in self.rows["members.csv"]}
        )
        if settings != self.settings.get("steel_assessment", {}):
            self.settings = {**self.settings, "steel_assessment": settings}
            self.dirty = True

    def save_assessment_settings(self, settings):
        """Replace metadata only, leaving analytical CSVs and unsaved drafts untouched."""
        if self.path is None or self.dirty:
            raise DatabaseError("Open a saved project before editing assessment metadata.")
        self.set_assessment_settings(settings)
        if not self.dirty:
            return
        if self.path in _project_files:
            self.equilibrium_check = _project_files[self.path][2]
            self.save()
            return
        if revision(self.path) != self._saved or (self.path / RECOVERY).exists():
            raise DatabaseError("Project changed on disk; reopen before saving.")
        with TemporaryDirectory(prefix=".forth-assessment-", dir=self.path) as folder:
            staged = Path(folder) / META
            staged.write_text(json.dumps(self.settings, indent=2) + "\n", encoding="utf-8")
            if revision(self.path) != self._saved or (self.path / RECOVERY).exists():
                raise DatabaseError("Project changed during assessment save.")
            staged.replace(self.path / META)
        self._saved = revision(self.path)
        self.dirty = False

    def set_load_configuration(self, configuration):
        if set(configuration) - set(CONFIG_KEYS):
            raise ValueError("Unknown load configuration key")
        validate_load_configuration(
            {"load_profile": self.settings["load_profile"], **configuration},
            {int(row["node_id"]) for row in self.rows["nodes.csv"]},
            {f"M{int(row['member_id'])}" for row in self.rows["members.csv"]},
        )
        settings = {key: value for key, value in self.settings.items() if key not in CONFIG_KEYS}
        settings.update(json.loads(json.dumps(configuration)))
        if settings != self.settings:
            self.settings = settings
            self.dirty = True

    def references(self, table, value):
        fields = {
            "nodes.csv": (("members.csv","start_node"), ("members.csv","end_node"),
                          ("supports.csv","node_id")),
            "sections.csv": (("members.csv","section_id"),),
            "materials.csv": (("members.csv","material_id"),),
        }
        def matches(candidate):
            if table == "nodes.csv":
                return int(value) == int(candidate)
            return value == candidate
        return sorted({
            f"{other}:{row[self.headers[other][0]]}"
            for other, field in fields.get(table, ())
            for row in self.rows[other] if matches(row[field])
        })

    def edit(self, table, index, values):
        row = {field: str(values.get(field, "")).strip() for field in self.headers[table]}
        before = self.rows[table]
        if index is None:
            updated = [*before, row]
        else:
            key = HEADERS[table][0]
            if row[key] != before[index][key]:
                self._check_references(table, before[index][key])
            updated = before.copy()
            updated[index] = row
        self._apply(table, updated)

    def delete(self, table, index):
        key = HEADERS[table][0]
        self._check_references(table, self.rows[table][index][key])
        self._apply(table, [row for i, row in enumerate(self.rows[table]) if i != index])

    def insert_frame(self, points, *, closed, material, section, material_preset=None, section_preset=None):
        """Add connected draft members and any missing joints in one transaction."""
        from math import isclose, isfinite

        if len(points) < (3 if closed else 2) or any(
            len(point) != 3 or not all(map(isfinite, point)) for point in points
        ):
            raise ValueError("Enter finite X, Y, Z coordinates for every vertex.")
        material_table, section_table = "materials.csv", "sections.csv"
        old_materials, old_sections = self.rows[material_table], self.rows[section_table]
        material, materials = self._draft_catalog_assignment(
            material_table, "material_id", material, material_preset, "RISA", "designation")
        section, sections = self._draft_catalog_assignment(
            section_table, "section_id", section, section_preset, "AISC", "name")
        for rows, key, value in ((materials, "material_id", material),
                                  (sections, "section_id", section)):
            if not value or not any(row[key] == value for row in rows):
                raise ValueError("Select a material and section already defined in this project.")
        node_table, member_table = "nodes.csv", "members.csv"
        old_nodes, old_members = self.rows[node_table], self.rows[member_table]
        nodes, members = old_nodes.copy(), old_members.copy()
        coordinates = [(int(row["node_id"]), tuple(float(row[f"{axis}_m"]) for axis in "xyz")) for row in nodes]
        next_node = max((node for node, _ in coordinates), default=0) + 1
        next_member = max((int(row["member_id"]) for row in members), default=0) + 1
        vertex_ids = []
        for point in points:
            matches = [node for node, existing in coordinates if all(
                isclose(a, b, rel_tol=0, abs_tol=1e-9) for a, b in zip(point, existing, strict=True)
            )]
            if len(matches) > 1:
                raise ValueError("A vertex matches multiple existing nodes. Resolve the duplicate coordinates first.")
            if matches:
                vertex_ids.append(matches[0])
                continue
            record = dict.fromkeys(self.headers[node_table], "")
            record.update(node_id=str(next_node), geometry_status="DRAFT")
            record.update({f"{axis}_m": repr(value) for axis, value in zip("xyz", point, strict=True)})
            nodes.append(record)
            coordinates.append((next_node, point))
            vertex_ids.append(next_node)
            next_node += 1
        if len(set(vertex_ids)) != len(vertex_ids):
            raise ValueError("Each vertex must have distinct coordinates.")
        occupied = {frozenset((int(row["start_node"]), int(row["end_node"]))) for row in members}
        ends = vertex_ids[1:] + (vertex_ids[:1] if closed else [])
        first_member = next_member
        for start, end in zip(vertex_ids, ends):
            if frozenset((start, end)) in occupied:
                raise ValueError(f"A member already connects nodes {start} and {end}.")
            record = dict.fromkeys(self.headers[member_table], "")
            record.update(member_id=str(next_member), start_node=str(start), end_node=str(end),
                          group=DRAWN_FRAME, material_id=material, section_id=section)
            members.append(record)
            next_member += 1
        self.rows[node_table], self.rows[member_table] = nodes, members
        self.rows[material_table] = materials
        self.rows[section_table] = sections
        try:
            self.validate()
        except (ValueError, OSError):
            self.rows[node_table], self.rows[member_table] = old_nodes, old_members
            self.rows[material_table] = old_materials
            self.rows[section_table] = old_sections
            raise
        self.dirty = True
        return tuple(range(first_member, next_member))

    def _draft_catalog_assignment(self, table, key, identity, source, prefix, designation):
        rows = self.rows[table]
        if source is None:
            return identity, rows
        preset = {field: str(source.get(field, "")).strip()
                  for field in self.headers[table] if field != key}
        existing = next((row for row in rows
                         if all(row.get(field) == value for field, value in preset.items())), None)
        if existing is not None:
            return existing[key], rows
        base = f"{prefix} {preset[designation]}"
        taken = {row[key] for row in rows}
        identity = base
        suffix = 2
        while identity in taken:
            identity = f"{base} ({suffix})"
            suffix += 1
        return identity, [*rows, {**preset, key: identity}]

    def _check_references(self, table, value):
        references = self.references(table, value)
        if references:
            raise DatabaseError(f"{table}: {value} is referenced by {', '.join(references[:12])} "
                                f"({len(references)} records). Reassign first.")

    def assign(self, indices, **values):
        if not values or set(values) - {"group","section_id","material_id"}:
            raise DatabaseError("Assign only group, section, or material")
        if not indices:
            raise DatabaseError("Select at least one member")
        members = self.rows["members.csv"].copy()
        for i in set(indices):
            members[i] = {**members[i], **values}
        self._apply("members.csv", members)

    def _apply(self, table, rows):
        original = self.rows[table]
        self.rows[table] = rows
        try:
            self.validate()
        except (ValueError, OSError):
            self.rows[table] = original
            raise
        if rows != original:
            self.dirty = True

    def _write(self, path):
        for name in FILES:
            with (path / name).open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, self.headers[name])
                writer.writeheader()
                writer.writerows(self.rows[name])
        (path / META).write_text(json.dumps(self.settings, indent=2) + "\n", encoding="utf-8")

    def validate(self):
        """Check record validity. Return warnings and a distinct analysis gate."""
        from bridge_core import load_model_database
        from model_editor import find_disconnected_components
        from solver_diagnostics import StabilityError, restraint_check

        with TemporaryDirectory(prefix="forth-project-validation-") as folder:
            directory = Path(folder)
            self._write(directory)
            data = load_model_database(directory, allow_incomplete=True)
            settings = project_settings(directory)
        validate_load_configuration(settings, data.nodes, {m for m, _, _ in data.members})
        validate_assessment_settings(settings.get("steel_assessment", {}),
                                     {m for m, _, _ in data.members})
        warnings = list(data.warnings)
        by_point = {}
        for node, coords in data.nodes.items():
            by_point.setdefault(coords, []).append(node)
        coincident = [nodes for nodes in by_point.values() if len(nodes) > 1]
        if coincident:
            warnings.append(f"Coincident nodes (retained separately): {coincident[:10]}")
        by_ends = {}
        for name, start, end in data.members:
            by_ends.setdefault(tuple(sorted((start,end))), []).append(name)
        parallel = [members for members in by_ends.values() if len(members) > 1]
        if parallel:
            warnings.append(f"Parallel incidences (review intent): {parallel[:10]}")
        for name, material in data.materials.items():
            nu = material.get("Nu")
            if nu is not None:
                expected = material["E_MPa"] / (2 * (1 + nu))
                if not math.isclose(material["G_MPa"], expected, rel_tol=.01):
                    warnings.append(f"{name}: E, G and Poisson ratio differ from isotropic relation; values retained")
        if len(find_disconnected_components(data.nodes,data.members)) > 1:
            warnings.append("Disconnected components exist")
        blocked = []
        if not data.nodes or not data.members:
            blocked.append("No complete analytical frame")
        elif sum(map(sum, data.supports.values())) >= len(data.nodes) * 6:
            blocked.append("No free analytical degree of freedom")
        else:
            try:
                warnings.extend(restraint_check(data.nodes,data.members,data.supports))
            except StabilityError as error:
                blocked.append(str(error))
        if settings["load_profile"] != "bridge" and not settings.get("manual_cases"):
            blocked.append("Model-only project: bridge-specific load generators are disabled")
        return data, warnings, blocked

    def save(self, target=None):
        self.validate()
        if target is not None and Path(target).suffix.lower() == PROJECT_SUFFIX:
            destination = Path(target).resolve()
            if self.path in _project_files and project_location(self.path) == destination:
                return self._save_project_file(destination, self.path)
            return self._save_project_file(destination)
        if target is None and self.path in _project_files:
            return self._save_project_file(project_location(self.path), self.path)
        destination = database_directory(target) if target is not None else self.path
        if destination is None:
            raise DatabaseError("Choose a new project folder")
        if destination != self.path:
            self._save_new(destination)
        else:
            self._save_existing(destination)
        self.path = destination
        self._saved = revision(destination)
        self.dirty = False
        return destination

    def _save_project_file(self, destination, directory=None):
        saved = _project_files.get(directory)
        equilibrium = self.equilibrium_check
        if equilibrium is None:
            origin = _project_files.get(self.path)
            equilibrium = origin[2] if origin and not self.dirty else {"status": "not_run"}
        load_keys = ("load_parameters", *CONFIG_KEYS)
        document = {
            "format": PROJECT_FORMAT, "version": PROJECT_VERSION,
            "projectName": self.settings["name"], "units": PROJECT_UNITS,
            "nodes": self.rows["nodes.csv"], "members": self.rows["members.csv"],
            "loadCases": {key: self.settings[key] for key in load_keys if key in self.settings},
            "equilibriumCheck": equilibrium,
            "settings": {key: value for key, value in self.settings.items() if key not in (*load_keys, "name")},
            "tableHeaders": self.headers,
            "tables": {key: self.rows[key] for key in FILES if key not in {"nodes.csv", "members.csv"}},
        }
        payload = (json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        with TemporaryDirectory(prefix=".strux-save-", dir=destination.parent) as folder:
            staged = Path(folder) / destination.name
            staged.write_bytes(payload)
            if saved:
                def publish():
                    lock = destination.with_name(f".{destination.name}.saving")
                    try:
                        lock.mkdir()
                    except FileExistsError as error:
                        raise DatabaseError(f"Another save is pending for {destination}; check {lock}.") from error
                    try:
                        if sha256(destination.read_bytes()).digest() != saved[1]:
                            raise DatabaseError("STRUX project changed on disk; reopen before saving.")
                        staged.replace(destination)
                    finally:
                        with suppress(OSError):
                            lock.rmdir()
                self._save_existing(directory, publish=publish)
                _project_files[directory] = (destination, sha256(payload).digest(), equilibrium, saved[3])
            else:
                storage = TemporaryDirectory(prefix="strux-project-")
                directory = Path(storage.name).resolve()
                try:
                    self._write(directory)
                    # Publish the complete file without overwriting an existing project.
                    if os.name == "nt":
                        staged.rename(destination)
                    else:
                        os.link(staged, destination)
                except (OSError, ValueError):
                    storage.cleanup()
                    raise
                _project_files[directory] = (destination, sha256(payload).digest(), equilibrium, storage)
        self.path = directory
        self._saved = revision(directory)
        self.dirty = False
        self.equilibrium_check = None
        return destination

    def _save_new(self, destination):
        if destination.exists():
            raise DatabaseError(f"{destination}: Save As requires a new folder")
        with TemporaryDirectory(prefix=".forth-new-", dir=destination.parent) as folder:
            staged = Path(folder) / "project"
            staged.mkdir()
            self._write(staged)
            if destination.exists():
                raise DatabaseError(f"{destination}: destination already exists")
            staged.rename(destination)

    def _save_existing(self, destination, *, publish=None):
        if revision(destination) != self._saved:
            raise DatabaseError("Project changed on disk; open it again before saving")
        journal = destination / RECOVERY
        journal.mkdir()
        try:
            previous = journal / "previous"
            previous.mkdir()
            staged = journal / "staged"
            staged.mkdir()
            self._write(staged)
            for name in (*FILES,META):
                path = destination / name
                if path.is_file():
                    (previous/name).write_bytes(path.read_bytes())
            if revision(destination) != self._saved:
                raise DatabaseError("Project changed during save; open it again")
            (journal/"ready").touch()
            for name in (*FILES,META):
                (staged/name).replace(destination/name)
            (journal/"committed").touch()
            if publish is not None:
                try:
                    publish()
                except (OSError, ValueError):
                    (journal/"committed").unlink()
                    raise
        except (OSError, ValueError):
            recover_save(destination)
            raise
        recover_save(destination)


def recover_save(directory):
    """Roll back an interrupted uncommitted save, or clean its completed journal."""
    directory = Path(directory)
    journal = directory / RECOVERY
    if not journal.exists():
        return
    if (journal/"ready").is_file() and not (journal/"committed").is_file():
        previous = journal/"previous"
        if not previous.is_dir():
            raise DatabaseError(f"{journal}: recovery data is missing")
        # Keep backups until every rollback replacement succeeds.
        for name in (*FILES,META):
            backup = previous/name
            target = directory/name
            if backup.is_file():
                temp = journal/"restore"
                temp.write_bytes(backup.read_bytes())
                temp.replace(target)
            elif target.exists():
                target.unlink()
        (journal/"ready").unlink()
    for sub in ("previous","staged"):
        folder = journal/sub
        if folder.is_dir():
            for name in (*FILES,META):
                (folder/name).unlink(missing_ok=True)
            folder.rmdir()
    for name in ("ready","committed","restore"):
        (journal/name).unlink(missing_ok=True)
    journal.rmdir()
