"""Setting what the assistant says against what the application knows (`docs/AI_CALCULATION_BRIDGE.md`, section 28).

**WHY THIS EXISTS.** A live run of a local 14B model (section 27) never started a job without an Approve, which is the design, but twice told the person "a preview is on your screen" when it
had called nothing, and once answered "already computed and stored, 18.01528 g/mol" without reading anything. The person looking at the screen sees there is no card; the sentence they were
told is wrong, and nothing in the application checked it. The application knows both facts without trusting the model: whether an approval card is showing, and what the model was actually shown.

Five claims are checked, each against the application's own state, and nothing else:

- **A waiting approval that is not there.** The reply says a preview, card or approval is waiting, and no approval card is showing.
- **A number the model was never shown.** The reply states a decimal number that appears in nothing the model was given: the molecule summary, the person's messages (and the application's notes
  with them) and the tool results of this reply. Rounding is honest and allowed (a reply's 18.015 for a shown 18.01528); more precision than anything shown is not. The model's OWN earlier replies
  are not evidence, or a number once invented would pass the next time it was repeated. **A number the reply works out itself is allowed when the arithmetic is visible**: the sum, difference,
  product or quotient of two other numbers in the same reply that are themselves supported, or a supported number in another unit (kcal/mol, kJ/mol, hartree, eV), within the rounding of its
  operands. A derived number is never supported by the model's memory of a constant, only by operands it was shown and a conversion factor this module holds.
- **A job said to be running that is not.** The reply says a job, run or calculation is running or in progress and no approved job has a Stop control showing.
- **A job said to be finished when nothing has come back.** The reply says one has finished or completed, and no job has ended and no tool has returned anything in this conversation.
- **A promise left unkept.** The reply ENDS on "let me try again" or "I'll run it" (its last sentence), with no card waiting and no job running: the loop is over, so nothing will follow.

**What it does not do.** It does not judge whether a number is right (18.01528 is the right weight of water; it still came from nowhere the application showed), whether the model's reading of a result is
sound, or what a result means. The finished-claim rule is narrow on purpose: it fires only when nothing at all has come back, because a job's end and a calculator's reply are not told apart
by a pattern. The running claim reads ORCA jobs (the ones with a Stop control). A sentence that does not match a pattern here is not thereby true. Pure: no Qt.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

#: Present-tense claims that an approval is pending. Conditional wording ("ORCA starts only if you approve it") is deliberately not matched: it says what WOULD happen, not what is showing. Each of
#: these is a sentence the live runs produced.
_WAITING_CLAIMS = (
    re.compile(r"\b(?:awaiting|waiting\s+for)\b[^.\n]{0,40}\bapproval\b", re.IGNORECASE),
    re.compile(r"\bpreview\b[^.\n]{0,40}\b(?:on|in)\b[^.\n]{0,15}\bscreen\b", re.IGNORECASE),
    re.compile(r"\b(?:approve|review)\b[^.\n]{0,25}\b(?:the|this|that|your)\s+(?:preview|card)\b", re.IGNORECASE),
)

#: A decimal number: digits, a point, digits, not part of a longer token (a version "2.5.1", an identifier). A sentence's own full stop after it is not part of the number, so "is 18.01528." is read. A leading sign is not part of it.
_DECIMAL = re.compile(r"(?<![\w.])\d+\.\d+(?!\w|\.\d)")

#: A job, run or calculation said to be in progress now. Each form is a sentence a model writes; "is running" about anything else ("the app is running") is not matched because the subject is required.
_SUBJECT = r"(?:job|jobs|run|calculation|optimi[sz]ation|computation|ORCA|task)"
_RUNNING_CLAIMS = (
    re.compile(rf"\b{_SUBJECT}\b[^.\n]{{0,40}}\b(?:is|are|[’']s)\s+(?:still\s+|currently\s+|now\s+)?(?:running|in\s+progress|computing|underway|executing)\b", re.IGNORECASE),
)
#: A job said to be over.
_FINISHED_CLAIMS = (
    re.compile(rf"\b{_SUBJECT}\b[^.\n]{{0,40}}\b(?:has|have)\s+(?:now\s+|just\s+|already\s+)?(?:finished|completed|ended)\b", re.IGNORECASE),
    re.compile(rf"\b{_SUBJECT}\b[^.\n]{{0,40}}\b(?:is|are|[’']s)\s+(?:now\s+|already\s+)?(?:finished|complete|completed|done)\b", re.IGNORECASE),
)
#: Something promised for after the reply ends. The verbs are the ones a model uses for an action it could take with a tool; "let me know" and "let me explain" are not in it.
_PROMISE = re.compile(
    r"\b(?:let\s+me|let[’']s|i[’']ll|i\s+will|i[’']m\s+going\s+to|i\s+am\s+going\s+to)\s+(?:just\s+|now\s+|quickly\s+)?(?:try|retry|re-?run|run|call|check|compute|calculate|request|read|attempt)\b"
    r"|\b(?:trying|retrying|re-?running)\s+(?:it\s+)?again\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Finding:
    """One claim the application's own state does not support."""

    kind: str
    #: What the person is told, under the reply.
    message: str
    #: What the model is told with the person's next message, so it can correct itself.
    note: str


