from __future__ import annotations

import html
from typing import Callable

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from openchem.domain.quantum_dispatch import calc_type_of
from openchem.domain.result_envelope import outcome_envelope
from openchem.domain.run_lifecycle import CANCELLED_BEFORE_START, RunOutcome, RunState
from openchem.domain.score_proposal import ProposalOutcome, ProposalState
from openchem.domain.synthesis_route import RouteStatus
from openchem.events.events import SynthesisRouteReady
from openchem.services.synthesis_planning_service import RequestOutcome
from openchem.plugins.async_task import run_async
from openchem.plugins.context import PluginContext

from .bridge import BridgeEvent, ToolBridge, bounded_json
from .calculation_tools import CALCULATION_HANDLERS, CALCULATION_TOOLS
from .context_builder import MoleculeContextCache
from .providers import AIMessage, AIProvider, AIProviderError, AIRequest, AIResponse, ToolCall
from .reply_check import check_reply
from .synthesis_tools import (
    GATE_DECLINED,
    REQUEST_NAME,
    SYNTHESIS_HANDLERS,
    SYNTHESIS_TOOLS,
    SynthesisBridge,
    begin_synthesis_turn,
    card_key,
    card_lines,
)
from .tools import AVAILABLE_TOOLS, TOOL_REGISTRY, validate_arguments

# A runaway model that keeps requesting tools forever must not hang the
# chat indefinitely -- bounds the request/tool-result loop in
# AIAssistantPanel._run_completion.
MAX_TOOL_ITERATIONS = 5

_MODEL_PRESETS: dict[str, list[str]] = {
    # Current Claude model ids, not the stale "claude-sonnet-4-5" that used
    # to be AnthropicProvider's only option here -- still editable, so a
    # future/renamed model can always be typed in directly.
    "anthropic": ["claude-sonnet-5", "claude-opus-5", "claude-fable-5", "claude-haiku-4-5-20251001"],
    "openai": ["gpt-4o-mini", "gpt-4o"],
    "ollama": ["llama3.1", "qwen2.5:14b", "qwen2.5-coder:14b", "mistral", "phi3"],
    # Blank means "let the claude CLI use its own configured default" --
    # ClaudeCLIProvider.default_model is "" for exactly this reason.
    "claude_cli": ["", "sonnet", "opus", "fable", "haiku"],
    # The default is cursor-grok-4.6-low. Blank means "whatever cursor-agent is configured to use", which is the person's own Cursor setting and can be a model that uses far more of the plan (a Grok 4.7 or Opus tier): one question is
    # several calls. These are the cheaper tiers, as `cursor-agent --list-models` prints them (2026-12-02; both composer-2.5 and cursor-grok-4.6-low were accepted by `--model`); the list depends
    # on the account, so type any other. The expensive tiers are left out of the list on purpose, and can still be typed.
    "cursor_cli": ["", "composer-2.5", "cursor-grok-4.6-low", "cursor-grok-4.6-medium", "auto"],
}

#: How long after a reply the panel reads which approval cards are showing (`reply_check`): a card is built from queued events and can arrive just after the reply does.
REPLY_CHECK_DELAY_MS = 400

#: What the Configure dialog says under the CLI path of each provider that runs through a local command-line login.
_CLI_NOTES = {
    "claude_cli": (
        "Uses your local Claude Code CLI login -- run 'claude' once in a "
        "terminal to sign in with your claude.ai subscription (Pro/Max), no "
        "separate Anthropic API key or billing needed. Leave the path blank "
        "to auto-detect 'claude' on PATH."
    ),
    "cursor_cli": (
        "Uses your local Cursor CLI login -- run 'cursor-agent login' once in a terminal; no API key needed, "
        "and calls count against your Cursor plan, several per question. Leave the path blank to auto-detect 'cursor-agent' on PATH. "
        "The default is cursor-grok-4.6-low (measured reliable); a blank model uses whatever Cursor itself is set to, which can be a heavy tier (a Grok 4.7 or Opus class model). composer-2.5 is cheaper still but sometimes ends a turn without making the call. "
        "Cursor's agent cannot have its own tools switched off, so each call runs in a throwaway folder in "
        "read-only mode with every file, shell and web permission denied."
    ),
}

SYSTEM_PROMPT_PREFIX = (
    "You are a chemistry assistant embedded in OpenChem Studio, a molecular editor. Explain results, suggest "
    "workflows, and generate SMARTS queries or Python snippets as plain text for the user to review and apply "
    "themselves. Reply in the language the user writes in (English if they write English).\n\n"
    "When tools are offered, they read this application's own results and run its calculators. Use them instead of "
    "answering from memory whenever a question is about a number, a property or a method for the selected molecule: "
    "find_calculators and describe_calculator say what exists, what each needs and whether you may run it; "
    "list_goals says which calculators the application itself pairs with a common question (identity, charge, "
    "solubility, shape ...) and why, and is editorial rather than a validated protocol; "
    "read_results returns what has already been computed; read_quantum_runs lists the ORCA jobs a person has run, including ones that failed or were cancelled "
    "(you cannot stop or approve one; you can ask for a new one with run_calculator, which leaves a card that starts ORCA only if the person approves it); read_scores returns the user's own score formulas worked out for "
    "this molecule (formulas a person wrote, not predictions); list_score_outputs and propose_score let you suggest a new one, which exists only if the person approves a card "
    "that you cannot approve for them; run_calculator runs one. plan_synthesis asks the user to let an external program search for synthesis routes to the selected molecule "
    "(you cannot start it, and the application's regulatory check can decline it), and read_synthesis_plan reads the plan that is stored: a route is a hypothesis, the program gives "
    "no conditions, reagents or yields, and you must not supply any. A run you request is recorded in "
    "the user's project and appears in their Results like one they ran themselves, so run only what the question "
    "needs. Some calculators need the user to approve a preview first: tell them it is waiting for their approval, "
    "do not ask again, and never imply you approved or started it.\n\n"
    "Rules for numbers: state a value only if a tool result contains it, with its units and method. If a result is "
    "'historical' or 'unverifiable' it does not describe the molecule as it is now, and if a calculator was refused "
    "or has not run, say exactly that and quote the application's reason; never present a missing result as zero or "
    "fill it in from memory. Results are for the molecule that was selected when the user sent their message; you "
    "cannot name another. Here is the currently selected molecule:\n\n"
)

#: What the ledger says about a run in each state, in the user's terms.
_STATE_LABELS = {
    "previewed": "waiting for your approval",
    "running": "running",
    "completed": "completed",
    "refused": "the calculator declined",
    "failed": "failed",
    "cancelled": "cancelled; nothing was started",
    "invalidated": "withdrawn",
    "rejected": "not started",
    "timed_out": "still running",
}


