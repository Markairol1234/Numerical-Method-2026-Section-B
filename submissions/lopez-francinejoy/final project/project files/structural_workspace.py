"""Shared Qt actions and project-aware structural navigation."""
from PyQt6.QtCore import QEvent, QSettings, QSignalBlocker, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDockWidget, QFrame, QGridLayout, QHeaderView, QHBoxLayout, QLabel, QLineEdit, QMenu, QScrollArea, QTabWidget,
    QStyle, QStyleOptionComboBox, QToolBar, QToolButton, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget,
)
from strux_brand import HORIZONTAL_LOGO, NAME
from engineering_units import ENGLISH, METRIC, display_unit

ANALYTICAL_MEMBER = {"layer": "analytical", "stiffness": True, "mass_properties": True, "load_eligible": True}
DECORATIVE_CONTEXT = {"layer": "non-structural", "stiffness": False, "mass_properties": False, "load_eligible": False}


class _CommandRibbon(QTabWidget):
    resized = pyqtSignal()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resized.emit()


class _ScenarioCombo(QComboBox):
    def sizeHint(self):
        size = super().sizeHint()
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        metrics = self.fontMetrics()
        expanded = self.style().sizeFromContents(
            QStyle.ContentsType.CT_ComboBox, option,
            QSize(metrics.horizontalAdvance(self.currentText()) + 8, metrics.height()), self,
        )
        size.setWidth(max(size.width(), expanded.width()))
        return size


class _WorkspaceDock(QDockWidget):
    """Retain native dock controls with a continuous docked outline."""

    def __init__(self, title, parent):
        super().__init__(title, parent)
        self._outline = QFrame(self)
        self._outline.setObjectName("WorkspaceDockOutline")
        self._outline.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.topLevelChanged.connect(self._update_outline)

    def _update_outline(self):
        self._outline.setVisible(not self.isFloating())
        self._outline.setGeometry(self.rect())
        self._outline.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_outline()


class _RibbonToolButton(QToolButton):
    def actionEvent(self, event):
        super().actionEvent(event)
        if event.type() == QEvent.Type.ActionChanged:
            caption = self.property("ribbonCaption")
            if caption and event.action() == self.defaultAction():
                self.setText(caption)


