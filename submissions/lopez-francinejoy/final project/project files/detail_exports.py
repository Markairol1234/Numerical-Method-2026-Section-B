"""Vector plots, paginated reports and full-precision single-file exports."""
import csv
import json
from pathlib import Path
from textwrap import wrap

from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from engineering_units import METRIC, display_header, display_unit, display_value

from member_reporting import COMPONENTS, TRANSLATION_COMPONENTS
from project_workspace import check_export_destination

LABELS = dict(zip(COMPONENTS, ("Dy (mm)", "Dz (mm)", "N (kN)", "Vy (kN)", "Vz (kN)",
                               "T (kN·m)", "My (kN·m)", "Mz (kN·m)")))
LABELS["Dx_mm"] = "Dx (mm)"
COMPONENT_UNITS = {key: label.rsplit(" (", 1)[1][:-1] for key, label in LABELS.items()}


def member_result_rows(rows, system, *, export=False):
    """Present recovered values without modifying the source rows or their order."""
    if system == METRIC and export:
        return rows
    converted = []
    for row in rows:
        component = row.get("component")
        units = COMPONENT_UNITS | {"station_m": "m"}
        if component:
            units.update(dict.fromkeys(("signed_value", "min", "max"), COMPONENT_UNITS[component]))
        result = {}
        for key, value in row.items():
            if key in units:
                unit = units[key]
                if export and key not in ("signed_value", "min", "max"):
                    label = LABELS.get(key, f"{key} ({unit})")
                    key = display_header(label, system)
                value = display_value(value, unit, system)
            elif key == "component":
                value = display_header(LABELS[value], system)
            elif key in ("min_state", "max_state"):
                value = json.dumps({
                    display_header(LABELS[field], system): display_value(amount, COMPONENT_UNITS[field], system)
                    for field, amount in json.loads(value).items()
                }, ensure_ascii=False)
            result[key] = value
        converted.append(result)
    return converted


def plotted_components(envelope):
    available = {row["component"] for row in envelope}
    return tuple(component for component in COMPONENTS if not envelope or component in available)


def envelope_description(envelope, system=METRIC):
    available = set(plotted_components(envelope))
    missing = [display_header(LABELS[key], system) for key in TRANSLATION_COMPONENTS if key not in available]
    if missing:
        return "Sampled local-translation envelope unavailable for " + " and ".join(missing) + "."
    return "Dy and Dz show signed envelopes of sampled total local translation at shared stations."


def plot_results(fig, detail, envelope=(), *, columns=2, callouts=False, system=METRIC):
    fig.clear()
    geo = detail["geometry"]
    data = detail["stations"]
    components = plotted_components(envelope)
    grid_rows = (len(components) + columns - 1) // columns
    station_unit = display_unit("m", system)

    def station(value):
        return display_value(value, "m", system)

    for idx, component in enumerate(components, 1):
        unit = COMPONENT_UNITS[component]
        ax = fig.add_subplot(grid_rows, columns, idx)
        ax.axhline(0, color="0.5", linewidth=.6)
        ax.set_title(display_header(LABELS[component], system), loc="left", fontsize=9)
        ax.tick_params(labelsize=7)
        if envelope:
            rows = [r for r in envelope if r["component"] == component]
            x = [station(r["station_m"]) for r in rows]
            low, high = ([display_value(r[key], unit, system) for r in rows] for key in ("min", "max"))
            ax.fill_between(x, low, high, alpha=.12)
            ax.plot(x, low, color="#295680", label="min", lw=1)
            ax.plot(x, high, color="#9c413d", label="max", lw=1)
            if idx == 1:
                ax.legend(fontsize=7, loc="best")
        else:
            x = [station(r["station_m"]) for r in data]
            y = [display_value(r[component], unit, system) for r in data]
            import numpy as np
            ax.plot(x, y, color="#354952", lw=.8)
            ax.fill_between(x, 0, y, where=np.asarray(y) > 0, interpolate=True, color="#9c413d", alpha=.22)
            ax.fill_between(x, 0, y, where=np.asarray(y) < 0, interpolate=True, color="#295680", alpha=.22)
            for n, color in ((y.index(min(y)), "#295680"), (y.index(max(y)), "#9c413d")):
                ax.plot(x[n], y[n], ".", color=color)
        ax.set_xlim(0, station(geo["length_m"]))
        if callouts:
            if envelope:
                governing = [(which, pick(rows, key=lambda row: row[which]))
                             for which, pick in (("min", min), ("max", max))]
                labels = [f"{which.title()} {display_value(row[which], unit, system):+.4g} @ "
                          f"{station(row['station_m']):.4g} {station_unit} {row['side']} · "
                          f"{row[which+'_scenario_type']} {row[which+'_scenario_id']}"
                          for which, row in governing]
                ax.plot([station(row["station_m"]) for _, row in governing],
                        [display_value(row[which], unit, system) for which, row in governing], ".", color="#354952")
            else:
                labels = [f"{which.title()} {y[n]:+.4g} @ {x[n]:.4g} {station_unit} {data[n]['side']}"
                          for which, n in (("min", y.index(min(y))), ("max", y.index(max(y))))]
            ax.set_xlabel("\n".join(labels), fontsize=7)
        elif idx > len(components) - columns:
            ax.set_xlabel(f"Station ({station_unit})   N{geo['node_i']} → N{geo['node_j']}", fontsize=8)
    fig.subplots_adjust(left=.14 if columns == 1 else .1 if callouts else .14,
                        right=.96, bottom=.40/grid_rows if callouts else .085,
                        top=.95, hspace=1.05 if callouts else .84, wspace=.45)


