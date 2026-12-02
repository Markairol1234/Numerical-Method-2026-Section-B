"""Read-only engineering tables with raw numeric values."""
from PyQt6.QtCore import QAbstractTableModel, QSortFilterProxyModel, Qt, QTimer
from PyQt6.QtGui import QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import QAbstractItemView, QHBoxLayout, QHeaderView, QLabel, QPushButton, QTableView
from strux_brand import NUMERIC_FONT, UI_FONT
from strux_ui import CONTENT_FONT_PT


def apply_spreadsheet_font(table):
    font = QFont(UI_FONT, CONTENT_FONT_PT)
    table.setFont(font)
    font.setWeight(QFont.Weight.DemiBold)
    table.horizontalHeader().setFont(font)
    table.verticalHeader().setFont(font)


def spreadsheet_numeric_font():
    return QFont(NUMERIC_FONT, CONTENT_FONT_PT)


def add_document_navigation(layout, area):
    """Keep native document navigation and expose page actions without scrollbars."""
    area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    controls = QHBoxLayout()
    previous = QPushButton("Previous Page")
    following = QPushButton("Next Page")
    controls.addWidget(previous)
    controls.addWidget(following)
    controls.addStretch()
    layout.addLayout(controls)
    position = area.verticalScrollBar()
    previous.clicked.connect(lambda: position.triggerAction(position.SliderAction.SliderPageStepSub))
    following.clicked.connect(lambda: position.triggerAction(position.SliderAction.SliderPageStepAdd))
    for key, action in (
        ("Ctrl+Home", position.SliderAction.SliderToMinimum),
        ("Ctrl+End", position.SliderAction.SliderToMaximum),
    ):
        shortcut = QShortcut(QKeySequence(key), area)
        shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        shortcut.activated.connect(lambda requested=action: position.triggerAction(requested))

    def update(*_):
        previous.setEnabled(position.value() > position.minimum())
        following.setEnabled(position.value() < position.maximum())

    position.rangeChanged.connect(update)
    position.valueChanged.connect(update)
    update()


class ReportPage(QSortFilterProxyModel):
    size = 100

    def __init__(self, source, parent):
        super().__init__(parent)
        self.page = 0
        self.setSourceModel(source)

    def filterAcceptsRow(self, row, parent):
        return self.page * self.size <= row < (self.page + 1) * self.size

    def sort(self, column, order):
        self.sourceModel().sort(column, order)
        self.invalidateFilter()

    def set_page(self, page):
        self.page = page
        self.invalidateFilter()

    def original_row(self, index):
        return self.sourceModel().mapToSource(self.mapToSource(index)).row()