def install_workspace(window):
    import bridge_core as core
    from project_workspace import project_location, project_settings
    from detail_dialogs import open_member, open_takeoff
    from publication_dialogs import open_structural_drawings
    from engineering_icons import engineering_icon
    from manual_load_sheet import SHEETS
    from result_spreadsheet import NODAL, SUPPORT, ENDS, STATIONS

    actions = {}
    def command(label, callback):
        action = window._menu_actions.get(label) if label in {"Run Analysis", "Fullscreen"} else None
        if action is None:
            action = QAction(label, window)
            action.setToolTip(label)
            if callback is not None:
                action.triggered.connect(lambda _checked=False: callback())
        action.setIcon(engineering_icon(icons.get(label, "table")))
        if label == "Draw Line on Model":
            action.setCheckable(True)
        actions[label] = action
        return action

    def workspace(page):
        return lambda: window.tabs.setCurrentWidget(page)

    window._workspace_actions = actions
    def find_entity():
        window.tabs.setCurrentWidget(window.tab_model)
        explorer.show()
        find.setFocus()
        find.selectAll()

    icons = {
        "New Project": "new", "Open Project": "open", "Save Project": "save", "Save As": "save",
        "Run Analysis": "analysis", "Validate Project": "assessment", "Find Entity": "select",
        "Model": "wireframe", "Zoom Extents": "fit", "Reset Camera": "rotate", "Fullscreen": "fit",
        "Pop Out Model": "projection", "Controls and Shortcuts": "labels",
        "Member Detail Report": "member", "Material Take-Off": "takeoff", "Model Settings": "projection", "Calculation Report": "report", "Results CSV": "export",
        "Create Node by Coordinates": "node", "Edit Nodes": "node", "Nodes": "node",
        "Insert Line": "member", "Insert Rectangle": "projection", "Insert Triangle": "wireframe",
        "Draw Line on Model": "member", "Insert Shape": "projection",
        "Edit Members": "member", "Members": "member", "Assign Member": "section",
        "Edit Supports": "support", "Supports": "support", "Materials": "material", "Sections": "section",
        "Load Cases": "cases", "Load Combinations": "combinations", "Applied Loads": "distributed-load",
        "Manual Nodal Loads": "nodal-load", "Member Point Loads": "point-load",
        "Member Distributed Loads": "distributed-load", "Temperature Parameters": "thermal",
        NODAL: "deflection", SUPPORT: "support", ENDS: "axial", STATIONS: "moment",
        "Result Envelopes": "envelope",
        "Structural Drawings": "wireframe", "Publish Report": "report", "Academic Steel Assessment": "assessment",
        "Architectural": "shaded", "Structural": "wireframe", "Architectural Render": "shaded",
        "Edit Loads and Combinations": "combinations", "Edit Manual Loads": "nodal-load",
        "Validation": "assessment",
        "Combinations": "combinations", "Loads": "distributed-load",
        "Results Workspace": "moment", "Results Settings": "projection",
    }
    commands = {
        "File": (("New Project", window._new_project), ("Open Project", window._open_project_file),
                 ("Save Project", window._save_active_project), ("Save As", window._save_project_as),
                 ("Calculation Report", window._export_calculation_report)),
        "Home": (("Run Analysis", window.run_analysis), ("Validate Project", window._validate_project),
                 ("Find Entity", find_entity), ("Model", workspace(window.tab_model))),
        "Modify": (("Edit Structural Tables", window._edit_project),
                   ("Assign Member", window._assign_selected_member),
                   ("Edit Loads and Combinations", window._edit_load_configuration)),
        "View": (("Zoom Extents", window._fit_current_view),
                 ("Reset Camera", window._reset_model_camera),
                 ("Model Settings", window._open_model_view_settings),
                 ("Fullscreen", window._toggle_fullscreen),
                 ("Pop Out Model", window._pop_out_model),
                 ("Architectural", lambda: window._show_model_presentation("Architectural")),
                 ("Structural", lambda: window._show_model_presentation("Structural")),
                 ("Architectural Render", window._open_architectural_render)),
        "Drawing": (("Create Node by Coordinates", lambda: window._edit_project(table="Draw Node")),
                    ("Draw Line on Model", window._toggle_model_line_drawing),
                    ("Insert Shape", window._insert_model_shape),
                    *((f"Insert {shape}", lambda kind=shape: window._edit_project(table=f"Draw {kind}"))
                      for shape in ("Line", "Rectangle", "Triangle")),
                    ("Edit Nodes", lambda: window._edit_project(table="Nodes")),
                    ("Edit Members", lambda: window._edit_project(table="Members")),
                    ("Edit Supports", lambda: window._edit_project(table="Supports")),
                    ("Structural Drawings", lambda: open_structural_drawings(window))),
        "Spreadsheets": (("Nodes", lambda: window._edit_project(table="Nodes")),
                         ("Members", lambda: window._edit_project(table="Members")),
                         ("Supports", lambda: window._edit_project(table="Supports")),
                         ("Materials", lambda: window._edit_project(table="Materials")),
                         ("Sections", lambda: window._edit_project(table="Sections")),
                         ("Load Cases", workspace(window.tab_loads)),
                         ("Applied Loads", window._inspect_applied_loads),
                         ("Load Combinations", workspace(window.tab_combo)),
                         ("Edit Manual Loads", window._edit_load_configuration),
                         *((name, lambda sheet=name: window._edit_load_configuration(sheet)) for name in SHEETS),
                         ("Temperature Parameters", lambda: (window.tabs.setCurrentWidget(window.tab_loads),
                                                             window.param_temperature.setFocus())),
                         ),
        "Advanced": (("Validation", workspace(window.tab_valid)),
                     ("Combinations", workspace(window.tab_combo)),
                     ("Loads", workspace(window.tab_loads)),
                     ("Controls and Shortcuts", window._show_controls_dialog)),
        "Results": (("Results Workspace", workspace(window.tab_results)),
                    ("Result Tables", None),
                    ("Result Envelopes", window._open_result_envelopes),
                    ("Academic Steel Assessment", window._open_steel_assessment),
                    ("Results CSV", window._export_results_csv),
                    ("Results Settings", window._open_results_view_settings),
                    ("Member Detail Report", lambda: open_member(window)),
                    ("Material Take-Off", lambda: open_takeoff(window)),
                    ("Publish Report", lambda: actions["Calculation Report"].trigger())),
    }
    ribbon = _CommandRibbon(window)
    ribbon.setObjectName("StructuralRibbon")
    ribbon.setDocumentMode(True)
    ribbon.tabBar().setUsesScrollButtons(False)
    ribbon.tabBar().setElideMode(Qt.TextElideMode.ElideNone)
    captions = {
        "Home": ((0, "Analysis"), (2, "Selection and model")),
        "Modify": ((0, "Editing"), (2, "Loading")),
        "View": ((0, "Navigation"), (2, "Workspace"), (5, "Model presentation")),
        "Drawing": ((0, "Drafting"), (6, "Model Editing")),
        "Spreadsheets": ((0, "Model data"), (5, "Loads and combinations")),
        "Advanced": ((0, "Diagnostics and loading"),),
        "Results": ((0, "Analysis Results"), (4, "Export and Display")),
    }
    short_labels = {
        "Run Analysis": "Run", "Validate Project": "Validate", "Find Entity": "Find",
        "Edit Structural Tables": "Tables", "Assign Member": "Assign",
        "Edit Loads and Combinations": "Load Setup", "Zoom Extents": "Fit", "Reset Camera": "Reset",
        "Model Settings": "Settings", "Fullscreen": "Full",
        "Pop Out Model": "Pop Out", "Architectural Render": "Render",
        "Architectural": "Architecture", "Structural": "Structure",
        "Create Node by Coordinates": "New Node", "Edit Nodes": "Nodes", "Edit Members": "Members",
        "Draw Line on Model": "Draw Line",
        "Edit Supports": "Supports", "Structural Drawings": "Drawings",
        "Manual Nodal Loads": "Nodal", "Member Point Loads": "Point",
        "Member Distributed Loads": "Distributed\nLoads", "Temperature Parameters": "Thermal",
        "Load Cases": "Cases", "Load Combinations": "Combos", "Applied Loads": "Applied",
        "Edit Manual Loads": "Manual", "Controls and Shortcuts": "Shortcuts",
        "Results Workspace": "Workspace", "Result Envelopes": "Envelopes",
        "Academic Steel Assessment": "Assess", "Results Settings": "Settings",
        "Member Detail Report": "Detail", "Material Take-Off": "Take-Off",
    }

    descriptions = {
        "Architectural Render": "Open a shaded waterfront perspective with pan and zoom.",
        "Architectural": "Show the architectural presentation in the model workspace.",
        "Structural": "Show the analytical model in the model workspace.",
        "Pop Out Model": "Move the live 3D model into a separate window.",
        "Run Analysis": "Solve the active project and update its results.",
        "Validate Project": "Review load equilibrium and model validation.",
        "Find Entity": "Find and select a node or member by ID.",
        "Panels": "Show Model Explorer or Properties, or reset the workspace layout.",
        "Zoom Extents": "Fit the entire model in the active viewport.",
        "Reset Camera": "Restore the model's default camera orientation.",
        "Fullscreen": "Toggle fullscreen mode.",
        "Model Settings": "Configure the renderer, model appearance, and visibility.",
        "Create Node by Coordinates": "Insert a node by entering its X, Y, and Z coordinates.",
        "Insert Line": "Add one structural member between two coordinates and select its material and section.",
        "Draw Line on Model": "Drag between model joints to add a draft member. Press Esc to review the draft.",
        "Insert Shape": "Create a rectangle or triangle and assign its material and section.",
        "Insert Rectangle": "Add a four-member perimeter in the selected plane.",
        "Insert Triangle": "Add a three-member perimeter from three coordinates.",
        "Assign Member": "Assign a material and section to the selected member.",
        "Applied Loads": "Inspect the individual load records behind the active scenario.",
        "Load Combinations": "Review load factors and combination results.",
        "Temperature Parameters": "Open the temperature-change input.",
        "Results Settings": "Choose the diagrams, labels, and overlays shown on the model.",
        "Member Detail Report": "Inspect one member's properties and results or export its report.",
        "Material Take-Off": "Summarize member quantities, volume, mass, and weight.",
        "Academic Steel Assessment": "Review steel assessment inputs and reference applicability.",
        "Result Tables": "Open displacement, reaction, and member force spreadsheets.",
        "Publish Report": "Choose and export the sections of a calculation report.",
        "Results CSV": "Save the active results as a CSV file.",
    }
    purposes = {
        "Modify": "Edit the active project.",
        "Drawing": "Create, edit, or inspect model geometry.",
        "Spreadsheets": "Open the corresponding project data or load controls.",
        "Results": "Inspect or export results from the active project.",
    }

    def ribbon_button(tool, label, category=""):
        tool.setProperty("ribbonCommand", True)
        tool.ensurePolished()
        tool.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        tool.setIconSize(QSize(23, 23))
        metrics = tool.fontMetrics()
        caption = short_labels.get(label, label)
        words = label.split()
        if metrics.horizontalAdvance(label) <= 88:
            caption = label
        else:
            pairs = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
            fitting = [pair for pair in pairs if max(map(metrics.horizontalAdvance, pair)) <= 88]
            if fitting:
                caption = "\n".join(min(fitting, key=lambda pair: max(map(metrics.horizontalAdvance, pair))))
        padding = 26 if tool.menu() is not None or label == "Panels" else 18
        tool.setFixedSize(max(58, max(map(metrics.horizontalAdvance, caption.splitlines())) + padding),
                          2 * metrics.height() + 30)
        tool.setProperty("ribbonCaption", caption)
        tool.setText(caption)
        purpose = descriptions.get(label, purposes.get(category, "Open the named STRUX tool or workspace."))
        tooltip = f"{label}\n{purpose}"
        action = tool.defaultAction()
        if action is not None:
            action.setToolTip(tooltip)
        tool.setToolTip(tooltip)
        tool.setAccessibleDescription(purpose)
        tool.setAccessibleName(label)

    command_pages = []
    for category, entries in commands.items():
        menu = window.menuBar().addMenu(category)
        if category == "File":
            file_menu = menu
            for label, callback in entries:
                if label == "Calculation Report":
                    menu.addSeparator()
                menu.addAction(command(label, callback))
            continue
        page = QWidget()
        row = QHBoxLayout(page)
        row.setContentsMargins(6, 3, 6, 3)
        row.setSpacing(5)
        groups = dict(captions[category])
        for index, (label, callback) in enumerate(entries):
            if index in groups:
                if index:
                    divider = QFrame(page)
                    divider.setObjectName("RibbonGroupSeparator")
                    divider.setFixedWidth(1)
                    row.addWidget(divider)
                group = QVBoxLayout()
                group.setContentsMargins(0, 0, 0, 0)
                group.setSpacing(2)
                buttons = QGridLayout()
                buttons.setSpacing(2)
                group_start = index
                rows = 1
                group.addLayout(buttons)
                group.addStretch(1)
                if category == "View" and index == 2:
                    panels = QToolButton(page)
                    ribbon_button(panels, "Panels", category)
                    buttons.addWidget(panels, 0, min(start for start in groups if start > index) - index)
                caption = QLabel(groups[index])
                caption.setObjectName("RibbonGroupCaption")
                caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
                group.addWidget(caption)
                row.addLayout(group)
                if index:
                    menu.addSeparator()
            tool = _RibbonToolButton(page)
            if label == "Result Tables":
                sheets = QMenu("Result Tables", window)
                for name in (NODAL, SUPPORT, ENDS, STATIONS):
                    sheets.addAction(command(name, lambda kind=name: window._open_result_spreadsheet(kind)))
                action = sheets.menuAction()
                actions[label] = action
                action.setIcon(engineering_icon(icons.get(label, "table")))
                tool.setIcon(action.icon())
                tool.setMenu(sheets)
                tool.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            else:
                action = command(label, callback)
                tool.setDefaultAction(action)
            menu.addAction(action)
            ribbon_button(tool, label, category)
            column, tool_row = divmod(index - group_start, rows)
            buttons.addWidget(tool, tool_row, column)
        row.addStretch(1)
        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(page)
        command_pages.append((page, scroll))
        ribbon.addTab(scroll, category)
    menu_bar = window.menuBar()
    reopen = next(action for action in menu_bar.actions()[0].menu().actions()
                  if action.text() == "Reopen Current Database")
    file_menu.insertAction(actions["Calculation Report"], reopen)
    file_menu.insertAction(actions["Calculation Report"], command("Open Legacy Database Folder", window._open_database_folder))
    recent = file_menu.addMenu("Recent Files")
    recent.aboutToShow.connect(lambda: window._populate_recent_projects(recent))
    file_menu.addAction("Welcome to STRUX", window._show_welcome)
    file_menu.addSeparator()
    file_menu.addAction(command("Exit", window.close))
    file_corner = QWidget(ribbon)
    file_corner.setObjectName("RibbonFileCorner")
    file_layout = QVBoxLayout(file_corner)
    file_layout.setContentsMargins(0, 0, 0, 0)
    file_button = QToolButton(file_corner)
    file_button.setText("File")
    file_button.setObjectName("WorkspaceFile")
    file_button.setToolTip("Open the project and report menu")
    file_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    file_button.setMenu(file_menu)
    file_button.ensurePolished()
    # Match the ribbon tab font and padding. Qt insets a corner widget by
    # two pixels, so its contents must fit inside the shorter corner area.
    file_button.setFixedHeight(file_button.fontMetrics().height() + 10)
    file_layout.addWidget(file_button, alignment=Qt.AlignmentFlag.AlignTop)
    file_corner.setFixedHeight(file_button.height() + 2)
    ribbon.setCornerWidget(file_corner, Qt.Corner.TopLeftCorner)
    quick = QToolBar("Quick Access", window)
    quick.setObjectName("QuickAccess")
    quick.setIconSize(QSize(19, 19))
    quick.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
    for name in ("New Project", "Open Project", "Save Project", "Run Analysis", "Zoom Extents", "Fullscreen", "Calculation Report"):
        quick.addAction(actions[name])
    window.ribbon = ribbon

    # Reuse Model controls and actions in a compact strip and vertical toolbar.
    viewport = QToolBar("Model navigation", window.tab_model)
    viewport.setObjectName("EngineeringViewportToolbar")
    viewport.setOrientation(Qt.Orientation.Vertical)
    viewport.setIconSize(QSize(18, 18))
    viewport.setStyleSheet("QToolButton { padding: 3px; }")
    for title, icon in (("Rotate mode", "rotate"), ("Pan mode", "pan"), ("Zoom In", "zoom-in"),
                        ("Zoom Out", "zoom-out"), ("Fit all", "fit"), ("Grid", "grid")):
        action = window._menu_actions.get(title)
        if action is not None:
            action.setIcon(engineering_icon(icon))
            if title in ("Rotate mode", "Pan mode"):
                action.setCheckable(True)
                action.setChecked(title.startswith(window._viewer_mode.capitalize()))
            viewport.addAction(action)
    viewport.addAction(actions["Find Entity"])
    viewport.addAction(actions["Model Settings"])
    model_layout = window.tab_model.layout()
    model_layout.setContentsMargins(8, 4, 8, 5)
    model_layout.setSpacing(4)
    split = window.model_view_stack.parentWidget()
    index = model_layout.indexOf(split)
    drafting = QHBoxLayout()
    for label in ("Draw Line on Model", "Insert Shape"):
        tool = QToolButton(window.tab_model)
        tool.setDefaultAction(actions[label])
        tool.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        tool.setAccessibleName(label)
        drafting.addWidget(tool)
    drafting.addStretch(1)
    model_layout.insertLayout(index, drafting)
    index += 1
    model_layout.removeWidget(split)
    center = QHBoxLayout()
    center.addWidget(viewport)
    center.addWidget(split, 1)
    model_layout.insertLayout(index, center, 1)

    results = QToolBar("Model results", window.tab_model)
    results.setObjectName("EngineeringResultsToolbar")
    results.setIconSize(QSize(18, 18))
    results.setStyleSheet("QToolButton { padding: 3px; }")
    for action, icon in ((window.deflected_shape_check, "deflection"), (window.color_by_force_check, "axial")):
        action.setIcon(engineering_icon(icon))
        results.addAction(action)
    for label in (SUPPORT, "Result Envelopes", "Academic Steel Assessment"):
        results.addAction(actions[label])
    diagram = QComboBox(results)
    diagram.setToolTip("Signed member force diagram")
    diagrams = {"Undeformed Model": "None", "Axial (N)": "Axial", "Shear (Vy)": "Shear Local Y",
                "Shear (Vz)": "Shear Local Z", "Torsion (T)": "Torsion Local X",
                "Moment (My)": "Moment Local Y", "Moment (Mz)": "Moment Local Z"}
    for label, value in diagrams.items():
        diagram.addItem(label, value)

    def set_view(**changes):
        from dataclasses import replace
        window._apply_model_view_settings(replace(window.model_view_settings, **changes))

    def model_diagram():
        from dataclasses import replace
        if diagram.currentData() == "None":
            window.deflected_shape_check.setChecked(False)
        window._apply_results_view_settings(replace(window.results_view_settings,
                                                    diagram=diagram.currentData()))

    diagram.currentIndexChanged.connect(model_diagram)
    results.addWidget(diagram)
    model_layout.addWidget(results)

    header_bar = QToolBar("Model scenario", window.tab_model)
    header_bar.setObjectName("EngineeringScenarioToolbar")
    header_bar.setIconSize(QSize(18, 18))
    header_bar.setStyleSheet("QToolButton { padding: 3px; }")
    presentation = QComboBox(header_bar)
    presentation.setAccessibleName("Model presentation")
    presentation.addItems(("Structural", "Architectural"))
    presentation.currentTextChanged.connect(window._show_model_presentation)
    header_bar.addWidget(presentation)
    layers = QToolButton(header_bar)
    layers.setText("Layers")
    layers.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    layer_menu = QMenu(layers)
    analytical = layer_menu.addAction("Analytical members")
    analytical.setCheckable(True)
    analytical.toggled.connect(lambda checked: set_view(members_visible=checked))
    context = layer_menu.addAction("Non-structural context")
    context.setCheckable(True)
    context.setToolTip("Decorative geometry only. It contributes no stiffness, mass or loads.")
    layer_menu.setToolTipsVisible(True)
    context.toggled.connect(window._set_visual_context_visible)
    layers.setMenu(layer_menu)
    header_bar.addWidget(layers)
    for preset, action in window._model_view_preset_actions.items():
        action.setIcon(engineering_icon("wireframe" if preset == "3D" else "axes"))
        header_bar.addAction(action)
    projection = QComboBox(header_bar)
    projection.setToolTip("Model projection")
    projection.addItems(("Perspective", "Orthographic"))
    projection.currentTextChanged.connect(lambda text: set_view(projection=text))
    header_bar.addWidget(projection)
    scenario = _ScenarioCombo(header_bar)
    scenario.setAccessibleName("Model scenario")
    scenario.setToolTip("Select a basic load case or combination")
    scenario.setMinimumContentsLength(12)
    scenario.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    def select_scenario():
        scenario.updateGeometry()
        entry = scenario.currentData()
        if entry is not None:
            window.load_filter.clear()
            window._switch_load_category(window.entries[entry][0])
            window._on_load_selection_changed(entry)
    scenario.currentIndexChanged.connect(select_scenario)
    header_bar.addWidget(scenario)
    header_bar.addAction(actions["Model Settings"])
    for label, setting, icon in (("Nodes", "show_nodes", "node"),
                                 ("Global axes", "show_global_axes", "axes")):
        action = header_bar.addAction(engineering_icon(icon), label)
        action.setCheckable(True)
        action.triggered.connect(lambda checked, key=setting: set_view(**{key: checked}))
        action.setData(setting)
    window.show_model_ids_check.setIcon(engineering_icon("labels"))
    header_bar.addAction(window.show_model_ids_check)
    model_layout.insertWidget(0, header_bar)

    def sync_display():
        with (QSignalBlocker(diagram), QSignalBlocker(projection), QSignalBlocker(scenario),
              QSignalBlocker(presentation), QSignalBlocker(context), QSignalBlocker(analytical)):
            presentation.setCurrentText(window._model_presentation)
            context.setChecked(window._show_visual_context[window._model_presentation])
            analytical.setChecked(window.model_view_settings.members_visible)
            if diagram.findData(window.results_view_settings.diagram) >= 0:
                diagram.setCurrentIndex(diagram.findData(window.results_view_settings.diagram))
            projection.setCurrentText(window.model_view_settings.projection)
            if scenario.count() != len(window.entries) or getattr(scenario, "_entries", None) != window.entries:
                scenario.clear()
                for idx, (category, item) in enumerate(window.entries):
                    scenario.addItem(f"{item.id} | {item.name}", idx)
                scenario._entries = list(window.entries)
            scenario.setCurrentIndex(scenario.findData(window._selected_idx))
            scenario.setToolTip(scenario.currentText() or "Select a basic load case or combination")
            scenario.updateGeometry()
        for action in header_bar.actions():
            if action.data() in ("show_nodes", "show_global_axes"):
                action.setChecked(getattr(window.model_view_settings, action.data()))
        diagram.setEnabled(window._analysis_state() == "current")
    window._sync_workspace_display = sync_display
    menu_bar = window.menuBar()
    command_menu = QMenu(window)
    command_menu.setObjectName("WorkspaceCommandsMenu")
    for action in menu_bar.actions():
        command_menu.addAction(action)
        menu = action.menu()
        if menu is not None:
            for entry in menu.actions():
                if not entry.shortcut().isEmpty():
                    window.addAction(entry)
    from academic_help import install_help
    install_help(window, command_menu, actions["Controls and Shortcuts"])
    from analysis_inspection import show_numerical_method
    analysis_menu = command_menu.addMenu("Analysis information")
    analysis_menu.addAction("Numerical Method Information", lambda: show_numerical_method(window))
    from benchmark_inspection import show_benchmarks
    benchmarks = analysis_menu.addAction("Independent Benchmarks", lambda: show_benchmarks(window))
    window.benchmark_table.addAction(benchmarks)
    window.benchmark_table.setContextMenuPolicy(Qt.ContextMenuPolicy.ActionsContextMenu)
    window.benchmark_table.setToolTip("Right-click for independent reference equations and detailed comparisons.")
    from analysis_summary import show_analysis_summary, show_model_diagnostics
    analysis_menu.addAction("Analysis Summary", lambda: show_analysis_summary(window))
    analysis_menu.addAction("Model Diagnostics", lambda: show_model_diagnostics(window))
    publication = command_menu.addMenu("Publication")
    from strux_ui import install_appearance_menu
    appearance_menu = command_menu.addMenu("Appearance")
    install_appearance_menu(window, appearance_menu)
    for name in ("Calculation Report", "Structural Drawings", "Member Detail Report", "Material Take-Off", "Results CSV"):
        publication.addAction(actions[name])
    publication.addAction(window.save_png_action)
    from poster_publication import install_poster_menu
    install_poster_menu(window, publication)
    publication.addSeparator()
    publication.addAction(benchmarks)
    command_button = QToolButton(quick)
    command_button.setObjectName("WorkspaceCommands")
    command_button.setText("Commands")
    command_button.setToolTip("Open project, workspace and ribbon commands, including when the ribbon is collapsed")
    command_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    command_button.setMenu(command_menu)
    quick.addWidget(command_button)
    # A main-window menu widget sits above the entire dock area. Retain the
    # original menus as action owners for compatibility and the Commands menu.
    menu_bar.hide()
    top = QWidget(window)
    top_layout = QVBoxLayout(top)
    top_layout.setContentsMargins(0, 0, 0, 0)
    top_layout.setSpacing(2)
    header_widget = QWidget(top)
    header_widget.setObjectName("StruxHeader")
    header = QHBoxLayout(header_widget)
    header.setContentsMargins(0, 0, 10, 0)
    header.addWidget(quick, 1)
    theme_button = QToolButton(header_widget)
    theme_button.setObjectName("AppearanceButton")
    theme_button.setText("Light / Dark")
    theme_button.setToolTip("Switch between Light Mode and Dark Mode")
    theme_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    theme_button.setMenu(appearance_menu)
    header.addWidget(theme_button)
    units = QComboBox(window)
    units.setObjectName("EngineeringUnits")
    units.setAccessibleName("Engineering units")
    units.setToolTip("Switch supported engineering displays and load inputs. Project coordinates and solver values stay in SI.")
    units.addItems((METRIC, ENGLISH))
    units.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
    units.currentTextChanged.connect(window._set_unit_system)
    def size_header_dropdowns():
        units.ensurePolished()
        command_button.ensurePolished()
        # Use the Commands height and give both controls room for the full unit names.
        command_button.setFixedWidth(max(command_button.sizeHint().width(), units.sizeHint().width()))
        height = max(command_button.sizeHint().height(), units.sizeHint().height())
        command_button.setFixedHeight(height)
        units.setFixedSize(command_button.width(), height)

    size_header_dropdowns()
    quick.addWidget(units)
    logo = QLabel(header_widget)
    logo.setObjectName("StruxLogo")
    logo.setAccessibleName(NAME)
    logo.setPixmap(QPixmap(str(HORIZONTAL_LOGO)).scaledToHeight(28, Qt.TransformationMode.SmoothTransformation))
    header.addWidget(logo)
    top_layout.addWidget(header_widget)
    top_layout.addWidget(ribbon)
    divider = QFrame(top)
    divider.setObjectName("WorkspaceSeparator")
    divider.setFixedHeight(1)
    top_layout.addWidget(divider)
    menu_bar.setParent(top)
    window.setMenuWidget(top)
    window.legacy_workspace_menu = menu_bar

    explorer = _WorkspaceDock("Model Explorer", window)
    explorer.setObjectName("StructuralExplorer")
    pane = QWidget(explorer)
    area = QVBoxLayout(pane)
    area.setContentsMargins(8, 8, 8, 8)
    area.setSpacing(8)
    find = QLineEdit(pane)
    find.setPlaceholderText("Search Model…")
    find.setToolTip("Filter by node or member ID, member group, material or section. "
                    "Press Enter for an exact or unique match.")
    area.addWidget(find)
    tree = QTreeWidget(pane)
    tree.setHeaderHidden(True)
    tree.header().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    tree.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    tree.setUniformRowHeights(True)
    tree.setIndentation(12)
    area.addWidget(tree)
    window._add_row_navigation(area, tree, ("Previous", "Next"))
    pane.setMinimumWidth(190)
    explorer.setWidget(pane)
    explorer.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
    explorer.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable)
    window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, explorer)

    properties = _WorkspaceDock("Properties", window)
    properties.setObjectName("StructuralProperties")
    detail = window.detail
    window.model_detail_card.setObjectName("WorkspaceDetail")
    window.model_detail_card.setMinimumWidth(160)
    window.model_detail_card.setMaximumWidth(16777215)
    focus_selection = QAction("Focus selected entity (OpenGL)", detail)
    focus_selection.triggered.connect(
        lambda: window._focus_renderer_on(window._selected) if window._selected is not None else None)
    detail.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

    def properties_menu(position):
        menu = detail.createStandardContextMenu()
        menu.addSeparator()
        menu.addAction(actions["Member Detail Report"])
        focus_selection.setEnabled(window._selected is not None and window._active_renderer == "OpenGL")
        menu.addAction(focus_selection)
        menu.exec(detail.viewport().mapToGlobal(position))

    detail.customContextMenuRequested.connect(properties_menu)
    properties.setWidget(window.model_detail_card)
    properties.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
    properties.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable)
    window.splitDockWidget(explorer, properties, Qt.Orientation.Vertical)
    screen_area = window.screen().availableGeometry()
    compact = screen_area.width() < 1100
    compact_height = screen_area.height() < 650
    sidebar_width = 210 if compact else 290
    window.resizeDocks([explorer], [sidebar_width], Qt.Orientation.Horizontal)
    view_menu = next(a.menu() for a in menu_bar.actions() if a.text() == "View")
    explorer_visibility = explorer.toggleViewAction()
    properties_visibility = properties.toggleViewAction()
    view_menu.addAction(explorer_visibility)
    view_menu.addAction(properties_visibility)
    legacy_model_bar = next(scroll for scroll in window.tab_model.findChildren(QScrollArea)
                            if scroll.widget() is not None and scroll.widget().objectName() == "ModelToolbar")
    show_model_controls = QAction("Show Extra Model Controls", window, checkable=True)
    show_model_controls.setChecked(not compact_height)
    show_model_controls.toggled.connect(legacy_model_bar.setVisible)
    legacy_model_bar.setVisible(show_model_controls.isChecked())
    view_menu.addAction(show_model_controls)
    if compact_height:
        window.model_view_hint.hide()


    role = Qt.ItemDataRole.UserRole
    project_name = project_settings(core.DATA_DIR)["name"]
    root = QTreeWidgetItem(tree, ["Model Data" if project_name == "model_data" else project_name])
    root.setToolTip(0, project_name)
    root.setIcon(0, engineering_icon("wireframe"))
    groups = {
        "Geometry": (("Nodes", ((f"N{k}", ("node", k)) for k in core.NODES)),
                     ("Members", ((k, ("member", k)) for k, *_ in core.MEMBERS)),
                     ("Supports", ((f"N{k}", ("node", k)) for k in core.SUPPORTS))),
        "Properties": (("Materials", ((k, ("material", k)) for k in core.MATERIALS)),
                       ("Sections", ((k, ("section", k)) for k in core.SECTIONS)),
                       ("Member Groups", ((k.replace("_", " ").title(), ("group", k))
                                          for k in sorted(set(core.MEMBER_GROUPS.values()))))),
        "Loading": (("Load Cases", ((f"{c.id} | {c.name}", ("case", c.id))
                                    for c in window.model.load_cases)),
                    ("Combinations", ((f"{c.id} | {c.name}", ("combination", c.id))
                                      for c in window.model.defined_combinations))),
        "Analysis": (("Validation", (("Open diagnostics", ("workspace", window.tab_valid)),)),),
        "Results": (("Results", (("Open results", ("workspace", window.tab_results)),
                                 ("Envelopes", ("action", "Result Envelopes")),
                                 ("Academic Steel Assessment", ("action", "Academic Steel Assessment")))),),
    }
    items = []
    geometry_items = {}
    tree_icons = {"Geometry": "wireframe", "Nodes": "node", "Members": "member",
                  "Supports": "support", "Properties": "table", "Materials": "material",
                  "Sections": "section", "Loading": "distributed-load", "Load Cases": "cases",
                  "Combinations": "combinations", "Analysis": "analysis", "Results": "moment"}
    for group, collections in groups.items():
        parent = QTreeWidgetItem(root, [group])
        parent.setIcon(0, engineering_icon(tree_icons[group]))
        for title, values in collections:
            entries = list(values)
            category = QTreeWidgetItem(parent, [f"{title} ({len(entries)})"])
            category.setToolTip(0, category.text(0))
            category.setIcon(0, engineering_icon(tree_icons.get(title, "table")))
            for label, payload in entries:
                item = QTreeWidgetItem(category, [label])
                item.setData(0, role, payload)
                item.setToolTip(0, label)
                items.append(item)
                kind, key = payload
                if kind in {"node", "member"}:
                    geometry_items.setdefault(key, item)
                if kind == "member":
                    item.setData(0, int(role) + 1, ANALYTICAL_MEMBER)
                    item.setToolTip(0, f"{label} · Analytical Member")
    visual = QTreeWidgetItem(root.child(0), [f"Visual Context ({len(core.VISUAL_CONTEXT)})"])
    visual.setIcon(0, engineering_icon("wireframe"))
    visual.setData(0, int(role) + 1, DECORATIVE_CONTEXT)
    visual.setToolTip(0, "Decorative geometry only · excluded from stiffness, mass and loads")
    root.setExpanded(True)
    root.child(0).setExpanded(True)

    def choose(item, _column):
        data = item.data(0, role)
        if not data:
            return
        kind, key = data
        if kind in {"node", "member"}:
            window.tabs.setCurrentWidget(window.tab_model)
            window._select_structural_entity(key)
        elif kind == "workspace":
            window.tabs.setCurrentWidget(key)
        elif kind == "action":
            actions[key].trigger()
        elif kind in {"case", "combination"}:
            for index, (category, scenario) in enumerate(window.entries):
                if (category == "Load Case") == (kind == "case") and scenario.id == key:
                    window.tabs.setCurrentWidget(window.tab_loads)
                    window.load_filter.clear()
                    window._switch_load_category(category)
                    window._on_load_selection_changed(index)
                    window._set_property_detail([
                        f"{'Load Case' if kind == 'case' else 'Load Combination'} {key}",
                        f"Name: {scenario.name}",
                    ])
                    break
        elif kind == "group":
            count = sum(group == key for group in core.MEMBER_GROUPS.values())
            window._set_property_detail([f"Member Group · {item.text(0)}", f"Identifier: {key}", f"Members: {count}"])
        else:
            record = (core.MATERIALS if kind == "material" else core.SECTIONS)[key]
            window._set_property_detail([f"{kind.title()} · {key}", *(f"{field}: {value}" for field, value in record.items())])
    def member_menu(point):
        item = tree.itemAt(point)
        payload = item.data(0, role) if item else None
        if payload and payload[0] == "member":
            window._select_structural_entity(payload[1])
            menu = QMenu(tree)
            menu.addAction(actions["Member Detail Report"])
            menu.exec(tree.viewport().mapToGlobal(point))
    tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    tree.customContextMenuRequested.connect(member_menu)

    def search(text):
        query = text.strip().casefold()
        for item in items:
            matches = query in item.text(0).casefold() or (
                item.data(0, role)[0] == "group" and query in item.data(0, role)[1].casefold()
            )
            item.setHidden(not matches)
            if matches and query:
                item.parent().setExpanded(True)
                item.parent().parent().setExpanded(True)
    def activate_match():
        query = find.text().strip().casefold()
        if not query:
            return
        visible = [item for item in items if not item.isHidden()]
        exact = [item for item in visible if item.text(0).casefold() == query or (
            item.data(0, role)[0] == "group" and item.data(0, role)[1].casefold() == query
        )]
        # A support and its node have the same identity.
        matches = {tuple(item.data(0, role)): item for item in (exact or visible)}
        if len(matches) == 1:
            item = next(iter(matches.values()))
            tree.setCurrentItem(item)
            choose(item, 0)
        elif visible:
            tree.setCurrentItem(visible[0])
            tree.setFocus()
        else:
            window.statusBar().showMessage("No matching project record.", 3000)

    find.textChanged.connect(search)
    find.textChanged.connect(lambda: sync_entity(window._selected))
    find.returnPressed.connect(activate_match)
    tree.itemClicked.connect(choose)
    activate = QAction(tree)
    activate.setShortcuts(["Return", "Enter"])
    activate.setShortcutContext(Qt.ShortcutContext.WidgetShortcut)
    activate.triggered.connect(lambda: choose(tree.currentItem(), 0) if tree.currentItem() else None)
    tree.addAction(activate)

    def sync_entity(key):
        item = geometry_items.get(key)
        if key is None:
            tree.setCurrentItem(None)
        elif item is not None and not item.isHidden():
            tree.setCurrentItem(item)
            tree.scrollToItem(item)
        elif item is not None:
            tree.setCurrentItem(None)
        editor = getattr(window, "_live_project_editor", None)
        if editor is not None and editor.workspace.path == core.DATA_DIR:
            editor.select_entity(key)
        sheet = getattr(window, "_result_sheet", None)
        if sheet is not None and sheet.isVisible():
            sheet.sync_entity(key)
        combo = window.selected_member_combo
        index = combo.findText(key) if isinstance(key, str) else 0
        if index >= 0 and combo.currentIndex() != index:
            with QSignalBlocker(combo):
                combo.setCurrentIndex(index)
            window._update_selected_member(combo.currentText())
        window._refresh_workspace_status()

    window._sync_structural_selection = sync_entity
    window.workspace_status = QLabel(window)
    window.workspace_status.setMaximumWidth(525)
    window.statusBar().addPermanentWidget(window.workspace_status)

    def refresh_status():
        sync_display()
        case, combination = window._current()
        scenario = case or combination
        state = getattr(window, "_analysis_activity", None) or window._analysis_state()
        entity = window._selected
        selected = f"N{entity}" if isinstance(entity, int) else (entity or "—")
        active = window.tabs.tabText(window.tabs.currentIndex())
        location = project_location(core.DATA_DIR)
        window.workspace_status.setText(
            f"{location.name} | {active} | {selected} | analysis {state}")
        window.workspace_status.setToolTip(
            f"{location} | {active} | {len(core.NODES)} nodes, {len(core.MEMBERS)} members, "
            f"{len(core.SUPPORTS)} supports | {', '.join(display_unit(unit, getattr(window, 'unit_system', METRIC)) for unit in ('m', 'kN', 'MPa'))} | {selected} | "
            f"Scenario {scenario.id}: {scenario.name} | {window._active_renderer} | analysis {state}")

    window._refresh_workspace_status = refresh_status
    window.tabs.currentChanged.connect(refresh_status)
    window._refresh_workspace_status()
    window.structural_explorer = tree
    window.structural_properties = detail

    settings = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
    explorer.show()
    properties.show()
    default_state = window.saveState(7)
    default_geometry = window.saveGeometry()

    def reset_layout():
        window.restoreState(default_state, 7)
        for dock in (explorer, properties):
            dock.setFloating(False)
            dock.show()
        window.resizeDocks([explorer], [sidebar_width], Qt.Orientation.Horizontal)
        window.restoreGeometry(default_geometry)
        fold.setChecked(True)
        ribbon.show()
        ribbon.setCurrentIndex(0)
        settings.remove("phase7Workspace")
        keep_on_screen()

    def keep_on_screen():
        screen = QApplication.screenAt(window.frameGeometry().center()) or window.screen()
        if screen is None or window.isMaximized() or window.isFullScreen():
            return
        area = screen.availableGeometry()
        window.resize(min(window.width(), area.width()), min(window.height(), area.height()))
        window.move(max(area.left(), min(window.x(), area.right() - window.width() + 1)),
                    max(area.top(), min(window.y(), area.bottom() - window.height() + 1)))

    def save_layout():
        settings.setValue("phase7Workspace/alignedDocks", True)
        settings.setValue("phase7Workspace/state", window.saveState(7))
        settings.setValue("phase7Workspace/geometry", window.saveGeometry())
        settings.setValue("phase7Workspace/ribbon", ribbon.isVisibleTo(window))
        settings.setValue("phase7Workspace/tab", window.tabs.currentIndex())

    fold = QAction("Show Ribbon", window, checkable=True)
    fold.toggled.connect(ribbon.setVisible)
    view_menu.addAction(fold)
    reset = command("Reset Workspace Layout", reset_layout)
    view_menu.addAction(reset)
    command_menu.addSeparator()
    command_menu.addAction(explorer_visibility)
    command_menu.addAction(properties_visibility)
    command_menu.addAction(fold)
    command_menu.addAction(reset)

    view_panels = panels
    view_panels.setText("Panels")
    view_panels.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    panel_menu = QMenu(view_panels)
    panel_menu.addActions([explorer_visibility, properties_visibility, reset])
    view_panels.setMenu(panel_menu)
    view_panels.setToolTip("Show Properties or Model Explorer, or reset the workspace")
    view_panels.setIcon(engineering_icon("projection"))
    command_height = max(page.sizeHint().height() for page, _ in command_pages)
    for page, scroll in command_pages:
        page.setMinimumWidth(page.sizeHint().width())
        page.setFixedHeight(command_height)
    widest_command_page = max(page.minimumWidth() for page, _ in command_pages)

    def fit_ribbon_height():
        current = ribbon.currentWidget()
        if current is None:
            return
        # Keep a common height across tabs. Only reserve the horizontal scrollbar
        # strip if at least one ribbon page needs it at the current window width.
        overflow = widest_command_page > current.width()
        allowance = current.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent) if overflow else 0
        for _, scroll in command_pages:
            height = command_height + allowance
            if scroll.minimumHeight() != height:
                scroll.setFixedHeight(height)

    ribbon.resized.connect(fit_ribbon_height)
    fit_ribbon_height()
    window._save_structural_layout = save_layout
    geometry = settings.value("phase7Workspace/geometry")
    state = settings.value("phase7Workspace/state")
    if geometry is not None:
        window.restoreGeometry(geometry)
    if state is not None:
        restored = window.restoreState(state, 7)
        if not settings.value("phase7Workspace/alignedDocks", False, type=bool):
            settings.setValue("phase7WorkspaceBackup/state", state)
            if geometry is not None:
                settings.setValue("phase7WorkspaceBackup/geometry", geometry)
            if not restored or explorer.isHidden():
                explorer.setFloating(False)
                window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, explorer)
                explorer.show()
            settings.setValue("phase7Workspace/alignedDocks", True)
    fold.setChecked(settings.value("phase7Workspace/ribbon", True, type=bool))
    if any(dock.isFloating() or window.dockWidgetArea(dock) != Qt.DockWidgetArea.RightDockWidgetArea
           for dock in (explorer, properties)):
        for dock in (explorer, properties):
            visible = not dock.isHidden()
            dock.setFloating(False)
            window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
            dock.setVisible(visible)
        window.splitDockWidget(explorer, properties, Qt.Orientation.Vertical)
    ribbon.setVisible(fold.isChecked())
    units.currentTextChanged.connect(lambda system: settings.setValue("phase7Workspace/units", system))
    units.setCurrentText(settings.value("phase7Workspace/units", METRIC, type=str))
    tab = settings.value("phase7Workspace/tab", 0, type=int)
    if 0 <= tab < window.tabs.count():
        window.tabs.setCurrentIndex(tab)
    keep_on_screen()
