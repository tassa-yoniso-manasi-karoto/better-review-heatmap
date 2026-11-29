"""Hidden settings tab for the developer-only effort calibration.

Everything here acts at once on the calibration data folder: the tab has no
mapped widgets and stays out of OK/Cancel, so it never touches synced settings
or Anki's undo history.
"""

import traceback
from collections import Counter
from datetime import datetime
from statistics import median

from aqt.operations import QueryOp
from aqt.qt import (
    QApplication,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
    sip,
)
from aqt.utils import openFolder, showWarning, tooltip

from ..activity import ActivityReporter
from ..calibration import activate_model
from ..calibration.dataset import prompt_counts, read_dataset, revlog_sql
from ..calibration.phone import SHEET_WORDING, merge_phone, read_files
from ..calibration.recorder import active_recorder, start_recording, stop_recording
from ..calibration.report import (
    FIT_EFFORT_RATINGS,
    FIT_RATED_DAYS,
    GATE_EFFORT_RATINGS,
    GATE_RATED_DAYS,
    format_report,
    gate_text,
    latest_report,
    pretty_json,
    read_model,
    run_fit,
    write_model,
)
from ..calibration.store import Store, now_ms
from ..config import config


class CalibrationTab(QWidget):
    def __init__(self, mw, parent=None):
        super().__init__(parent)
        self._mw = mw
        self._phoneDiagnostics = None
        self._store = Store.for_profile(mw.pm.profileFolder())
        # With the report, this outgrows a small screen.
        content = QWidget()
        self._layout = QVBoxLayout(content)
        scroll = QScrollArea(self)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        self._setupRecordingSection()
        self._setupRatingsSection()
        self._setupFitSection()
        self._layout.addStretch(1)
        self._refreshRecordingSection()
        self._refreshFitSection()

    def _setupRecordingSection(self):
        group = QGroupBox("Recording", self)
        layout = QVBoxLayout(group)
        self.labRecording = QLabel(group)
        self.labRecording.setWordWrap(True)
        layout.addWidget(self.labRecording)
        buttons = QHBoxLayout()
        self.btnRecording = QPushButton(group)
        self.btnRecording.clicked.connect(self._onToggleRecording)
        buttons.addWidget(self.btnRecording)
        self.btnDataFolder = QPushButton("Open Data Folder", group)
        self.btnDataFolder.clicked.connect(self._onOpenDataFolder)
        buttons.addWidget(self.btnDataFolder)
        self.btnPhone = QPushButton("Check Phone", group)
        self.btnPhone.clicked.connect(self._onCheckPhone)
        buttons.addWidget(self.btnPhone)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        self.labPhoneDetails = QLabel(group)
        self.labPhoneDetails.setWordWrap(True)
        layout.addWidget(self.labPhoneDetails)
        self._layout.addWidget(group)

    def _setupRatingsSection(self):
        # Asked on other devices: this one only counts them.
        group = QGroupBox("Ratings", self)
        layout = QVBoxLayout(group)
        self.labRatings = QLabel(group)
        self.labRatings.setWordWrap(True)
        layout.addWidget(self.labRatings)
        self._layout.addWidget(group)

    def _setupFitSection(self):
        self._report = latest_report(self._store.folder)
        group = QGroupBox("Fit", self)
        layout = QVBoxLayout(group)
        self.labFit = QLabel(group)
        self.labFit.setWordWrap(True)
        layout.addWidget(self.labFit)
        buttons = QHBoxLayout()
        self.btnFit = QPushButton("Fit", group)
        self.btnFit.clicked.connect(self._onFit)
        buttons.addWidget(self.btnFit)
        self.btnUseFit = QPushButton("Use This Fit on This Profile", group)
        self.btnUseFit.clicked.connect(self._onUseFit)
        buttons.addWidget(self.btnUseFit)
        self.btnCopyWeights = QPushButton("Copy Weights as JSON", group)
        self.btnCopyWeights.clicked.connect(self._onCopyWeights)
        buttons.addWidget(self.btnCopyWeights)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        self.txtReport = QPlainTextEdit(group)
        self.txtReport.setReadOnly(True)
        self.txtReport.setMinimumHeight(120)
        layout.addWidget(self.txtReport)
        self._layout.addWidget(group, 1)

    def _refreshRecordingSection(self):
        recording = active_recorder() is not None
        since = self._store.load_state()["recording_since"]
        lines = [
            "Recording since " + _date(since) if recording else "Not recording",
            f"Answers logged: {self._store.count_events('ans')}",
            f"Errors: {self._store.error_count()}",
        ]
        phone = read_files(_media_dir(self._mw.col))
        diagnostics = self._phoneDiagnostics or (self._report or {}).get("phone", {})
        self.btnPhone.setEnabled(bool(phone.files))
        lines.append(f"Phone: {phone.files} files, "
                     f"{diagnostics.get('unresolved', 'not fitted')} unresolved keys, "
                     f"{diagnostics.get('ambiguous', 'not fitted')} ambiguous keys")
        self.labRecording.setText("\n".join(lines))
        self.btnRecording.setText("Stop Recording" if recording else "Start Recording")
        counts = prompt_counts([
            *self._store.read_events("prompt"),
            *(dict(event, skipped=event.get("skipped", [])) for event in phone.events
              if event["t"] == "prompt" and isinstance(event.get("answers"), dict)),
        ])
        skip_rate = counts["skipped"] / counts["prompts"] if counts["prompts"] else 0
        lines = [
            f"Effort ratings: {counts['effort']}, {FIT_EFFORT_RATINGS} to fit, "
            f"{GATE_EFFORT_RATINGS} for the gate",
            f"Rated days: {counts['amount']}, {FIT_RATED_DAYS} to fit, "
            f"{GATE_RATED_DAYS} for the gate",
            f"Rated sittings: {counts['work']}",
            f"Days with a pair: {counts['pair']}",
            f"Skip rate: {skip_rate:.0%}",
        ]
        if counts["earlier"]:
            lines.append(f"Ratings in earlier wordings, kept and not fitted: {counts['earlier']}")
        self.labRatings.setText("\n".join(lines))
        self.btnFit.setEnabled(
            counts["effort"] >= FIT_EFFORT_RATINGS and counts["amount"] >= FIT_RATED_DAYS
        )

    def _refreshFitSection(self):
        report = self._report
        local = read_model(self._store.folder)
        gate = gate_text(report["gate"]) if report else (
            f"No fit yet: it needs {FIT_EFFORT_RATINGS} effort ratings "
            f"and {FIT_RATED_DAYS} rated days."
        )
        weights = f"fit version {local['version']}" if local else "the shipped weights"
        self.labFit.setText(f"{gate}\nIn use on this profile: {weights}")
        self.txtReport.setPlainText(format_report(report) if report else "")
        # A report can come before there is anything to score with.
        self.btnUseFit.setEnabled(bool(report and report["local_model"]))
        self.btnCopyWeights.setEnabled(bool(report and report["model"]))

    def _onCheckPhone(self):
        offset = ActivityReporter(self._mw.col, config)._offset

        def check(col):
            files = read_files(_media_dir(col))
            index = _phone_index(col, {e["card"] for e in files.events if "card" in e})
            data = merge_phone(files, col.db.all(revlog_sql(offset)), index)
            logged = read_dataset(data.events, data.rows).logged
            names = _template_names(col)
            lines = [f"Phone answers matched: {len(logged)}"]
            for template in sorted({a.template for a in logged if a.template}):
                timed = [a for a in logged if a.template == template and a.front_ms is not None]
                if timed:
                    front = median(a.front_ms for a in timed) / 1000
                    back = median(a.back_ms for a in timed) / 1000
                    lines.append(f"{names.get(template, str(template))}: "
                                 f"{front:.1f} s front, {back:.1f} s back (medians)")
            lines += _sheet_lines(data)
            return data.diagnostics, "\n".join(lines)

        def done(result):
            if sip.isdeleted(self):
                return
            self._phoneDiagnostics, details = result
            self.labPhoneDetails.setText(details)
            self._refreshRecordingSection()

        QueryOp(parent=self, op=check, success=done).failure(
            self._onFitFailed
        ).with_progress("Checking phone recordings").run_in_background()

    def _onToggleRecording(self):
        if active_recorder():
            self._store.update_state(recording=False)
            stop_recording()
        else:
            since = self._store.load_state()["recording_since"]
            self._store.update_state(
                recording=True,
                recording_since=since or now_ms(),
            )
            start_recording(self._mw, self._store)
        self._refreshRecordingSection()

    def _onOpenDataFolder(self):
        self._store.folder.mkdir(parents=True, exist_ok=True)
        openFolder(str(self._store.folder))

    def _onFit(self):
        mw = self._mw
        conf = config["synced"]
        offset = ActivityReporter(mw.col, config)._offset

        def progress(label):
            mw.taskman.run_on_main(lambda: mw.progress.update(label=label))

        def fit(col):
            # The recall gaps the calendar scores with, so the fit trains on them too.
            recall = ActivityReporter(col, config)._recall_index()
            rows = col.db.all(revlog_sql(offset))
            phone = read_files(_media_dir(col))
            index = _phone_index(col, {event["card"] for event in phone.events if "card" in event})
            return run_fit(self._store, rows, conf, _template_names(col), progress,
                           _media_dir(col), index, recall, _card_templates(col))

        QueryOp(parent=self, op=fit, success=self._onFitDone).failure(
            self._onFitFailed
        ).with_progress("Reading the revlog").run_in_background()

    def _onFitDone(self, report):
        # The progress window only blocks this dialog once it shows up.
        if sip.isdeleted(self):
            return
        self._report = report
        self._refreshRecordingSection()
        self._refreshFitSection()

    def _onFitFailed(self, error):
        self._store.log_error("fit", "".join(traceback.format_exception(error)))
        if sip.isdeleted(self):
            return
        self._refreshRecordingSection()
        showWarning(f"The fit failed: {error}", parent=self)

    def _onUseFit(self):
        # With this profile's note-type offsets, unlike Copy Weights below.
        model = self._report["local_model"]
        write_model(self._store.folder, model)
        activate_model(self._mw, model)
        self._refreshFitSection()
        tooltip("Calibrated effort is in the measures next time settings open.", parent=self)

    def _onCopyWeights(self):
        QApplication.clipboard().setText(pretty_json(self._report["model"]))
        tooltip("Weights copied", parent=self)