def envelope_rows(data):
    rows = []
    for (station, side), components in sorted(data.items()):
        for component, records in components.items():
            row = dict(station_m=station, side=side, component=component)
            for key in ("min", "max"):
                record = records[key]
                row.update({key: record["value"], key+"_scenario_type": record["scenario"][0],
                            key+"_scenario_id": record["scenario"][1], key+"_state": json.dumps(record["state"])})
                row["fraction"] = record["station_fraction"]
            rows.append(row)
    return rows


def write_csv(path, meta, rows):
    if not rows:
        raise ValueError("No rows in the selected scope.")
    check_export_destination(path)
    with Path(path).open("x", encoding="utf-8-sig", newline="") as out:
        cols = list(dict.fromkeys([*meta, *(k for r in rows for k in r)]))
        writer = csv.DictWriter(out, cols)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                             for k, v in (meta | row).items()})


def text_pages(pdf, title, lines):
    lines = [part for line in lines for part in wrap(str(line), 93) or [""]]
    from math import ceil
    per_page = ceil(len(lines) / max(1, ceil(len(lines) / 45))) if lines else 45
    for start in range(0, len(lines), per_page):
        fig = Figure(figsize=(8.27, 11.69))
        fig.text(.07, .95, title, fontsize=15, weight="bold")
        for i, line in enumerate(lines[start:start+per_page]):
            fig.text(.07, .91 - .0185*i, line, fontsize=9)
        pdf.savefig(fig)


def write_pdf(path, render):
    check_export_destination(path)
    with Path(path).open("xb") as out:
        with PdfPages(out) as pdf:
            render(pdf)