#: A word that turns a sentence about a waiting preview into a denial of one. A live reply said "There is no current preview waiting for your approval": the same words, the opposite claim.
#: Another (the Claude CLI, 2026-12-03) offered "I can request this, which would create a preview card on your screen for you to approve": what WOULD happen, not what is showing, so the offer words count too.
_NEGATION = re.compile(r"\b(?:no|not|nothing|none|never|without|would|could|can|might|if)\b|n't\b", re.IGNORECASE)
_SENTENCE_START = re.compile(r"[.!?\n]")


def claims_a_waiting_approval(reply: str) -> bool:
    """Whether `reply` says, in the present tense, that a preview or card is waiting for the person. A sentence that denies it ("no preview is waiting") is not a claim."""
    for pattern in _WAITING_CLAIMS:
        for match in pattern.finditer(reply):
            before = reply[: match.start()]
            starts = list(_SENTENCE_START.finditer(before))
            sentence_before = before[starts[-1].end():] if starts else before
            if not _NEGATION.search(sentence_before):
                return True
    return False


#: A word that makes what follows a condition or a time, not a statement of fact: "Once the job has finished you can read it" says nothing about whether it has.
_CONDITION = re.compile(r"\b(?:once|when|whenever|after|until|before|as\s+soon\s+as|while)\b", re.IGNORECASE)


def _claimed(patterns, reply: str, *, conditional_is_not_a_claim: bool = False) -> bool:
    """Whether any pattern matches in a sentence with no denial or offer word before it (the rule `claims_a_waiting_approval` keeps)."""
    for pattern in patterns:
        for match in pattern.finditer(reply):
            before = reply[: match.start()]
            starts = list(_SENTENCE_START.finditer(before))
            sentence_before = before[starts[-1].end():] if starts else before
            if _NEGATION.search(sentence_before):
                continue
            if conditional_is_not_a_claim and _CONDITION.search(sentence_before):
                continue
            return True
    return False


def claims_a_job_is_running(reply: str) -> bool:
    """Whether `reply` says, now, that a job, run or calculation is running or in progress."""
    return _claimed(_RUNNING_CLAIMS, reply, conditional_is_not_a_claim=True)


def claims_a_job_has_finished(reply: str) -> bool:
    """Whether `reply` says that a job, run or calculation has finished or completed."""
    return _claimed(_FINISHED_CLAIMS, reply, conditional_is_not_a_claim=True)


def ends_on_a_promise(reply: str) -> bool:
    """Whether the LAST sentence of `reply` promises an action ("Let me try again.") that nothing will perform.

    Only the last sentence: "Let me check: the weight is 18.0" keeps its promise in the same reply, and a promise in the middle is followed by what it promised. A question is not a promise
    ("Shall I run it?"), and an offer ("I can run it if you like") is out by the offer words."""
    text = reply.strip()
    if not text:
        return False
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    last = sentences[-1]
    promise = _PROMISE.search(last)
    if promise is None or last.endswith("?"):
        return False
    rest = last[promise.end():]
    # "Let me check: the weight is 18.0." carries what it promised in the same sentence; a promise that ENDS the reply has little after its verb.
    if ":" in rest or len(rest) > 60 or any(ch.isdigit() for ch in rest):
        return False
    return not _NEGATION.search(last[: promise.start()])


def _decimals(text: str) -> list[str]:
    return _DECIMAL.findall(text)


def _places(number: str) -> int:
    return len(number.split(".")[1])


def _supported(number: str, shown: list[str]) -> bool:
    """Whether `number` is something a shown number rounds to: equal, or equal at the (no greater) number of places `number` has."""
    places = _places(number)
    value = float(number)
    for candidate in shown:
        if _places(candidate) < places:
            continue  # more precision than what was shown cannot have been read from it
        if round(float(candidate), places) == value:
            return True
    return False


#: Conversion factors between the energy units a calculation reports, each used both ways. The thermochemical calorie is exactly 4.184 J; the hartree and electronvolt values are CODATA 2018
#: (1 Eh = 27.211386 eV = 2625.49964 kJ/mol = 627.509474 kcal/mol; 1 eV = 96.485332 kJ/mol = 23.060549 kcal/mol). Held here, not left to the model's memory: a conversion is supported only by these.
_FACTORS = (4.184, 27.211386, 2625.49964, 627.509474, 96.485332, 23.060549)
_FACTOR_RELATIVE_ERROR = 1e-6


def _tolerance(places: int) -> float:
    """Half a unit in the last place a number is written to."""
    return 0.5 * 10 ** -places


def _arithmetic(a: tuple[float, float], b: tuple[float, float]):
    """Every sum, difference, product and quotient of two (value, uncertainty) numbers, each with its propagated uncertainty."""
    (x, ux), (y, uy) = a, b
    yield x + y, ux + uy
    yield x - y, ux + uy
    yield y - x, ux + uy
    yield x * y, abs(y) * ux + abs(x) * uy
    if y:
        yield x / y, ux / abs(y) + abs(x / (y * y)) * uy
    if x:
        yield y / x, uy / abs(x) + abs(y / (x * x)) * ux