def _template_names(col) -> dict:
    return {
        (notetype["id"], card_ord): f"{notetype['name']} / {template['name']}"
        for notetype in col.models.all()
        for card_ord, template in enumerate(notetype["tmpls"])
    }


def _card_templates(col) -> dict:
    """(mid, ord) of each card as recordings name it, "Note type/Template"."""
    return {
        f"{notetype['name']}/{template['name']}": (notetype["id"], card_ord)
        for notetype in col.models.all()
        for card_ord, template in enumerate(notetype["tmpls"])
    }


def _date(epoch_ms: int) -> str:
    return datetime.fromtimestamp(epoch_ms / 1000).strftime("%Y-%m-%d")


def _sheet_lines(data) -> list:
    """Questions asked once a card was answered: how many came up, and how."""
    sheets = [
        event for event in data.events
        if event["t"] == "prompt" and event["kind"] == "answer"
        and event.get("wording_v", 0) >= SHEET_WORDING
    ]
    unshown = data.diagnostics.get("unshown", 0)
    complaints = [event for event in data.events if event["t"] == "complaint"]
    missed = data.diagnostics.get("missed", 0)
    if not sheets and not unshown and not complaints and not missed:
        return []
    rated = sum("effort" in event["answers"] for event in sheets)
    lines = [f"Cards asked about: {len(sheets)} shown, {rated} rated on effort, "
             f"{unshown} never shown"]
    # "leave" is the normal way; the others cover a card left before its plan came.
    paths = Counter(str(event.get("via")) for event in sheets)
    if paths:
        lines.append("Shown by: " + ", ".join(
            f"{path} {count}" for path, count in paths.most_common()
        ))
    revised = sum(event.get("revised") is True for event in sheets)
    if revised:
        withdrawn = sum(event.get("withdrawn") is True for event in sheets)
        lines.append(f"Answers changed afterwards: {revised}, {withdrawn} of them withdrawn")
    credited = sum(event.get("timer_credit_ms") is not None for event in sheets)
    if credited:
        lines.append(f"Sheet time already off the clock: {credited} of {len(sheets)} sheets")
    gap, under = data.diagnostics.get("credit_gap_ms"), data.diagnostics.get("credit_answers", 0)
    if gap is not None:
        # Near 0 when the credit works; about a sheet's length when it doesn't.
        lines.append(f"Answers under them: recorded time is {gap / 1000:+.1f} s from first "
                     f"sight to answer without the sheet (median of {under})")
    # From wording 12: cards that should not have been shown then, by the complaint button.
    if complaints:
        withdrawn = sum(event["withdrawn"] for event in complaints)
        reasons = Counter(event["reason"] for event in complaints
                          if event["reason"] and not event["withdrawn"])
        lines.append(f"Complaints about a card shown then: {len(complaints) - withdrawn}"
                     + (f", {withdrawn} taken back" if withdrawn else "")
                     + "".join(f", {reason} {count}" for reason, count in reasons.most_common()))
    # From wording 13: questions always asked that may have been lost, the answer unread.
    if missed:
        lines.append(f"Questions always asked that may have been lost: {missed}, "
                     "what became of the card could not be read")
    # From wording 13: sheets the owner asked for on the card.
    requested = sum(event.get("requested") is True for event in sheets)
    if requested:
        lines.append(f"Sheets asked for on the card: {requested}")
    return lines


def _phone_index(col, cards):
    index = {}
    for model in col.models.all():
        for ordinal, template in enumerate(model["tmpls"]):
            name = f"{model['name']}/{template['name']}"
            if name not in cards:
                continue
            keys = index.setdefault(name, {})
            rows = col.db.all("""\
SELECT cards.id, notes.id,
CASE WHEN instr(notes.flds, char(31)) = 0 THEN notes.flds
ELSE substr(notes.flds, 1, instr(notes.flds, char(31)) - 1) END
FROM cards JOIN notes ON notes.id = cards.nid
WHERE notes.mid = ? AND cards.ord = ?""", model["id"], ordinal)
            for cid, nid, first in rows:
                for key in {str(nid), first}:
                    keys.setdefault(key, set()).add(cid)
    return index


def _media_dir(col):
    media = getattr(col, "media", None)
    return media.dir() if media else None