#: What the ledger says about an ORCA job a person approved for the assistant, by how it ended. A cancelled one was already running, unlike a cancelled preview.
_QUANTUM_LABELS = {
    "running": "running in the Quantum Chemistry panel",
    "completed": "ORCA finished it",
    "refused": "not started: the panel's rules declined it",
    "failed": "failed",
    "cancelled": "cancelled while running",
}


#: What the ledger says about a proposed score once it is decided, in the user's terms.
_SCORE_LABELS = {
    ProposalState.SAVED: "saved after you approved it",
    ProposalState.CANCELLED: "cancelled; nothing was saved",
    ProposalState.VOID: "not saved: the project changed",
    ProposalState.FAILED: "approved but could not be saved",
}


#: What the ledger says about a synthesis plan the assistant asked for, by how it ended.
_PLAN_LABELS = {
    RouteStatus.FOUND: "routes found",
    RouteStatus.NO_ROUTE: "no route found within the search limits",
    RouteStatus.REFUSED: "not planned: the regulatory check did not allow it",
    RouteStatus.UNSCREENED: "not planned: the regulatory check could not be completed",
    RouteStatus.FAILED: "the search failed",
    RouteStatus.UNAVAILABLE: "the planner is not available",
    RouteStatus.CANCELLED: "cancelled",
}


class _ChunkSignal(QObject):
    """A minimal QObject just to hold a Signal -- `provider.stream()` runs
    on a worker thread (via `run_async`), and emitting a Qt signal from
    there is this codebase's already-established cross-thread-safe
    pattern (same reasoning `EventBus.publish` relies on: a signal emit
    queues onto the thread that connected to it, the GUI thread here).
    A plain callback into a QWidget method from a worker thread would not
    be thread-safe the same way.
    """

    chunk_received = Signal(str)


class _BridgeSignal(QObject):
    """Carries a `BridgeEvent` from the provider's worker thread to the GUI thread, for the same
    reason `_ChunkSignal` exists: a tool runs on the worker and must never touch a widget."""

    event = Signal(object)