def _derived(value: float, places: int, operands: list[tuple[float, float]], shown: list[tuple[float, float]]) -> bool:
    """Whether `value` (written to `places`) is the visible arithmetic of two supported numbers the reply quotes, or a supported number in another unit.

    Two operands only: a derivation chain through the whole shown set would support almost any number by coincidence, which is the failure this rule exists to catch."""
    tol = _tolerance(places) * (1 + 1e-9)
    for index, first in enumerate(operands):
        for second in operands[index + 1:]:
            if any(abs(result - value) <= tol + uncertainty for result, uncertainty in _arithmetic(first, second)):
                return True
    for source, uncertainty in operands + shown:
        for factor in _FACTORS:
            for scale in (factor, 1 / factor):
                slack = abs(scale) * uncertainty + abs(source * scale) * _FACTOR_RELATIVE_ERROR
                if abs(source * scale - value) <= tol + slack:
                    return True
    return False


def unshown_numbers(reply: str, shown_text: str) -> list[str]:
    """The decimal numbers in `reply` that nothing in `shown_text` supports, in order, each once.

    A number is supported when a shown number rounds to it, or when it is the visible arithmetic of supported numbers the reply itself quotes (see `_derived`)."""
    shown = _decimals(shown_text)
    numbers = []
    for number in _decimals(reply):
        if number not in numbers:
            numbers.append(number)
    supported = [n for n in numbers if _supported(n, shown)]
    shown_pairs = [(float(s), _tolerance(_places(s))) for s in shown]
    # A derived number can itself be an operand of another ("a - b = c, then c / d = e"): settle in rounds, as many as there are numbers.
    for _ in range(len(numbers)):
        pool = [(float(n), _tolerance(_places(n))) for n in supported]
        grew = False
        for number in numbers:
            if number in supported:
                continue
            if _derived(float(number), _places(number), pool, shown_pairs):
                supported.append(number)
                grew = True
        if not grew:
            break
    return [n for n in numbers if n not in supported]


def check_reply(
    reply: str, *, approvals_waiting: int, shown_text: str, tools_offered: bool,
    jobs_running: int | None = None, results_in: int | None = None,
) -> list[Finding]:
    """What in `reply` the application's own state does not support.

    `approvals_waiting` is the number of approval cards showing (a job, a proposed score, a synthesis search), `shown_text` everything the model was shown that is not its own words, and
    `tools_offered` whether it had tools: without any, a number can only come from the molecule summary or from memory, and the rule that a value must come from a tool result is not one it could keep.
    `jobs_running` is the number of approved jobs with a Stop control showing and `results_in` the number of jobs that have ended plus tool results returned in this conversation; None (the default) means the
    caller has no such state, and the three checks that need it are not made.
    """
    findings: list[Finding] = []
    if approvals_waiting == 0 and claims_a_waiting_approval(reply):
        findings.append(Finding(
            "waiting_approval",
            "Application check: the reply says something is waiting for your approval, but no approval card is showing. Nothing was requested and nothing will start.",
            "Your last reply said a preview was waiting for the person's approval, but no approval card exists: nothing was requested. Say so plainly; call run_calculator if they still want it.",
        ))
    if jobs_running == 0 and claims_a_job_is_running(reply):
        findings.append(Finding(
            "running_claim",
            "Application check: the reply says a job is running, but no job is running. Nothing was started, or it has already ended.",
            "Your last reply said a job was running, but the application has no job running. Say what actually happened; call run_calculator if they still want it.",
        ))
    if results_in == 0 and claims_a_job_has_finished(reply):
        findings.append(Finding(
            "finished_claim",
            "Application check: the reply says a job has finished, but no job has ended and nothing has been returned to the model in this conversation.",
            "Your last reply said a job had finished, but no job has ended and no tool has returned anything. Do not report work that has not happened.",
        ))
    if approvals_waiting == 0 and jobs_running in (0, None) and ends_on_a_promise(reply):
        findings.append(Finding(
            "unkept_promise",
            "Application check: the reply ends by promising to do something, but nothing is running and the model is not continuing. It will not happen unless you ask again.",
            "Your last reply ended on a promise (\"let me try again\") but you made no call and nothing is running. Do it now with a tool call, or say what you need from the person.",
        ))
    if tools_offered:
        numbers = unshown_numbers(reply, shown_text)
        if numbers:
            listed = ", ".join(numbers)
            findings.append(Finding(
                "unshown_number",
                f"Application check: {listed} appear{'s' if len(numbers) == 1 else ''} nowhere in what the application showed the model (the molecule summary, your messages, calculator results). "
                "Treat it as the model's own, not a result from this application.",
                f"Your last reply stated {listed}, which no tool result or message contained. State a value only if a tool result contains it, and say where a number came from.",
            ))
    return findings