class PagedTableView(QTableView):
    def __init__(self, proxy, layout, pinned_column, *, select_first=True):
        super().__init__()
        apply_spreadsheet_font(self)
        self.pinned_column = pinned_column
        self.select_first = select_first
        self.hidden_columns = set()
        self.pages = ReportPage(proxy, self)
        self.setModel(self.pages)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.verticalHeader().hide()
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        layout.addWidget(self, 1)
        controls = QHBoxLayout()
        layout.addLayout(controls)
        self.navigation = controls
        self.previous = QPushButton("Previous Rows")
        self.next = QPushButton("Next Rows")
        self.range_label = QLabel()
        self.columns = QPushButton()
        self.columns.setToolTip("Show the Next Set of Columns")
        for widget in (self.previous, self.next, self.range_label):
            controls.addWidget(widget)
        controls.addStretch()
        controls.addWidget(self.columns)
        self.column_page = 0
        self.widths = []
        self.previous.clicked.connect(lambda: self.set_page(self.pages.page - 1))
        self.next.clicked.connect(lambda: self.set_page(self.pages.page + 1))
        self.columns.clicked.connect(self.next_columns)
        self.fit_timer = QTimer(self)
        self.fit_timer.setSingleShot(True)
        self.fit_timer.timeout.connect(self.fit)
        proxy.modelReset.connect(self.remeasure)
        proxy.rowsInserted.connect(self.fit)
        proxy.rowsRemoved.connect(self.fit)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "fit_timer"):
            self.fit_timer.start(0)

    def remeasure(self):
        for column in range(self.pages.columnCount()):
            self.setColumnHidden(column, False)
        self.resizeColumnsToContents()
        header = self.horizontalHeader()
        self.widths = [
            max(header.fontMetrics().horizontalAdvance(str(self.pages.headerData(c, Qt.Orientation.Horizontal))) + 26,
                min(260, self.columnWidth(c)))
            for c in range(self.pages.columnCount())
        ]
        for column, width in enumerate(self.widths):
            self.setColumnWidth(column, width)
        self.fit()

    def set_page(self, page):
        self.pages.set_page(page)
        self.clearSelection()
        if self.select_first:
            self.setCurrentIndex(self.pages.index(0, self.pinned_column))
        self.scrollToTop()
        self.fit()

    def next_columns(self):
        self.column_page += 1
        self.fit()

    def fit(self, *_):
        total = self.pages.sourceModel().rowCount()
        first = self.pages.page * self.pages.size
        size = max(1, self.viewport().height() // self.verticalHeader().defaultSectionSize())
        page = min(first, max(0, total - 1)) // size
        if self.pages.size != size or self.pages.page != page:
            self.pages.size = size
            self.pages.set_page(page)
            self.scrollToTop()
        start = page * size
        self.previous.setEnabled(start > 0)
        self.next.setEnabled(start + size < total)
        self.range_label.setText(f"{start + 1:,}–{min(start + size, total):,} of {total:,}" if total else "0 Rows")
        if not self.widths:
            self.columns.hide()
            return
        groups = [[]]
        remaining = self.viewport().width() - self.widths[self.pinned_column]
        used = 0
        for column, width in enumerate(self.widths):
            if column == self.pinned_column or column in self.hidden_columns:
                continue
            if groups[-1] and used + width > remaining:
                groups.append([])
                used = 0
            groups[-1].append(column)
            used += width
        self.column_page %= len(groups)
        for column in range(len(self.widths)):
            self.setColumnHidden(column, column != self.pinned_column and column not in groups[self.column_page])
        self.columns.setVisible(len(groups) > 1)
        self.columns.setText(f"Columns {self.column_page + 1}/{len(groups)}  ›")


class InspectionRows(QAbstractTableModel):
    def __init__(self, columns, rows, parent=None, *, index_labels=(), precision=8, mode="General"):
        super().__init__(parent)
        self.columns = columns
        self.rows = rows
        self.index_labels = index_labels
        self.precision = precision
        self.mode = mode

    def rowCount(self, parent=None):
        return 0 if parent is not None and parent.isValid() else len(self.rows)

    def columnCount(self, parent=None):
        return 0 if parent is not None and parent.isValid() else len(self.columns)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self.columns[section]
            return self.index_labels[section] if self.index_labels else section + 1

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        value = self.rows[index.row()][index.column()]
        numeric = isinstance(value, (float, int))
        if role == Qt.ItemDataRole.DisplayRole:
            if isinstance(value, float):
                if value == 0:
                    return "0"
                if self.mode == "Scientific":
                    return f"{value:.{self.precision - 1}e}"
                return f"{value:.{self.precision}g}"
            return "—" if value is None else str(value)
        if role == Qt.ItemDataRole.UserRole:
            return value
        if role == Qt.ItemDataRole.ToolTipRole:
            return "Unavailable or undefined" if value is None else str(value)
        if role == Qt.ItemDataRole.TextAlignmentRole and numeric:
            return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        if role == Qt.ItemDataRole.FontRole and numeric:
            return spreadsheet_numeric_font()

    def replace(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()


def inspection_table(columns, rows=(), parent=None, *, widths=(), page_layout=None):
    if page_layout is None:
        table = QTableView(parent)
        apply_spreadsheet_font(table)
        table.setModel(InspectionRows(columns, rows, table))
    else:
        proxy = QSortFilterProxyModel(parent)
        proxy.setSourceModel(InspectionRows(columns, rows, proxy))
        table = PagedTableView(proxy, page_layout, 0)
        table.horizontalHeader().setTextElideMode(Qt.TextElideMode.ElideNone)
    table.setAlternatingRowColors(True)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
    table.verticalHeader().setDefaultSectionSize(27)
    table.verticalHeader().hide()
    for i, width in enumerate(widths):
        table.setColumnWidth(i, width)
    if page_layout is not None:
        table.remeasure()
    return table