def member_pdf(pdf, detail, envelope, scope, *, scope_metadata=None, system=METRIC):
    geo, meta = detail["geometry"], detail["metadata"]
    title = f"Member detail · {geo['member']}"
    station_unit = display_unit("m", system)
    action_units = ("kN",) * 3 + ("kN·m",) * 3

    def fields(record, units):
        for key, value in record.items():
            unit = units.get(key)
            if unit and value is not None:
                if isinstance(value, (tuple, list)):
                    value = tuple(display_value(v, unit, system) for v in value)
                else:
                    value = display_value(value, unit, system)
                yield f"{key} ({display_unit(unit, system)})  {value}"
            else:
                yield f"{key}  {value}"

    def actions(values):
        return [display_value(v, unit, system) for v, unit in zip(values, action_units * 2)]

    def loads():
        for record in detail["loads"]:
            record = dict(record)
            units = dict(zip(("fx", "fy", "fz", "mx", "my", "mz"), action_units))
            units["temperature_change"] = "Δ°C"
            if "magnitude" in record:
                units["magnitude"] = record.pop("unit")
            equivalent = record.pop("equivalent_global_end_actions_kN_kNm", None)
            yield " · ".join(fields(record, units))
            if equivalent is not None:
                yield f"Equivalent global end actions: {actions(equivalent)} ({action_labels})"

    def response(row, value_key):
        component = row["component"]
        label = display_header(LABELS[component], system)
        value = display_value(row[value_key], COMPONENT_UNITS[component], system)
        station = display_value(row["station_m"], "m", system)
        return f"{label}  {row.get('extremum', value_key)}  {value:.10g} at {station:.8g} {station_unit} {row['side']}"

    action_labels = ", ".join(display_unit(unit, system) for unit in ("kN", "kN·m"))
    material_units = dict.fromkeys(("E_MPa", "G_MPa", "Fy_MPa", "Fu_MPa"), "MPa") | {
        "density_kNm3": "kN/m³", "therm_1e-6_C": "µ/°C",
    }
    section_units = {"A": "m²", **dict.fromkeys(("Iy", "Iz", "J"), "m⁴")}
    section_keys = ("type", "label_metric", "A", "Iy", "Iz", "J",
                    "torsion_basis", "verification_status", "source", "notes")
    text_pages(pdf, title, [*(f"{k}  {v}" for k, v in meta.items()),
                            system,
                            "Global axes: X longitudinal, Y vertical, Z transverse. Local x points from I to J.",
                            *fields({k: v for k, v in geo.items() if k not in ("material", "section")},
                                    {"global_i_m": "m", "global_j_m": "m", "length_m": "m", "J_effective_m4": "m⁴"}),
                            "Material", *fields(geo["material"], material_units),
                            "Section", *fields({k: v for k, v in geo["section"].items() if k in section_keys}, section_units),
                            "Applied load records (individual case magnitudes before combination factors)",
                            *loads(),
                            f"Local end actions I then J, each [Fx,Fy,Fz,Mx,My,Mz] ({action_labels})",
                            str(actions(detail["end_actions"]))])
    fig = Figure(figsize=(8.27, 11.69))
    plot_results(fig, detail, system=system)
    fig.suptitle(f"{title} · {meta['scenario_type']} {meta['scenario_id']} · {meta['scenario_name']}", fontsize=10)
    pdf.savefig(fig)
    if envelope:
        fig = Figure(figsize=(8.27, 11.69))
        plot_results(fig, detail, envelope, callouts=True, system=system)
        fig.subplots_adjust(top=.90)
        fig.text(.5, .04, f"Station ({station_unit}) from N{geo['node_i']} to N{geo['node_j']}", ha="center", fontsize=8)
        fig.suptitle(f"{title} · {scope}\n{envelope_description(envelope, system)}", fontsize=10)
        pdf.savefig(fig)
    text_pages(pdf, "Selected scenario extrema", [meta["scenario_name"],
               "Dx, Dy and Dz are sampled total local translations. Forces include critical stations and jump limits.",
               *(response(r, "signed_value") for r in detail["extrema"]), "Academic assessment",
               *(r["category"]+" — "+r["status"]+". "+r["missing"] for r in detail["assessment"])])
    if envelope:
        lines = [scope, envelope_description(envelope, system),
                 "Envelope bounds represent separate executed responses. Each component can have a different governor.",
                 "Force extrema use critical stations and one-sided limits. Translation extrema use shared recovery samples."]
        if scope_metadata:
            executed = scope_metadata.get("included_scenarios", ())
            lines.extend(["Executed scenarios included in this scope:",
                          ", ".join(f"{row['type']} {row['id']}" for row in executed)])
        for component in dict.fromkeys(r["component"] for r in envelope):
            rows = [r for r in envelope if r["component"] == component]
            for key, pick in (("min", min), ("max", max)):
                r = pick(rows, key=lambda r:r[key])
                lines.append(f"{response(r, key)} — "
                             f"{r[key+'_scenario_type']} {r[key+'_scenario_id']}")
        text_pages(pdf, "Governing member envelopes", lines)


def quantity_pdf(pdf, snapshot, rows, *, system=None):
    from member_reporting import grouped, totals
    from engineering_units import METRIC, display_unit, quantity_display

    system = system or METRIC
    complete = quantity_display(snapshot["total"], system)
    visible = quantity_display(totals(rows), system)
    reconciliation = quantity_display({key: snapshot[key] for key in ("c1_mag_kN", "difference_kN")}, system)
    magnitude, difference = reconciliation.values()
    force = display_unit("kN", system)
    lines = [snapshot["project"], "Model revision "+snapshot["model_revision"], snapshot["scope"],
             "Quantities use nominal unit weight and standard gravity (9.80665 m/s²).",
             "Complete project", *(f"{k}    {v}" for k,v in complete.items()),
             "Visible scope", *(f"{k}    {v}" for k,v in visible.items()),
             f"C1 magnitude {magnitude} {force} • factor {snapshot['self_weight_factor']} • absolute difference {difference} {force}",
             "Material subtotals in visible scope",
             *(str(quantity_display(r, system)) for r in grouped(rows, ("material_id",)))]
    text_pages(pdf, "Analytical material take-off", lines)
    groups = grouped(rows)
    for start in range(0, len(groups), 24):
        fig = Figure(figsize=(11.69, 8.27))
        fig.text(.045,.92,"Material and section quantities · visible scope",fontsize=16)
        cols = ("material_id","section_id","pieces","length_m","volume_m3","mass_kg","weight_kN","status")
        labels = list(quantity_display(dict.fromkeys(cols), system))
        cells = [[f"{value:.5f}" if isinstance(value, float) else str(value)
                  for value in quantity_display({k: r[k] for k in cols}, system).values()]
                 for r in groups[start:start+24]]
        ax = fig.add_axes([.035,.06,.93,.80])
        ax.axis("off")
        table = ax.table(cellText=cells, colLabels=labels, colWidths=[.14,.22,.07,.13,.11,.15,.12,.09],loc="upper center")
        table.auto_set_font_size(False)
        table.set_fontsize(8)
        table.scale(1,1.3)
        pdf.savefig(fig)