class _PreviewCard(QFrame):
    """One request that needs the user's decision. Approve and Cancel are the ONLY way it ever starts.

    The card is drawn from the preview the application prepared, never from anything the model wrote, so
    what the user approves is what the application would run.
    """

    approve_clicked = Signal(str)
    cancel_clicked = Signal(str)

    def __init__(self, preparation: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.run_id: str = str(preparation.get("run_id", ""))
        self.setObjectName("AIPreviewCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        title = QLabel("<b>Approve this calculation?</b>", self)
        body = QLabel("\n".join(preparation.get("preview", [])), self)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.approve_button = QPushButton("Approve", self)
        self.approve_button.setObjectName("AIPreviewApprove")
        self.cancel_button = QPushButton("Cancel", self)
        self.cancel_button.setObjectName("AIPreviewCancel")
        self.approve_button.clicked.connect(self._on_approve)
        self.cancel_button.clicked.connect(self._on_cancel)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.approve_button)
        buttons.addWidget(self.cancel_button)
        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(body)
        layout.addLayout(buttons)

    def _on_approve(self, _checked: bool = False) -> None:
        self.approve_clicked.emit(self.run_id)

    def _on_cancel(self, _checked: bool = False) -> None:
        self.cancel_clicked.emit(self.run_id)


class _RunningCard(QFrame):
    """An ORCA job a person approved and that is running now. Stop is the only control: it asks the Quantum Chemistry panel to cancel the job, as that panel's Cancel button does.

    It replaces the preview card at Approve and goes when the run ends, whichever way. It starts nothing and a model has no call that presses it.
    """

    stop_clicked = Signal(str)

    def __init__(self, run_id: str, description: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.run_id = run_id
        self.setObjectName("AIRunningCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.body = QLabel(f"Running in the Quantum Chemistry panel: {description}", self)
        self.body.setObjectName("AIRunningCardBody")
        self.body.setTextFormat(Qt.TextFormat.PlainText)
        self.body.setWordWrap(True)
        self.stop_button = QPushButton("Stop job", self)
        self.stop_button.setObjectName("AIRunningStop")
        self.stop_button.clicked.connect(self._on_stop)
        layout = QHBoxLayout(self)
        layout.addWidget(self.body, 1)
        layout.addWidget(self.stop_button)

    def _on_stop(self, _checked: bool = False) -> None:
        self.stop_button.setEnabled(False)
        self.stop_button.setText("Stopping...")
        self.stop_clicked.emit(self.run_id)

    def stop_refused(self) -> None:
        """The job could not be stopped from here (it had already ended, or the panel could not): the button comes back and the card says so."""
        self.stop_button.setEnabled(True)
        self.stop_button.setText("Stop job")
        self.body.setText(self.body.text() + "\nIt could not be stopped from here; use the panel's Cancel button.")


class _ScoreCard(QFrame):
    """A score the assistant proposed. Approve and Cancel are the ONLY way it is ever saved, and a model has no call that presses either.

    The card is drawn from the DEFINITION the application checked (`score_proposal.card_of`), as plain text: a label, a formula or a note a model wrote is shown as written and never read as
    markup. What the person approves is exactly what is stored.
    """

    approve_clicked = Signal(str)
    cancel_clicked = Signal(str)

    def __init__(self, card: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.proposal_id: str = str(card.get("proposal_id", ""))
        self.setObjectName("AIScoreCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        title = QLabel("Save this score?", self)
        font = title.font()
        font.setBold(True)
        title.setFont(font)
        title.setTextFormat(Qt.TextFormat.PlainText)
        lines = [str(card.get("label", "")), f"Formula: {card.get('formula', '')}"]
        lines.extend(f"  {line}" for line in card.get("inputs", []))
        lines.extend(f"  {line}" for line in card.get("constants", []))
        lines.append(f"Declared unit: {card.get('declared_unit', '')}")
        lines.append(str(card.get("preview", "")))
        if card.get("note"):
            lines.append(f"Note: {card['note']}")
        lines.append(f"Proposed by the assistant. Nothing is saved unless you approve; it will be saved with the owner \"{card.get('owner', '')}\".")
        self.body = QLabel("\n".join(lines), self)
        self.body.setObjectName("AIScoreCardBody")
        self.body.setTextFormat(Qt.TextFormat.PlainText)
        self.body.setWordWrap(True)
        self.body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.approve_button = QPushButton("Approve", self)
        self.approve_button.setObjectName("AIScoreApprove")
        self.cancel_button = QPushButton("Cancel", self)
        self.cancel_button.setObjectName("AIScoreCancel")
        self.approve_button.clicked.connect(self._on_approve)
        self.cancel_button.clicked.connect(self._on_cancel)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.approve_button)
        buttons.addWidget(self.cancel_button)
        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(self.body)
        layout.addLayout(buttons)

    def _on_approve(self, _checked: bool = False) -> None:
        self.approve_clicked.emit(self.proposal_id)

    def _on_cancel(self, _checked: bool = False) -> None:
        self.cancel_clicked.emit(self.proposal_id)


class _SynthesisCard(QFrame):
    """A search for synthesis routes the assistant asked for. Approve and Cancel are the ONLY way it ever starts, and a model has no call that presses either.

    The card is drawn from the application's own record (`synthesis_tools.card_lines`): the molecule, its structure and the planner's choices, as plain text. The model supplies none of it.
    """

    approve_clicked = Signal(str)
    cancel_clicked = Signal(str)

    def __init__(self, key: str, card: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.key = key
        self.card = dict(card)
        self.setObjectName("AISynthesisCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        title = QLabel("Search for synthesis routes?", self)
        font = title.font()
        font.setBold(True)
        title.setFont(font)
        title.setTextFormat(Qt.TextFormat.PlainText)
        self.body = QLabel("\n".join(card_lines(card)), self)
        self.body.setObjectName("AISynthesisCardBody")
        self.body.setTextFormat(Qt.TextFormat.PlainText)
        self.body.setWordWrap(True)
        self.body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.approve_button = QPushButton("Approve", self)
        self.approve_button.setObjectName("AISynthesisApprove")
        self.cancel_button = QPushButton("Cancel", self)
        self.cancel_button.setObjectName("AISynthesisCancel")
        self.approve_button.clicked.connect(self._on_approve)
        self.cancel_button.clicked.connect(self._on_cancel)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.approve_button)
        buttons.addWidget(self.cancel_button)
        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(self.body)
        layout.addLayout(buttons)

    def _on_approve(self, _checked: bool = False) -> None:
        self.approve_clicked.emit(self.key)

    def _on_cancel(self, _checked: bool = False) -> None:
        self.cancel_clicked.emit(self.key)


class _ServiceCard(QFrame):
    """What a job that runs from its own panel (ORCA, Vina) would take, and whether this machine is ready.

    There is NO Approve here, because there is nothing to approve: the assistant cannot start these, so the
    card offers the one thing that can help, opening the panel that owns the job.
    """

    open_clicked = Signal(str)
    dismiss_clicked = Signal(str)

    def __init__(self, key: str, preview: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.key = key
        self.panel_id: str = str(preview.get("panel_id", ""))
        self.setObjectName("AIServicePreviewCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        lines = [line for line in preview.get("summary", []) if line]
        for requirement in preview.get("requirements", []):
            mark = "ready" if requirement.get("ok") else "missing"
            fix = f" ({requirement['how_to_fix']})" if requirement.get("how_to_fix") else ""
            lines.append(f"[{mark}] {requirement.get('what', '')}{fix}")
        title = QLabel(f"<b>{html.escape(str(preview.get('name', 'Calculation')))}</b>: run it from the "
                       f"{html.escape(str(preview.get('run_it_from', 'its own panel')))}", self)
        title.setWordWrap(True)
        body = QLabel("\n".join(lines), self)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.open_button = QPushButton(f"Open {preview.get('run_it_from', 'panel')}", self)
        self.open_button.setObjectName("AIServiceOpen")
        self.dismiss_button = QPushButton("Dismiss", self)
        self.dismiss_button.setObjectName("AIServiceDismiss")
        self.open_button.clicked.connect(self._on_open)
        self.dismiss_button.clicked.connect(self._on_dismiss)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.open_button)
        buttons.addWidget(self.dismiss_button)
        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(body)
        layout.addLayout(buttons)

    def _on_open(self, _checked: bool = False) -> None:
        self.open_clicked.emit(self.panel_id)

    def _on_dismiss(self, _checked: bool = False) -> None:
        self.dismiss_clicked.emit(self.key)


class _ProviderSettingsDialog(QDialog):
    """API-key providers (Anthropic/OpenAI/Ollama) and ClaudeCLIProvider
    need genuinely different configuration -- the latter authenticates via
    a locally-logged-in `claude` CLI session, so an "API key" field would
    be actively misleading. `provider.requires_api_key` decides which of
    the two this dialog shows.
    """

    def __init__(
        self, context: PluginContext, provider_id: str, provider: AIProvider, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Configure {provider_id}")
        self._context = context
        self._provider_id = provider_id
        self._requires_api_key = provider.requires_api_key

        form = QFormLayout()
        note: QLabel | None = None

        if self._requires_api_key:
            self._api_key_edit = QLineEdit(self)
            self._api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self._api_key_edit.setText(context.secrets.get(f"{provider_id}_api_key") or "")
            form.addRow("API key:", self._api_key_edit)
        else:
            self._cli_path_edit = QLineEdit(self)
            self._cli_path_edit.setText(context.settings.get(f"{provider_id}_cli_path", ""))
            browse_button = QPushButton("Browse...", self)
            browse_button.clicked.connect(self._on_browse_clicked)
            path_row = QHBoxLayout()
            path_row.addWidget(self._cli_path_edit)
            path_row.addWidget(browse_button)
            form.addRow("CLI path (optional):", path_row)
            note = QLabel(_CLI_NOTES.get(provider_id, _CLI_NOTES["claude_cli"]), self)
            note.setWordWrap(True)

        self._model_combo = QComboBox(self)
        self._model_combo.setEditable(True)
        self._model_combo.addItems(_MODEL_PRESETS.get(provider_id, []))
        self._model_combo.setCurrentText(context.settings.get(f"{provider_id}_model", provider.default_model))
        form.addRow("Model:", self._model_combo)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        if note is not None:
            layout.addWidget(note)
        layout.addWidget(buttons)

    def _on_browse_clicked(self) -> None:
        path_str, _ = QFileDialog.getOpenFileName(self, "Select cursor-agent executable" if self._provider_id == "cursor_cli" else "Select claude executable")
        if path_str:
            self._cli_path_edit.setText(path_str)

    def accept(self) -> None:
        if self._requires_api_key:
            self._context.secrets.set(f"{self._provider_id}_api_key", self._api_key_edit.text())
        else:
            self._context.settings.set(f"{self._provider_id}_cli_path", self._cli_path_edit.text())
        self._context.settings.set(f"{self._provider_id}_model", self._model_combo.currentText())
        super().accept()


class AIAssistantPanel(QWidget):
    """Chat UI for the AI assistant."""

    def __init__(
        self,
        context: PluginContext,
        providers: dict[str, AIProvider],
        cache: MoleculeContextCache,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._context = context
        self._providers = providers
        self._cache = cache
        self._history: list[AIMessage] = []
        #: Everything the model was shown that is not its own words, kept for `reply_check`: every tool result of this conversation (the loop's messages are not kept in `_history`, so a number read
        #: in one turn and repeated in the next would otherwise look invented), and the system prompt of the send in flight. Appended from the worker thread, read on the GUI thread.
        self._shown_tool_results: list[str] = []
        self._shown_system_context = ""
        self._shown_calculation_tools = False
        #: How many approved runs have ended in this conversation, for `reply_check`'s "a job has finished" rule (with the tool results, it says whether anything has come back at all).
        self._runs_ended = 0
        #: The kinds of finding `reply_check` has made, in order (what the panel said under a reply), for tests and the drive.
        self.reply_findings: list[str] = []
        self._stream_active = False
        # Keeps the current send's chunk-signal QObject alive for the
        # worker thread's lifetime -- same reasoning `async_task.py`'s
        # `_IN_FLIGHT_TASKS` documents for its own PluginAsyncTask.
        self._current_stream_signal: _ChunkSignal | None = None
        # Tool events cross from the worker thread through this; see `_BridgeSignal`.
        self._bridge_signal = _BridgeSignal()
        self._bridge_signal.event.connect(self._on_bridge_event)
        #: run id -> (calculator, molecule), so the ledger can name a run when its end is announced.
        self._runs: dict[str, tuple[str, str]] = {}
        #: previews waiting on the user. Only a run that WAS a preview is told to the model afterwards.
        self._awaiting: set[str] = set()
        #: what happened to a preview since the last message, held to go with the next one.
        self._notes: list[str] = []
        #: proposal id -> the card on screen for a score the assistant proposed.
        self._score_cards: dict[str, _ScoreCard] = {}
        #: card key -> the card on screen for a synthesis search the assistant asked for.
        self._synthesis_cards: dict[str, _SynthesisCard] = {}
        #: molecule uuid -> its name, for each search the user approved and that has not ended: only these are told to the model afterwards.
        self._synthesis_awaiting: dict[str, str] = {}
        self._cards: dict[str, _PreviewCard] = {}
        #: run id -> the card with a Stop button for an ORCA job a person approved and that has not ended.
        self._running_cards: dict[str, _RunningCard] = {}
        self._service_cards: dict[str, _ServiceCard] = {}
        self._service_count = 0
        self._ledger_rows: dict[str, QListWidgetItem] = {}
        self._refusal_count = 0

        self._provider_combo = QComboBox(self)
        self._provider_combo.addItems(list(providers.keys()))
        last_provider = context.settings.get("last_provider", "anthropic")
        if last_provider in providers:
            self._provider_combo.setCurrentText(last_provider)
        self._provider_combo.currentTextChanged.connect(
            lambda value: context.settings.set("last_provider", value)
        )
        self._provider_combo.currentTextChanged.connect(lambda _value: self._refresh_setup_hint())
        self._provider_combo.currentTextChanged.connect(lambda _value: self._refresh_privacy())

        self._configure_button = QPushButton("Configure...", self)
        self._configure_button.clicked.connect(self._on_configure_clicked)

        # Says what to do when the chosen provider cannot answer yet. Without
        # it a first open was a blank chat above a provider box defaulting to
        # one with no key, and the first sign anything was missing was an
        # error after Send. Hidden whenever there is nothing to say.
        self._setup_hint = QLabel(self)
        self._setup_hint.setWordWrap(True)
        self._setup_hint.setVisible(False)

        self._transcript = QTextEdit(self)
        self._transcript.setReadOnly(True)

        self._input = QPlainTextEdit(self)
        self._input.setPlaceholderText("Ask about the selected molecule...")
        self._input.setMaximumHeight(80)

        self._send_button = QPushButton("Send", self)
        self._send_button.clicked.connect(self._on_send_clicked)

        # What leaves this machine. Tool results are part of the conversation, so with a remote provider
        # the calculator results the assistant reads go to it; the person is told which case this is.
        self._privacy = QLabel(self)
        self._privacy.setWordWrap(True)
        self._privacy.setObjectName("AIPrivacyNote")

        # Previews waiting for a decision, and a ledger of everything the assistant asked for. Both stay
        # hidden until there is something to show.
        self._cards_host = QWidget(self)
        self._cards_layout = QVBoxLayout(self._cards_host)
        self._cards_layout.setContentsMargins(0, 0, 0, 0)
        self._cards_host.setVisible(False)
        self._ledger_label = QLabel("Calculations the assistant has asked for", self)
        self._ledger = QListWidget(self)
        self._ledger.setObjectName("AICalculationLedger")
        # A refusal's reason is the part worth reading and it is long: wrap it. A row that scrolls sideways
        # was measured in the real window (the first row read "... conformer_policy must be or", cut at the
        # panel's edge, with a scroll bar to find the rest).
        self._ledger.setWordWrap(True)
        self._ledger.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._ledger.setTextElideMode(Qt.TextElideMode.ElideNone)
        self._ledger.setMaximumHeight(160)
        self._ledger_label.setVisible(False)
        self._ledger.setVisible(False)

        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("Provider:"))
        top_bar.addWidget(self._provider_combo)
        top_bar.addWidget(self._configure_button)
        top_bar.addStretch()

        input_bar = QHBoxLayout()
        input_bar.addWidget(self._input)
        input_bar.addWidget(self._send_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top_bar)
        layout.addWidget(self._setup_hint)
        layout.addWidget(self._transcript)
        layout.addWidget(self._cards_host)
        layout.addWidget(self._ledger_label)
        layout.addWidget(self._ledger)
        layout.addLayout(input_bar)
        layout.addWidget(self._privacy)
        self._refresh_setup_hint()
        self._refresh_privacy()
        context.calculation_approvals.on_finished(self._on_run_finished)
        context.calculation_approvals.on_score_finished(self._on_score_finished)
        context.events.subscribe(SynthesisRouteReady, self._on_synthesis_ready)

    def prefill_and_focus(self, text: str) -> None:
        self._input.setPlainText(text)
        self._input.setFocus()

    def focus_input(self) -> None:
        """Put the cursor in the question box without changing what is in it."""
        self._input.setFocus()

    def setup_hint(self) -> str:
        """What the person has to do before the chosen provider can answer, or "".

        Only claims what can be known without a network call: an API-key
        provider with no stored key. A provider reached through a local CLI
        or server cannot be checked here, so it says nothing rather than
        guess, and an unreachable one still surfaces as an error on Send.
        """
        provider_id = self._provider_combo.currentText()
        provider = self._providers.get(provider_id)
        if provider is None or not provider.requires_api_key:
            return ""
        if getattr(provider, "_base_url", None):
            return ""  # a local OpenAI-compatible server (Ollama) takes no key
        try:
            has_key = bool(self._context.secrets.get(f"{provider_id}_api_key"))
        except Exception:  # noqa: BLE001 - no usable keychain is a reason to ask, not to crash
            has_key = False
        if has_key:
            return ""
        return (
            f"No API key is set for {provider_id}. Click Configure... to add one, "
            f"or choose claude_cli to use your claude.ai login instead."
        )

    def _refresh_setup_hint(self) -> None:
        hint = self.setup_hint()
        self._setup_hint.setText(hint)
        self._setup_hint.setVisible(bool(hint))

    def _on_configure_clicked(self) -> None:
        provider_id = self._provider_combo.currentText()
        provider = self._providers[provider_id]
        dialog = _ProviderSettingsDialog(self._context, provider_id, provider, self)
        dialog.exec()
        self._refresh_setup_hint()

    def _on_send_clicked(self) -> None:
        text = self._input.toPlainText().strip()
        if not text:
            return
        self._input.clear()
        self._append_transcript("You", text)
        # What happened to a preview since the last message goes ahead of this one, so the model learns it
        # as the application's note and the roles still alternate. The transcript shows the user's own words.
        notes, self._notes = self._notes, []
        self._history.append(AIMessage(role="user", content="\n\n".join([*notes, text])))

        provider_id = self._provider_combo.currentText()
        provider = self._providers[provider_id]
        api_key = self._context.secrets.get(f"{provider_id}_api_key") or ""
        model = self._context.settings.get(f"{provider_id}_model", provider.default_model)
        system_context = SYSTEM_PROMPT_PREFIX + self._cache.build_context_text()
        self._shown_system_context = system_context
        history_snapshot = list(self._history)
        # THE TURN IS FROZEN HERE, ON THE GUI THREAD, AT THE MOMENT OF SEND. Every calculator tool the model
        # calls in this reply reads that and nothing else, so selecting another molecule while it streams
        # cannot change what an answer was based on.
        bridge = None
        synthesis = None
        if provider.supports_tools:
            bridge = ToolBridge(
                self._context.calculations, self._context.calculations.begin_turn(), self._bridge_signal.event.emit
            )
            # The synthesis tools get the READING handle only; the object that starts a search stays here, behind the card's Approve.
            synthesis = SynthesisBridge(self._context.synthesis, begin_synthesis_turn(self._context.synthesis), self._bridge_signal.event.emit)
        self._shown_calculation_tools = bridge is not None and bridge.available

        self._stream_active = False
        signal = _ChunkSignal()
        signal.chunk_received.connect(self._on_chunk_received)
        self._current_stream_signal = signal

        self._send_button.setEnabled(False)
        run_async(
            lambda: self._run_completion(
                provider, system_context, history_snapshot, model, api_key, signal.chunk_received.emit, bridge, synthesis
            ),
            AIProviderError,
            self._on_response,
            self._on_error,
        )

    def _run_completion(
        self,
        provider: AIProvider,
        system_context: str,
        messages: list[AIMessage],
        model: str,
        api_key: str,
        on_chunk: Callable[[str], None],
        bridge: ToolBridge | None = None,
        synthesis: SynthesisBridge | None = None,
    ) -> AIResponse:
        """Runs off the GUI thread (called from `run_async`'s lambda).

        Streams every turn via `provider.stream()` — including any
        intermediate turns where the model requests a tool — rather than
        a separate non-streaming tool-call path, since `stream()` already
        surfaces `tool_calls` on its returned `AIResponse` exactly like
        `complete()` does (see providers.py). Bounded to
        `MAX_TOOL_ITERATIONS` so a model that keeps requesting tools can't
        hang the chat indefinitely. Every tool call is executed locally
        against a small fixed registry (`ai_assistant/tools.py`) — the
        model never gets direct tool access of its own.

        `bridge` is the turn's frozen access to the calculators (`bridge.py`). The calculator tools are
        offered only when it is usable (a host, and a molecule selected); without one the loop is exactly
        what it was before they existed. `synthesis` is the same for the two synthesis tools (`synthesis_tools.py`).
        """
        messages = list(messages)
        tools = None
        if provider.supports_tools:
            tools = list(AVAILABLE_TOOLS)
            if bridge is not None and bridge.available:
                tools.extend(CALCULATION_TOOLS)
            if synthesis is not None and synthesis.available:
                tools.extend(SYNTHESIS_TOOLS)
        response = AIResponse(text="")
        for _ in range(MAX_TOOL_ITERATIONS):
            request = AIRequest(system_context=system_context, messages=messages, model=model, api_key=api_key)
            response = provider.stream(request, on_chunk, tools)
            if not response.tool_calls:
                return response
            messages.append(AIMessage(role="assistant", content=response.text, tool_calls=response.tool_calls))
            for tool_call in response.tool_calls:
                result = self._execute_tool(tool_call, bridge, synthesis)
                self._shown_tool_results.append(result)
                messages.append(AIMessage(role="tool", content=result, tool_call_id=tool_call.id))
        return response

    def _execute_tool(self, tool_call: ToolCall, bridge: ToolBridge | None = None, synthesis: SynthesisBridge | None = None) -> str:
        """Run one tool call, after checking it against the tool's own schema.

        The check is ours, not the provider's: a model can send a missing field, a wrong type or an
        argument the tool never declared, and the handler would then raise about its own signature or run
        on a wrong value. Problems are returned to the model and nothing runs.
        """
        calculation = tool_call.name in CALCULATION_HANDLERS
        planning = tool_call.name in SYNTHESIS_HANDLERS
        handler = CALCULATION_HANDLERS.get(tool_call.name) or SYNTHESIS_HANDLERS.get(tool_call.name) or TOOL_REGISTRY.get(tool_call.name)
        if handler is None:
            return f"Unknown tool: {tool_call.name}"
        definition = next((d for d in [*AVAILABLE_TOOLS, *CALCULATION_TOOLS, *SYNTHESIS_TOOLS] if d.name == tool_call.name), None)
        if definition is not None:
            problems = validate_arguments(definition.input_schema, tool_call.input)
            if problems:
                return f"Tool {tool_call.name} was not run: " + "; ".join(problems)
        try:
            if calculation:
                if bridge is None:
                    return '{"ok": false, "problem": "unavailable", "message": "calculator access is not available in this conversation"}'
                return handler(bridge, **tool_call.input)
            if planning:
                if synthesis is None:
                    return '{"ok": false, "problem": "unavailable", "message": "synthesis planning is not available in this conversation"}'
                return handler(synthesis, **tool_call.input)
            return handler(**tool_call.input)
        except Exception as exc:  # noqa: BLE001 - a bad tool call must not crash the loop
            return f"Tool {tool_call.name} failed: {exc}"

    # --- what leaves this machine ----------------------------------------------------------------------

    def privacy_note(self) -> str:
        """Where the conversation, and so every calculator result and score the assistant reads, is sent."""
        provider_id = self._provider_combo.currentText()
        provider = self._providers.get(provider_id)
        if provider is None:
            return ""
        if not provider.supports_tools:
            return (
                f"{provider_id} cannot use this application's tools, so it can neither read nor run calculators, nor read your scores or a synthesis plan. "
                f"Your messages and the selected molecule's summary are sent to it."
            )
        if getattr(provider, "_base_url", None):
            return (
                f"Calculator results the assistant reads, the names and formulas of your scores it reads, and any synthesis plan it reads, are sent to the server at "
                f"{provider._base_url}, as part of the conversation."
            )
        return (
            f"Calculator results the assistant reads or runs, the names and formulas of your scores it reads, and any synthesis plan it reads, are sent to "
            f"{provider_id} as part of the conversation, so they leave this machine."
        )

    def _refresh_privacy(self) -> None:
        self._privacy.setText(self.privacy_note())

    # --- the ledger and the previews ---------------------------------------------------------------------

    def _ledger_text(self, calculator: str, molecule: str, label: str, detail: str = "") -> str:
        text = f"{calculator} on {molecule}: {label}"
        return f"{text} ({detail[:140]})" if detail else text

    def _set_ledger(self, key: str, text: str) -> None:
        row = self._ledger_rows.get(key)
        if row is None:
            row = QListWidgetItem(text)
            self._ledger.addItem(row)
            self._ledger_rows[key] = row
        else:
            row.setText(text)
        row.setToolTip(text)
        self._ledger_label.setVisible(True)
        self._ledger.setVisible(True)
        self._ledger.scrollToBottom()

    def ledger_lines(self) -> list[str]:
        """What the ledger says, top to bottom."""
        return [self._ledger.item(i).text() for i in range(self._ledger.count())]

    def _on_bridge_event(self, event: BridgeEvent) -> None:
        """A tool did something the user should see. GUI thread: it arrived through a queued signal."""
        if event.kind == "refused":
            self._refusal_count += 1
            self._set_ledger(
                f"refused-{self._refusal_count}",
                self._ledger_text(event.calculator, event.molecule, _STATE_LABELS["rejected"], event.detail),
            )
            return
        if event.kind == "service_preview":
            self._add_service_card(event)
            return
        if event.kind == "score_proposed":
            self._add_score_card(event)
            return
        if event.kind == "synthesis_proposed":
            self._add_synthesis_card(event)
            return
        self._runs[event.run_id] = (event.calculator, event.molecule)
        if event.kind == "previewed":
            self._awaiting.add(event.run_id)
            self._add_card(event)
            self._set_ledger(
                event.run_id, self._ledger_text(event.calculator, event.molecule, _STATE_LABELS["previewed"])
            )
        elif event.kind == "finished":
            self._set_ledger(
                event.run_id,
                self._ledger_text(
                    event.calculator, event.molecule, _STATE_LABELS.get(event.state, event.state),
                    event.detail if event.state not in ("completed",) else "",
                ),
            )

    def _add_service_card(self, event: BridgeEvent) -> None:
        self._service_count += 1
        key = f"service-{self._service_count}"
        card = _ServiceCard(key, event.preparation, self._cards_host)
        card.open_clicked.connect(self._on_open_service_panel)
        card.dismiss_clicked.connect(self._on_dismiss_service)
        self._service_cards[key] = card
        self._cards_layout.addWidget(card)
        self._cards_host.setVisible(True)
        self._set_ledger(
            key, self._ledger_text(event.calculator, event.molecule, "cannot be started from here", event.detail)
        )

    def _on_open_service_panel(self, panel_id: str) -> None:
        if panel_id:
            self._context.panels.reveal(panel_id)

    def _on_dismiss_service(self, key: str) -> None:
        card = self._service_cards.pop(key, None)
        if card is not None:
            self._cards_layout.removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self._sync_cards_host()

    def _sync_cards_host(self) -> None:
        """The strip of cards is there while any card is: a run's preview, a service-run description, a proposed score or a requested search."""
        self._cards_host.setVisible(bool(self._cards or self._running_cards or self._service_cards or self._score_cards or self._synthesis_cards))

    def service_preview_keys(self) -> list[str]:
        """Service-run previews on screen."""
        return list(self._service_cards)

    def _add_card(self, event: BridgeEvent) -> None:
        card = _PreviewCard(event.preparation, self._cards_host)
        card.approve_clicked.connect(self._on_approve)
        card.cancel_clicked.connect(self._on_cancel)
        self._cards[event.run_id] = card
        self._cards_layout.addWidget(card)
        self._cards_host.setVisible(True)

    def _remove_card(self, run_id: str) -> None:
        card = self._cards.pop(run_id, None)
        if card is not None:
            self._cards_layout.removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self._sync_cards_host()

    # --- a search for synthesis routes the assistant asked for ---------------------------------------------

    def _add_synthesis_card(self, event: BridgeEvent) -> None:
        """A tool left a request for a plan. GUI thread: it arrived through a queued signal."""
        key = event.run_id
        if key in self._synthesis_cards:
            return  # already on screen: a second card for one molecule would be one the person could press twice
        card = _SynthesisCard(key, event.preparation, self._cards_host)
        card.approve_clicked.connect(self._on_synthesis_approve)
        card.cancel_clicked.connect(self._on_synthesis_cancel)
        self._synthesis_cards[key] = card
        self._cards_layout.addWidget(card)
        self._cards_host.setVisible(True)
        self._set_ledger(key, self._ledger_text(event.calculator, event.molecule, "waiting for your approval"))

    def _remove_synthesis_card(self, key: str) -> _SynthesisCard | None:
        card = self._synthesis_cards.pop(key, None)
        if card is not None:
            self._cards_layout.removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self._sync_cards_host()
        return card

    def pending_synthesis_keys(self) -> list[str]:
        """Requests for a synthesis search on screen waiting for a decision."""
        return list(self._synthesis_cards)

    def _on_synthesis_approve(self, key: str) -> None:
        """The user pressed Approve. The only path by which the assistant's request ever reaches `request_plan`, where the regulatory gate speaks first."""
        card = self._remove_synthesis_card(key)
        if card is None:
            return
        info = card.card
        uuid, name = str(info.get("molecule_uuid", "")), str(info.get("name", ""))
        current = self._context.synthesis.structure_of(uuid)
        if current is None or current.canonical_smiles != info.get("smiles"):
            # What the person saw is not what would be planned: the structure was edited, or the molecule removed, since the request was made.
            self._synthesis_decided(key, name, "not started: the structure changed after the request was made", f"The synthesis search you asked for, for {name}, was not started because the structure changed after the request was made.")
            return
        # Registered BEFORE the request: a refusal by the gate is announced from inside it.
        self._synthesis_awaiting[uuid] = name
        outcome = self._context.synthesis_requests.request_plan(uuid, requested_by="the assistant, approved by the user")
        if outcome is RequestOutcome.STARTED:
            self._set_ledger(key, self._ledger_text(REQUEST_NAME, name, "searching"))
        elif outcome is RequestOutcome.ALREADY_RUNNING:
            self._synthesis_awaiting.pop(uuid, None)
            self._synthesis_decided(key, name, "not started again: a search for it is already running", f"The synthesis search you asked for, for {name}, was not started again because one was already running.")
        elif outcome is RequestOutcome.REJECTED:
            self._synthesis_awaiting.pop(uuid, None)
            self._synthesis_decided(key, name, "not started", f"The synthesis search you asked for, for {name}, was not started.")

    def _on_synthesis_cancel(self, key: str) -> None:
        card = self._remove_synthesis_card(key)
        if card is None:
            return
        name = str(card.card.get("name", ""))
        self._synthesis_decided(key, name, "cancelled; nothing was started", f"The synthesis search you asked for, for {name}, was cancelled by the user. Nothing was started.")

    def _synthesis_decided(self, key: str, name: str, label: str, note: str) -> None:
        self._set_ledger(key, self._ledger_text(REQUEST_NAME, name, label))
        self._append_transcript("Application", f"Synthesis plan for {name}: {label}.")
        self._notes.append(f"[Application note] {note}")

    def _on_synthesis_ready(self, event: SynthesisRouteReady) -> None:
        """A planning request ended, whatever its status. Only a search the user approved for the assistant is told to the model. GUI thread."""
        name = self._synthesis_awaiting.pop(event.molecule_uuid, None)
        if name is None:
            return
        status = event.route_set.status
        label = _PLAN_LABELS.get(status, status.value)
        self._set_ledger(card_key(event.molecule_uuid),self._ledger_text(REQUEST_NAME, name, label))
        self._append_transcript("Application", f"Synthesis plan for {name}: {label}.")
        head = f"[Application note] The synthesis search you asked for, for {name}, ended"
        if status in (RouteStatus.FOUND, RouteStatus.NO_ROUTE):
            self._notes.append(f"{head}: {event.route_set.message()} Read it with read_synthesis_plan. A route is a hypothesis, not a validated synthesis.")
        elif status in (RouteStatus.REFUSED, RouteStatus.UNSCREENED):
            self._notes.append(f"{head} with status '{status.value}'. {GATE_DECLINED}")
        else:
            self._notes.append(f"{head} with status '{status.value}'; the Synthesis panel shows the planner's message. There are no routes to read.")

    # --- a score the assistant proposed ------------------------------------------------------------------

    def _add_score_card(self, event: BridgeEvent) -> None:
        """A tool left a proposed score for the user. GUI thread: it arrived through a queued signal."""
        if event.run_id in self._score_cards:
            return  # already on screen: a second card for one proposal would be one the person could press twice
        card = _ScoreCard(event.preparation, self._cards_host)
        card.approve_clicked.connect(self._on_score_approve)
        card.cancel_clicked.connect(self._on_score_cancel)
        self._score_cards[event.run_id] = card
        self._cards_layout.addWidget(card)
        self._cards_host.setVisible(True)
        self._set_ledger(event.run_id, self._ledger_text(event.calculator, event.molecule, "waiting for your approval"))

    def _remove_score_card(self, proposal_id: str) -> None:
        card = self._score_cards.pop(proposal_id, None)
        if card is not None:
            self._cards_layout.removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self._sync_cards_host()

    def pending_score_ids(self) -> list[str]:
        """Proposed scores on screen waiting for a decision."""
        return list(self._score_cards)

    def _on_score_approve(self, proposal_id: str) -> None:
        """The user pressed Approve on a proposed score. The only path by which one is ever saved."""
        self._remove_score_card(proposal_id)
        self._context.calculation_approvals.approve_score(proposal_id)

    def _on_score_cancel(self, proposal_id: str) -> None:
        self._remove_score_card(proposal_id)
        self._context.calculation_approvals.cancel_score(proposal_id)

    def _on_score_finished(self, outcome: ProposalOutcome) -> None:
        """A proposed score was decided (the host announces each once). GUI thread."""
        self._remove_score_card(outcome.proposal_id)
        label = _SCORE_LABELS.get(outcome.state, outcome.state.value)
        detail = outcome.message if outcome.state not in (ProposalState.SAVED, ProposalState.CANCELLED) else ""
        self._set_ledger(outcome.proposal_id, self._ledger_text(f"score {outcome.label!r}", outcome.molecule_name, label, detail))
        self._append_transcript("Application", f"Score {outcome.label!r}: {label}.")
        self._notes.append(self._score_note_for(outcome))

    @staticmethod
    def _score_note_for(outcome: ProposalOutcome) -> str:
        """What the model is told, with the next message, about a score it proposed: the application's own words, not a paraphrase."""
        head = f"[Application note] The score you proposed, {outcome.label!r}"
        if outcome.state is ProposalState.SAVED:
            return f"{head}, was saved after the user approved it (id {outcome.score_id}). You can read its value for the selected molecule with read_scores."
        if outcome.state is ProposalState.CANCELLED:
            return f"{head}, was cancelled by the user. Nothing was saved."
        if outcome.state is ProposalState.VOID:
            return f"{head}, could not be saved because the project changed. Nothing was saved."
        return f"{head}, was approved but could not be saved ({outcome.message}). Nothing was saved."

    def pending_run_ids(self) -> list[str]:
        """Previews on screen waiting for a decision."""
        return list(self._cards)

    def _on_approve(self, run_id: str) -> None:
        """The user pressed Approve. The only path by which a preview ever starts."""
        self._remove_card(run_id)
        state = self._context.calculation_approvals.approve(run_id)
        calculator, molecule = self._runs.get(run_id, ("calculation", ""))
        if state is RunState.RUNNING:
            quantum = calc_type_of(calculator) is not None
            labels = _QUANTUM_LABELS if quantum else _STATE_LABELS
            self._set_ledger(run_id, self._ledger_text(calculator, molecule, labels["running"]))
            if quantum:
                self._add_running_card(run_id, f"{calculator} on {molecule}")

    def _on_cancel(self, run_id: str) -> None:
        self._remove_card(run_id)
        self._context.calculation_approvals.cancel(run_id)

    def _add_running_card(self, run_id: str, description: str) -> None:
        """The Stop control for an approved ORCA job, until its run ends (`_on_run_finished`). A job that already ended by the time this is reached (a refusal said from inside the call) has no card."""
        if self._context.calculation_approvals.state_of(run_id) is not RunState.RUNNING:
            return
        card = _RunningCard(run_id, description, self._cards_host)
        card.stop_clicked.connect(self._on_stop)
        self._running_cards[run_id] = card
        self._cards_layout.addWidget(card)
        self._cards_host.setVisible(True)

    def _remove_running_card(self, run_id: str) -> None:
        card = self._running_cards.pop(run_id, None)
        if card is not None:
            self._cards_layout.removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self._sync_cards_host()

    def running_run_ids(self) -> list[str]:
        """Approved ORCA jobs on screen with a Stop button."""
        return list(self._running_cards)

    def _on_stop(self, run_id: str) -> None:
        """The user pressed Stop on a running job. It stops the job; the run ends, and the model is told, when ORCA's record says it was cancelled."""
        if not self._context.calculation_approvals.stop(run_id):
            card = self._running_cards.get(run_id)
            if card is not None:
                card.stop_refused()

    def _on_run_finished(self, outcome: RunOutcome) -> None:
        """A run reached a final state (the host announces it once). GUI thread."""
        self._runs_ended += 1
        calculator, molecule = self._runs.get(outcome.run_id, (outcome.calculator_id, ""))
        state = outcome.state.value
        # An ORCA job is told by how it ended; one declined on its card never started, so it reads like any other declined preview.
        quantum = calc_type_of(outcome.calculator_id) is not None and outcome.message != CANCELLED_BEFORE_START
        label = (_QUANTUM_LABELS if quantum else _STATE_LABELS).get(state, state)
        self._set_ledger(
            outcome.run_id,
            self._ledger_text(calculator, molecule, label, outcome.message if state != "completed" else ""),
        )
        self._remove_card(outcome.run_id)
        self._remove_running_card(outcome.run_id)
        if outcome.run_id not in self._awaiting:
            return  # an automatic run: the model already has its outcome from the tool call
        self._awaiting.discard(outcome.run_id)
        self._append_transcript("Application", f"{calculator} on {molecule}: {label}.")
        self._notes.append(self._note_for(outcome, calculator, molecule))

    def _note_for(self, outcome: RunOutcome, calculator: str, molecule: str) -> str:
        """What the model is told, with the next message, about a preview it left for the user.

        The application's own record, not a paraphrase: the outcome carries the result's envelope with its
        method, units and freshness, and a refusal carries the calculator's reason.

        **AN ORCA JOB IS TOLD BY HOW IT ENDED AND WHERE TO READ IT**, never by a number: its result is a run record (`read_quantum_runs` gives its freshness, warnings and outputs), and the outcome
        here holds none.
        """
        if calc_type_of(outcome.calculator_id) is not None:
            return (
                f"[Application note] The ORCA job you asked for, {calculator} on {molecule} (run {outcome.run_id}), ended '{outcome.state.value}'. {outcome.message} "
                "State no value you have not read."
            )
        head = (
            f"[Application note] The preview you prepared for {calculator} on {molecule} (run {outcome.run_id}) "
            f"ended '{outcome.state.value}'."
        )
        body = bounded_json(lambda caps: outcome_envelope(outcome, caps), budget=6000)
        return f"{head} The application's record of it:\n{body}"

    def _on_chunk_received(self, chunk: str) -> None:
        if not chunk:
            return
        if not self._stream_active:
            self._stream_active = True
            self._transcript.append(f"<b>{html.escape(self._provider_combo.currentText())}:</b> ")
        cursor = self._transcript.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(chunk)
        self._transcript.setTextCursor(cursor)

    def _on_response(self, response: AIResponse) -> None:
        self._send_button.setEnabled(True)
        self._history.append(AIMessage(role="assistant", content=response.text))
        if not self._stream_active:
            # Reached if a provider's stream() never actually called
            # on_chunk (e.g. an empty final reply) -- render it now so a
            # blank turn isn't silently dropped from the transcript.
            self._append_transcript(self._provider_combo.currentText(), response.text)
        # Said in the transcript, not left as a blank line after a wait: a local model can return nothing at all (2 of 11 measured turns), or hit the length limit.
        note = (
            "(the model returned an empty reply)" if not response.text.strip()
            else "(the reply was cut off at the provider's length limit)" if response.stop_reason == "length" else ""
        )
        if note:
            self._transcript.append(f"<i>{html.escape(note)}</i>")
        self._stream_active = False
        self._current_stream_signal = None
        # What the reply is set against is fixed NOW (the next send may start before the check runs); the approval cards are read LATER, because a card is built from queued events and can
        # arrive just after the reply does: checking in the same instant would call a card that is about to appear a card that does not exist.
        shown = "\n".join([self._shown_system_context, *(m.content for m in self._history if m.role == "user"), *self._shown_tool_results])
        calculation_tools = self._shown_calculation_tools
        # Whether anything has come back at all: fixed now, with what the reply is set against. (Jobs running is read later, with the cards.)
        results_in = self._runs_ended + len(self._shown_tool_results)
        QTimer.singleShot(REPLY_CHECK_DELAY_MS, self, lambda: self._check_reply(response.text, shown, calculation_tools, results_in))

    def approvals_waiting(self) -> int:
        """How many approval cards are showing: a job, a proposed score, a synthesis search. A described-only calculator and a running job are not waiting for anyone."""
        return len(self._cards) + len(self._score_cards) + len(self._synthesis_cards)

    def _check_reply(self, reply: str, shown_text: str, calculation_tools: bool, results_in: int | None = None) -> None:
        """Say under the reply what the application's own state does not support (`reply_check`), and tell the model with the next message so it can correct itself."""
        # The running and finished rules are for a conversation that HAS the calculation tools: without them there are no jobs to speak of.
        findings = check_reply(
            reply, approvals_waiting=self.approvals_waiting(), shown_text=shown_text, tools_offered=calculation_tools,
            jobs_running=len(self._running_cards) if calculation_tools else None,
            results_in=results_in if calculation_tools else None,
        )
        for finding in findings:
            self.reply_findings.append(finding.kind)
            self._transcript.append(f"<i>{html.escape(finding.message)}</i>")
            self._notes.append(f"[Application note] {finding.note}")
        # A line added a moment after the reply sits below the visible part of a long transcript (measured in the real window: the check was in the transcript and off screen).
        bar = self._transcript.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _on_error(self, message: str) -> None:
        self._send_button.setEnabled(True)
        self._stream_active = False
        self._current_stream_signal = None
        self._append_transcript("Error", message)

    def _append_transcript(self, speaker: str, text: str) -> None:
        # Chemistry text (SMARTS, Python snippets) routinely contains
        # `<`/`>`/`&`, which QTextEdit.append() would otherwise interpret
        # as HTML.
        escaped = html.escape(text).replace("\n", "<br>")
        self._transcript.append(f"<b>{html.escape(speaker)}:</b> {escaped}")
