# The AI assistant's calculator bridge: design record

**Status: design, written 2026-10-12, and built in three slices.** Part of Phase 1 of the plan in the
session notes. **Slice 1** (the execution policy, the shared search, this record), **slice 2**
(the host adapter, the plugin handle, the frozen turn snapshot, parameter validation, the run
ledger) and **slice 3** (the result envelope, the five tools, the consent UI, the service preview
adapter, the privacy note, "Explain Stored Results") are built; each section says "built" where it is.
**Since then three tools were added for derived scores** (`read_scores`, `list_score_outputs` and `propose_score`; `DERIVED_SCORES_DESIGN.md`, slices 4a and 4d), so the five tools described below are eight. **What is not done is the live run on a real tool-capable provider** (section 11): it needs an API key,
and every check so far used a scripted provider. Where a review changes this document, change it here first.

Every statement about how the application works today was read in the source on the date above and
cites the function. Statements about what to build are decisions, marked as such, and the ones most
worth challenging are collected at the end.

## 1. What exists, and what that forces

| Fact | Where | What it forces |
|---|---|---|
| The assistant has two tools and cannot reach a calculator. Tool handlers are module functions called as `handler(**tool_call.input)` on a worker thread, with no schema check. | `plugins/ai_assistant/tools.py` (`TOOL_REGISTRY`), `panel.py` (`_run_completion`, `_execute_tool`) | Handlers need the turn's context passed in, and a validation layer in front of them. |
| A plugin sees narrow namespaces only; `ServiceContainer`, the bus and the window are deliberately hidden. | `plugins/context.py` (`PluginContext` docstring) | The bridge is a new narrow namespace, not a back door. |
| The window owns the session (project, selected molecule); the container does not. | `app/session.py`, `bootstrap.build_service_container` | The adapter that knows the selection lives in `app/`, and reaches plugins through the context. |
| A user-started run is `DescriptorService.run_calculator(model, request)`: it freezes an `InputSnapshot` on the calling thread, runs on a `QThreadPool` worker, resolves the input and its fingerprint, adds geometry provenance, publishes a result event and then `ResultRecorded`, and always ends with `CalculationFinished`. | `services/descriptor_service.py` (`run_calculator`, `_CalculationTask._run`) | An AI run goes through exactly this, so it is recorded like any other and cannot differ in provenance. |
| `ResultStoreService` records on `ResultRecorded`, only for a molecule in the current project. | `services/result_store_service.py` (`_on_result_recorded`) | Recording needs no new code; reading needs a new accessor (section 6). |
| `EventBus.publish` goes through a Qt signal, so a handler runs on the bus's thread (the GUI thread) even when the event was published from a pool worker. | `events/base.py` (`EventBus`) | Completion can be observed on the GUI thread by subscribing, and handed to a waiting worker through a future. |
| `CalculatorRegistry.compute` raises for a `ServiceExecution` calculator; ten of the 72 registered are service-run (Docking, eight ORCA types, `lewis_hsab`). | `services/calculator_registry.py`, `bootstrap._EXTERNAL_CALCULATOR_DEFINITIONS` | Two execution classes (section 4). |
| The command-line twin of the task deliberately leaves out `_bind_settings`, so the pKa and ADMET sidecars refuse as `needs_setup` there. | `cli/calculation.py` module docstring | The bridge cannot use the CLI path; it must use the application's, which binds the configured interpreters. |
| Results are frozen dataclasses. | `domain/scientific_result.py`, `domain/report.py` | Holding references to the results in a snapshot is a value snapshot; no deep copy is needed. |
| `ClaudeCLIProvider.supports_tools` was `False` (it took no tools) until section 25; the Anthropic, OpenAI-compatible and Claude CLI providers are now `True`, and the panel offers tools only when it is. | `plugins/ai_assistant/providers.py` | The live acceptance test needs a tool-capable provider (sections 11, 24 and 25). |
| A calculator does not validate a choice parameter: `geometry_analysis` accepted `conformer_policy="lowest_energy"`, which is not one of its choices, and ran. | measured 2026-10-12, `benchmarks/calculator_cost` | The bridge validates parameters itself (section 8); a provider's tool schema is not the boundary. |

## 2. The capability

**A plugin gets `context.calculations`, a handle with eleven operations and no objects behind it.**
It is built from a host object the window hands the `PluginManager`; a context built without one
(a headless run, a test) answers every call with a typed `UNAVAILABLE`, never an exception.

| Operation | Thread | Returns |
|---|---|---|
| `begin_turn()` | GUI | an immutable `TurnContext` (section 6), or `None` when nothing is selected |
| `catalog(query, limit)` | any | `CalculatorCard`s from the registry, by the shared search (section 7) |
| `describe(calculator_id)` | any | one card with its parameters, or `UNKNOWN` |
| `read_results(turn, calculator_ids, include_not_current, limit)` | any | the turn's snapshot read by freshness and outcome (section 6). **Needs no host**: it reads only the frozen turn. |
| `read_scores(turn, names)` | any | the user's own derived scores (`docs/DERIVED_SCORES_DESIGN.md`, slice 4a), worked out against the turn's frozen results and the definitions frozen with them. **Needs no host.** A score is not a stored result, so `read_results` never shows one; there is no call that makes, changes or removes a score. |
| `prepare(turn, calculator_id, parameters)` | any | a `Preparation`: validated and normalised parameters, the execution decision, and a preview, or a typed refusal. **Starts nothing.** |
| `run(turn, run_id)` | worker | for an `AUTO` preparation only: dispatches and waits (section 3) |
| `pending()` | GUI | previews awaiting approval, for the panel |
| `list_score_outputs()` | any | the outputs a derived score's formula may read, with units and endpoints (`docs/DERIVED_SCORES_DESIGN.md`, slice 4d). Fixed knowledge; needs no host. |
| `propose_score(turn, request)` | any | checks a model's request for a score by the rules a typed definition meets and **leaves a card for a person**; it stores nothing and is the only score call here that can lead to a score existing. |
| `approve(run_id)` / `cancel(run_id)` | **GUI only** | start or drop a pending preview |
| `approve_score(proposal_id)` / `cancel_score(proposal_id)` | **GUI only** | make, or drop, a score the assistant proposed. The same split as a run's: a panel is given them and a tool is not. |

`approve` and `cancel` are not reachable from a tool. **Built:** they, `pending`, `state_of` and
`outcome_of` are methods of `CalculationHost` (`app/calculation_host.py`) and are absent from
`PluginCalculations` (`plugins/calculation_access.py`), the handle a plugin receives as
`context.calculations` -- a test pins the handle's public surface to exactly the six operations and
fails if an approval method is added. The panel will hold the host side in slice 3. This is what
makes "the model cannot approve its own request" a property of which object a caller holds, rather
than of a check somebody has to remember. The host also has a `finished` signal, emitted once per run
when it reaches a final state, for the panel.

**Built, as decided:** the adapter is `app/calculation_host.py`; the handle and its types are in
`plugins/` and `domain/`; the host reaches the plugin through `PluginManager(...,
calculation_host=...)`, not through the `UIRegistry` protocol, so existing test doubles of that
protocol are untouched. A context built without a host answers every call with a typed
`UNAVAILABLE`.

## 3. Request lifecycle, and the thread contract

```
discover -> prepare -> validate -> decide -+-> AUTO ----------------------> dispatch -> record -> serialise
                                           |
                                           +-> CONFIRM -> PREVIEWED -> approve -> dispatch -> record -> serialise
                                                              |
                                                              +-> cancel | invalidate | expire
```

One `run_id` is minted by `prepare` (it is the `ExecutionPlan`'s, so the plan the launcher already
builds is the plan recorded) and carried through every step. A tool call that names a `run_id` it did
not receive from `prepare` is refused (`REJECTED`, `NO_SUCH_RUN`); one from an earlier turn is refused
(`WRONG_TURN`); one that repeats a `run_id` already dispatched returns the original outcome and
starts nothing. **Built** (`domain/run_lifecycle.py`, `RunLedger`): each legal transition is a table
and each absence is pinned by a test; `claim_dispatch` is atomic and answers True to one caller of
forty racing for it.

States: `PREPARED`, `PREVIEWED` (awaiting a person), `APPROVED`, `RUNNING`, `COMPLETED`, `REFUSED`
(the calculator declined: a limit, needs input, needs setup, with its kind), `FAILED`,
`CANCELLED`, `INVALIDATED`, `TIMED_OUT`, and `REJECTED` (the request named no run it may use;
neither of the last two is a ledger state). A preview is not a job; an approved plan is not evidence
of a calculation; **only `COMPLETED` carries a number**, and a `TIMED_OUT` run is still running --
its result will arrive in Results by the normal path, and the model is told so rather than asked
to retry.

**Threads, stated because the tool loop runs on a pool worker.**

* The worker never touches a widget, a dialog or a mutable model. It calls handle methods that are
  safe from any thread and gets immutable values back.
* `run` (an `AUTO` request): the worker posts the request to a `QObject` that lives on the GUI
  thread, through a queued signal, and waits on a `concurrent.futures.Future` with a timeout. On the
  GUI thread the host calls `DescriptorService.run_calculator` -- the normal path -- and
  completes the future from its `CalculationFinished` and `ResultRecorded` subscriptions. The GUI
  thread is never blocked, and the worker is blocked only for a bounded time.
* A `CONFIRM` request returns `AWAITING_APPROVAL` to the model and **the turn ends there**. The
  model is told the preview is on screen and to wait. On `approve` the GUI thread dispatches; when
  the run completes, the outcome is appended to the conversation as a new, system-originated
  tool-result message with its own value snapshot, and the person decides whether to continue. No
  worker waits on an ORCA job, and an arriving result cannot cause a second dispatch.
* Timeout: `AUTO` requests wait up to the policy's resource class (**built**: 15 s for `INSTANT`,
  60 s for `SHORT`, `WAIT_SECONDS` in the host); on expiry the outcome is `TIMED_OUT` as above.
* **Built, and worth saying because it differs from the first sketch:** the worker does not claim
  the run. It posts the request, and the GUI thread claims it inside `_start`, *after* re-checking the
  plan against the live molecule. A claim made on the worker, before the check, would leave a run
  `RUNNING` that must then be voided, and `RUNNING` has no way out but a result. The check is the
  fingerprint of the input the plan was made on and the project it was made in; if either has moved,
  the run is `INVALIDATED` and nothing starts, whether the request came from `run` or from a person's
  Approve.
* **Known limit, built as is:** the bus carries no run id, so a completion is matched to its run by
  (calculator, molecule) and the result by its parameter identity. If a person runs the same
  calculator on the same molecule with *different* settings in the same few milliseconds, their
  "finished" can be taken for the AI's and the outcome reported as a failure. The AI's own result is
  still recorded normally and a later read finds it; nothing is lost, only mis-described.

## 4. Two execution classes

* **Registry-run** (63 calculators): `DescriptorService.run_calculator`, as above. Phase 1 can
  start these.
* **Service-run** (10): never through `compute()`. Phase 1 ships a **preview adapter only**: it
  reads the service's requirements (is the executable configured, what method and basis, which
  inputs it needs, which files it would write) and returns a no-side-effects plan, or the real
  reason it cannot (not configured, no 3D structure). Dispatching one waits for its own adapter and
  confirmed-approval path, in a later phase; until then `describe` marks it `preview_only`.
  **If the preview cannot be made without building the dispatch adapter, the live ORCA-preview
  acceptance test moves with it rather than being claimed early.**

## 5. Execution policy (built in the first PR)

`domain/execution_policy.py` and `domain/builtin_execution_policies.py`. A calculator is
`AUTO` (a model may start it) or `CONFIRM` (a person approves a preview). The class, the external
programs and the effects beyond a stored result are separate fields, because a cheap flag answers
four different questions with one word.

**Measured, not estimated** (`benchmarks/calculator_cost/`, 2026-10-12, three molecules up to 41
heavy atoms). 57 of 72 are `AUTO` (43 instant, 14 short) and 15 need approval. The findings that
shaped it, each of which a default-settings sweep alone would have got wrong:

* every registry calculator ran in under 1.3 s at its defaults -- and **four scale measurably
  with a parameter**: `hbond_vs_ph` is 0.6 s at a 0.5 pH step and 16.7 s at 0.01; molecular dynamics 0.17 s
  at 1,000 steps and 16.6 s at 100,000; Geometry (3D) with `conformer_policy=always` 29.7 s at 200
  conformers against 1.1 s with `never`; the stereoisomer enumerator 1.1 s at a 2,000 cap and 2.9 s at
  10,000. Each carries its measured bound, and a request outside it becomes a preview with the reason,
  not a refusal.
* **alignment is slow on real molecules**: a 41-heavy-atom molecule took 0.6 s aligned to a 13-atom
  reference and **31 s aligned to a 28-atom one**, which then took 46 s with MCS, and 74 to 104 s on
  `Accurate` and 109 to 163 s with both across four runs. `CONFIRM`.
* four calculators only *refused* at their defaults; they were re-run with real inputs.
* what was not measured (ADMET-AI, OPSIN, Markush output size) is filed `CONFIRM` and says so. The
  pkasolver figure is the one the roadmap recorded, cited as such.
* a molecule above 41 heavy atoms, the largest measured, is `CONFIRM` whatever the calculator.

The policy is attached by the composition root and never looked up by id at decision time, so a
plugin that registers under a built-in's id does not inherit its permission; an unclassified plugin
calculator needs approval.

## 6. The turn snapshot, and what "current" means

**A turn is one user message and the assistant's reply to it.** `begin_turn()` runs on the GUI
thread at the moment of Send and captures a `TurnContext`: the molecule's uuid, name and canonical
SMILES; its current input fingerprint for each calculation input; and **the stored result records
themselves** (frozen, so references are values). Every tool call in the turn reads that and nothing
else. `read_results` takes no molecule argument -- the model cannot ask about another molecule, and
selecting one mid-stream changes nothing. A result that completes during the turn does not change
what `read_results` returns; the explicit outcome of a `run` the model requested is returned by
that call, which is the model's own request and not a read of the store.

`SessionResultStore.fresh_results` returns only records whose fingerprint matches, so it is not an
inventory. **Built:** `SessionResultStore.all_results` is the read-only accessor for every retained
record, and `domain/turn_snapshot.py` classifies each one.

**The five states of the first sketch are two axes, and this is a refinement of it:** *freshness*
(`current`, `historical`, `unverifiable`) and *outcome* (`computed`, `refused`, `failed`). A
refusal that no longer matches the structure is a historical refusal, which a single list of five
could not say. `not_run` is the absence of any record and is reported per calculator.

| Freshness | Meaning | Never |
|---|---|---|
| `current` | its input fingerprint equals the snapshot's **and** it is the record the application itself would replay (`fresh_results`), so a superseded method stored beside the current one is not offered as current | |
| `historical` | retained, fingerprint differs (an earlier structure), or a superseded method version | shown beside current as if it still applied |
| `unverifiable` | no fingerprint on the record, or none in the snapshot for its input | called fresh |

| Outcome | Meaning | Never |
|---|---|---|
| `computed` | it produced a result (which may hold no values: that is still a result) | |
| `refused` | the method declined: a limit, a missing input, a missing setup; keeps its kind | read as a low value |
| `failed` | it broke | |
| `not_run` (per calculator) | nothing stored | invented as a stale record |

`read_results` returns current entries by default; the others only when asked for, each carrying
its freshness, and a requested calculator with nothing stored is `not_run` while one with only
not-current records is `only_not_current`. Neither becomes a value.

## 7. Discovery returns runnability, not just existence

`catalog` and `describe` return a `CalculatorCard` built from the registry and its own metadata:
id, name, category and group label, description, tags, support stage and default visibility with the
reason, registry- or service-run, the execution policy, **what this route can do with it now**
(`auto`, `needs_approval`, `preview_only`, `blocked` with the reason), the parameters with kinds,
choices, bounds and defaults, and which are required. A hidden, service-only or unsupported
calculator is never described as immediately runnable.

The search is `domain/calculator_search.py`, the rule the launcher's Find box now uses: every word
of the query must appear in the name, description, heading or tags, case-folded; empty matches all;
a miss is an empty list; order is the browse order. (The launcher changed in the first PR: it used
the whole query as one substring, so "lewis adduct" and "adduct lewis" disagreed.)

## 8. Validation before anything is prepared

**Built** (`domain/calculation_bridge.py`, `validate_parameters`). `prepare` rejects, with a typed
problem naming the parameter and **all of them at once** (a model that fixes one and resubmits to
find the next burns turns): an unknown calculator id; an unknown parameter name; a value of the wrong
kind (a string where a number belongs, a boolean where a number belongs, NaN or infinity); a whole-
number setting given a fraction; a number outside the declared minimum or maximum; a choice that is
not one of `choices`; a boolean that is not a boolean; text over 4,000 characters; a `smiles`
parameter that does not parse; a `required` parameter not given or left at its placeholder (a
density of 0.0 is no density), which is a `needs_input` problem naming what is wanted.

The single translation it makes is a choice's *display label* to its stored code, reported in
`adjustments`, because the stored code is what identifies a result. A value for a switched-off
setting (`enabled_by`) is kept and reported as ignored. Nothing else is corrected: a scientifically
meaningful value is refused, never replaced.

**The normalised parameters are the settings dialog's dict**: every declared parameter in order,
defaults filled in, a float setting stored as a float (`parameters_key` serialises `7` and `7.0`
differently, so an unnormalised `7` would be a different calculation from the dialog's `7.0`). A test
pins that an AI run's `parameters_key` equals the dialog's for the same settings. The motivating
measurement is real: `geometry_analysis` ran with `conformer_policy="lowest_energy"`, which is not one
of its choices, so the calculator cannot be trusted to refuse it.

**A change from the first sketch:** there is no "no conformer" pre-check. `GEOMETRY` means "prefer
real 3D coordinates" and falls back to the drawing, so a molecule without a conformer still has a
fingerprint, and the calculators that need one refuse on their own, with their own words. That refusal
is what a person would get, so it is recorded and passed through (`REFUSED`, with its code and kind).

## 9. The result envelope

**Built (slice 3): `domain/result_envelope.py`.** `envelope_of` serialises one result,
`results_view_envelope` a turn's whole read and `outcome_envelope` a run's outcome; `Caps` and `CAP_STEPS`
are the size steps `plugins/ai_assistant/bridge.py::bounded_json` walks down until a reply fits
`REPLY_BUDGET`, so a reply is shortened by dropping rows and never by dropping a unit or a caveat, and says
`shortened_for_length` when it did. `tests/test_result_envelope.py` walks every supported kind. The design:

One serialiser, type-aware, in the host layer. Every number the model receives carries: result id
and display name; method and version; the normalised parameters; the input fingerprint and which
representation it describes (drawing, a named conformer, a microspecies at a pH); units, basis or
applicability domain; status (including refusal kind) and freshness state; the caveats; and for
per-atom data the atom-index space. For a result a service ran (an ORCA job has no registry dialog dict)
the parameters are the job's calculation type, method and basis, charge and multiplicity, stamped from its
submission snapshot (`domain.common.RUN_SETTINGS`); they are provenance, never part of the result's identity,
so the store key does not move. A summary says it is a summary and names how to read the whole
thing. A result kind with no serialiser is reported `unsupported`; it is not forced through a
generic dict. The set of supported kinds is explicit (`PerAtomDataset`, `ReportResult`/`StructureReport`,
`AlertResult`, `SpectrumResult`, `PhCurveResult`, `StructureSetResult`, `TrajectoryResult`), and a
test walks every kind the bridge claims and asserts each number has its metadata.

## 10. Recording, consent state and the system prompt

An AI-requested run is recorded through the normal path, so it appears in Results like any other.
**Built (slice 3): the system prompt no longer says the assistant cannot modify the project.** It says
what the five tools do, that a preview waits for the person and the assistant cannot approve it, that a
run is recorded in the project, and that no number is stated that a tool did not return. The alternative (a temporary,
per-conversation result) was rejected: it would show the model a number the person cannot see, and
the two models must never be mixed. A visible ledger lists what the assistant proposed, ran and was
refused, with molecule, parameters and state (built: a wrapping list under the cards, one row per request,
updated as the run moves). Tool output is sent to the configured provider on the next request, so a remote
provider sees calculator results; the panel says so (built: `AIPrivacyNote`, which names the provider). **Reading a score (derived scores slice 4a) sends its name and formula, which are a person's own text, too; the owner and note are never sent, and the note says so.**
The outcome of a run the person approved reaches the model as a note on the NEXT message, never as a
fabricated tool result.

## 11. Acceptance, and what is honestly out of reach until later

Phase 1 is accepted when: the handle exposes none of the container, the bus or the window; search
returns only registered ids; a turn's reads are unaffected by a selection or a result changing
mid-stream; all five states are tested separately; parameters are validated against the real
definitions; the approval path starts nothing without a GUI-side action, cannot be forged or replayed
by a fake provider, is single-dispatch, and cancel leaves nothing running; envelopes carry their
provenance.

The live run (a tool-capable provider, with the sequence **tool call received, preview prepared, no
job started, confirmation awaited** captured) is **not done**: the service preview adapter it waited on is
built, but it needs a provider key (done since on a local model and on the Claude CLI, sections 24 and 25). Every
check so far, including `benchmarks/visual/ai_assistant_tools.json`, used a scripted provider, which proves
everything around a model (the turn freeze, the loop on its worker thread, the host, the cards and their
real buttons, the notes) and nothing about whether a real model calls the tools well. Giving the CLI
provider a tool protocol followed in section 25.

## 12. Slices

1. **Built (#307).** Execution policy and its measurements; the shared calculator search; this record.
2. **Built.** `app/calculation_host.py`, the plugin handle (`context.calculations`), the turn snapshot,
   `SessionResultStore.all_results`, parameter validation, the run ledger,
   `catalog`/`describe`/`read_results`/`prepare`/`run` for registry calculators, and
   approve/cancel on the host. Verified three ways: 134 unit tests across five files, a 15-run flakiness
   check of the threaded ones, and `benchmarks/visual/ai_bridge_run.json`, which drives the real
   window from a real worker thread (13 assertions). **Not in this slice:** the serialiser, any tool,
   the panel's consent UI.
3. **Built (this PR).** `domain/result_envelope.py` (51 tests); `plugins/ai_assistant/bridge.py` and
   `calculation_tools.py` (`find_calculators`, `list_goals`, `describe_calculator`, `read_results`, `run_calculator`) with
   argument validation in `tools.py`; the panel's preview card, Approve and Cancel (through
   `context.calculation_approvals`, which a tool is never given), ledger, status, privacy note and the
   notes that go with the next message (30 tests); the service preview adapter, so an ORCA or Vina
   calculator is DESCRIBED (what it needs, whether this machine is ready, an "Open" button for the panel
   that owns it) and nothing is started; the "Explain Stored Results" menu entry; and `list_goals`, the goal
   wizard's question-to-calculators table as read-only knowledge (section 14). Verified by
   `benchmarks/visual/ai_assistant_tools.json` against the real window (14 assertions), which found two
   defects no unit test could (`docs/LESSONS.md`, the plugin-panel entry). **Not done at that time:** the live provider run (done on a local model, section 24).

4. **Built (2026-10-30): reading the ORCA runs** (`read_quantum_runs`, section 15). The dispatch adapter that lets a person's Approve start an ORCA job is the slice after it and is not built.

## 13. Decisions most worth challenging

1. **Approval-gated work ends the turn** instead of the worker waiting. It makes ORCA safe and
   simple, and it makes the assistant unable to chain "run it, then explain it" inside one turn.
   The cost is one more message from the person.
2. **The size ceiling is the largest molecule measured (41 heavy atoms), not a round number.** It
   sends many real drug molecules to approval. The remedy is a bigger measured panel, not a bigger
   number.
3. **Sidecar calculators (pKa and relatives) are `AUTO`** on the strength of the roadmap's recorded
   3 s cold call. They start a local interpreter. If that is more than "cheap" should mean, move them
   to `CONFIRM`; it is one line each in `builtin_execution_policies.py`.
4. **A stored AI-run result appears in Results**, so the model can leave the project changed. The
   alternative is ruled out above, but the consequence is real.
5. **The capability reaches plugins through `PluginManager`, not the `UIRegistry` protocol.** It
   keeps the protocol's test doubles working; it also means a second front end would pass a host
   explicitly.

## 15. Reading the quantum-chemistry runs (2026-10-30; `domain/quantum_run_snapshot.py`, `result_envelope.run_envelope`, the `read_quantum_runs` tool)

**What was missing, measured by reading the code and not assumed.** An ORCA job leaves its numbers in TWO places. Its descriptors and per-atom datasets are filed in the general result store (`QuantumChemistryService._record_descriptors`), so `read_results` already offers an SCF energy with its method and basis. Everything else is only in the run history (`QuantumChemistryRunStore`): a job that FAILED or was CANCELLED (there is no result to file), the warnings a finished job came back with, a spectrum, a vibrational analysis, and which of several runs at different methods a number came from. The assistant could see none of that, so "did my NMR job finish?" and "why is there no IR?" had no answer. The first sketch of this slice said the assistant could not see any ORCA result; that was wrong, and the paragraph above is what is true.

**Decisions.**
* **A run is frozen with the turn** like a result: `begin_turn` classifies the molecule's runs against the same fingerprints (`TurnContext.runs`), and a job that ends while the reply streams changes nothing it was told. `RunEntry` copies the scalar fields and holds the frozen result objects, because `QuantumChemistryRun` itself is mutable.
* **Freshness is the result's axis.** `current` when the input fingerprint equals the turn's for the same kind of input, `historical` when it differs, `unverifiable` when there is nothing to compare it with. The turn holds fingerprints for the drawing and the stored conformer only, so an ENSEMBLE run is `unverifiable` and says so, never current by guess.
* **Two levels, because a header is never dropped and numbers are large.** With no arguments the tool lists the CURRENT runs as headers (calculation, method and basis, charge and multiplicity, how it ended, warnings, and each output with its status and names), no numbers, at most 10, newest first; the others are counted. With `run_ids` it returns those runs with their numbers, through the serialisers a stored result of that kind uses (`result_envelope.data_of`, factored out of `envelope_of` so there is one), **at most three at a time**: measured against the 12,000-character reply budget, ten long analyses asked for by id came to 14,193 characters at the smallest detail step, because every run carries a header. The reply says how many it left out.
* **A failed or cancelled run has no numbers even if asked for,** and an output the run records as not produced, inapplicable or failed says that and holds no value.
* **An infrared analysis is its modes.** A vibrational spectrum is a `SpectrumResult` whose per-atom `values` are empty on purpose, so the serialiser that tells a per-atom spectrum told it as "0 peaks". It now has its own branch (`wavenumber_cm1`, `ir_intensity_km_mol`, `character`, the count of imaginary modes and the warning), for a stored result as well as for a run.
* **What is never sent:** the structure ORCA was given (`input_molblock`), the wavefunction cache key, ORCA's own output. A run's warnings are the application's own sentences, bounded by the caps.
* **A kind with no serialiser** (the tautomer bundles, a Boltzmann ensemble's extra outputs) is named `unsupported` and its numbers are not offered, as for a stored result.
* **The tool starts nothing and cannot:** `ToolBridge.read_quantum_runs` reads the turn and needs no host. (It said a person starts ORCA from the Quantum Chemistry panel until section 17: a model can now ASK for a job with `run_calculator`, and still cannot stop or approve one.)

**Not here: dispatch.** Letting a person's Approve start a job needs the panel's request-building (conformer resolution, the open-shell Fukui refusal, ensemble averaging, the LED cost question and the panel's own pending state) in one place that both the Run button and the assistant call. **That extraction is built (2026-10-30, `chem/quantum_run_request.py`, section 16)**, and the card and its Approve that use it are section 17.

Tested by `tests/test_quantum_run_snapshot.py` (freshness, outcome, frozen, reading, the envelope, with the real provider's reading of a real single-point and a real frequency output) and `tests/test_ai_assistant_quantum_runs.py` (the real host, the real plugin and tool loop, the budget), driven by `benchmarks/visual/ai_quantum_runs.json`.

## 16. One place for "may this be run, and with what" (2026-10-30; `chem/quantum_run_request.py`)

**Why it came before any card.** An approved ORCA job has to be checked by exactly the rules the Run button is: the same refusals in the same order, the same conformer, the same fingerprint, the same arguments to the service. A host that called `QuantumChemistryService.request_calculation` itself would be a second set of rules, and the first time they disagreed an approved job would run on a structure the button would have refused. The button's rules lived in one 125-line handler (`_on_run_clicked`) that read widgets, so nothing else could ask the question.

**What moved.** `RunChoice` is what was asked for as data; `prepare_run(engine, molecule, choice)` applies every rule and returns a `PreparedRun` or a `RunRefusal` carrying the sentence a person is shown; `start(service, prepared)` hands it to the service. The refusals are in the order the handler made them (a molecule, a conformer, a usable one, a method, a Fukui restriction, an average that resolves). The helpers only the handler used (`_chosen_conformer_note`, `_chosen_conformer`, `_slot_of`) moved with it. The panel keeps what is its own: reading its widgets (`_run_choice`), the cost dialog (the one decision that is a person's and not a rule's), and the bookkeeping its result handlers read (`_begin_pending`: which molecule it waits for, what was submitted, a clean slate).

**How it was held to behaviour.** Before the move, the handler's branches were pinned through the real panel with a service double that records what it is handed (`tests/test_quantum_run_button.py`, 16 tests: no molecule, no conformer, a flat conformer, no method, an open-shell Fukui run, a Fukui average, an average with an unusable member, a declined and an accepted cost, the exact arguments of a single run and of an average, the solvent in the header, the panel waiting afterwards, the conformer note). Most of those branches had no test. They pass on the handler as it was and on the shared function that replaced it. The function itself is tested directly (`tests/test_quantum_run_request.py`).

**Not changed:** a single line of what the button does. **Not here:** the card, the approval, and what the assistant is told afterwards (section 17).

## 17. Asking for an ORCA job, and a person approving it (2026-10-30; `domain/quantum_dispatch.py`, `CalculationHost._prepare_quantum`, `QuantumChemistryPanel.start_assistant_run`)

**What it is.** `run_calculator` on `orca.sp`, `orca.opt`, `orca.opt_freq`, `orca.nmr`, `orca.nmr_coupling`, `orca.delta_scf`, `orca.led` or (section 18) `orca.proton_affinity` now leaves a card (the same `_PreviewCard` a registry calculator that needs approval gets) instead of "run it from its panel". The card shows the molecule, the settings (calculation, method and basis, charge, multiplicity), that it runs on the conformer every calculation uses by the Run button's own rules, and what it will cost. **Approve is the only thing that starts ORCA, and a model has no call that presses it**: the tool-facing handle has no `approve`, no `cancel` and no way to reach the object that has them, as for every card. The model is told how the job ended with the user's next message, and reads the result with `read_quantum_runs`.

**Which calculators, and why only those.** `quantum_dispatch.STARTABLE` is the table. A calculator is in it only if it is ONE ORCA job whose whole description is the three settings the card hands over. Proton affinity and bond dissociation each ask a question of their own in a dialog (which site, which bond), the tautomer runs enumerate their own jobs, and Fukui is experimental and hidden by default; a model is told of those as "run from its own panel" exactly as before. `tests/test_quantum_dispatch.py` holds the table to the registry: every entry is a registered ORCA job, takes exactly `charge`, `multiplicity` and `method_basis`, and asks a person; and every other ORCA type the panel offers must be a decision (the only one left out is `orca.fukui`), so a new type is chosen about and not forgotten. A card promises an approval only where the host can start one (`route_of(definition, startable)`): with no panel wired (a headless run, a test) those calculators read `preview_only` as before.

**The card is drawn from the frozen turn; the rules run at Approve.** `prepare` runs on the provider's worker, where the live molecule is not the thread's to read, so `_prepare_quantum` checks what the turn and the registry can say: a structure, a conformer, the ORCA program (`NOT_READY`, saying where to set it up), the settings (the same `validate_parameters` as every request), and for an interaction breakdown the structure being two species and what it would cost (`led_cost_of_smiles`, counted with the hydrogens ORCA is given). The rules that need the molecule are the Run button's (`prepare_run`), applied by the panel when Approve is pressed, on the molecule as it is then.

**The panel starts it, not the host.** `CalculationHost` decides nothing about an ORCA job. It hands the settings to `QuantumStarter.start_assistant_run`, which the window wires to the Quantum Chemistry panel (`MainWindow`: `set_quantum_starter`). The panel applies `prepare_run`, keeps the bookkeeping its result handlers read (`_begin_pending`), follows the job by selecting its molecule, and hands the service the same arguments the button does (`tests/test_quantum_start_assistant_run.py` compares them with a pressed Run). So the job shows in that panel, is cancelled by its Cancel button and lands in Results like one a person started; the panel can run one job at a time, and a second request while it is busy is refused in words, not queued. The cost question (`COSTLY_CALC_TYPES`, today the LED job) is the card: it showed the estimate and Approve accepted it, so the dialog is not shown again, and only the structure's own refusals (two partners, not interpenetrating: `review_cost`) remain. The panel's own dialog now reads the same review (`review_led`), with the same boxes.

**The plan is bound to the drawing as well as the conformer.** Found by a test written to say "an edit withdraws the card": the stored conformer keeps its fingerprint when the drawing is edited, so binding the card to the conformer alone let it survive an edit that makes it describe a molecule no longer drawn. `Preparation.drawing_fingerprint` records the drawing, `_why_void` compares it, and the panel compares the conformer: a card for a structure that has changed is `INVALIDATED` and hands nothing over.

**How it ends.** Nothing waits for ORCA. The ledger's run is `RUNNING` from Approve until ORCA's run record arrives (`QuantumChemistryRunCompleted`, matched by molecule, calculation type and the conformer's fingerprint; there is one job per molecule), then `COMPLETED` (with warnings noted), `FAILED` or `CANCELLED`. A refusal (the panel's sentence) or a failure the service publishes from inside the hand-over (no ORCA, a second job for the molecule) ends it at once as `REFUSED` or `FAILED`. A failed state of a job that is already going is left to its run record. The outcome message is the application's own words and a pointer to `read_quantum_runs`; it holds no number. `RUNNING -> CANCELLED` is a legal ledger move for exactly this (a job stopped in its own panel), and `RunLedger.cancel` still refuses a run that is running: only `finish` can end one cancelled.

**What was deliberately not done.** Solvent (the panel's CPCM box) is not a card setting: no ORCA calculator declares it, and a setting a card cannot show is one a person cannot approve. Choosing a conformer is not either: the card says it runs on the one every calculation uses. A job started by a card is not cancellable from the card once approved; the panel's Cancel and the Jobs panel are where that is done.

Tested by `tests/test_quantum_dispatch.py`, `tests/test_calculation_host_orca.py` (prepare, approve, every way it ends), `tests/test_quantum_start_assistant_run.py` (the panel half), `tests/test_ai_assistant_orca_dispatch.py` (the card, the ledger and the note, through the real tool loop), and driven on real ORCA in the real window by `benchmarks/visual/ai_orca_dispatch.json`.

## 18. Proton affinity: a card for a fixed protocol (2026-10-31; `FIXED_PROTOCOL`, `chem/quantum_run_request.prepare_proton_affinity`)

**What differs from section 17.** `orca.proton_affinity` has nothing to choose (the benchmarked protocol is the only one, so its single `method_basis` choice only names it), runs on the DRAWING (every structure of the base and of each conjugate acid is embedded fresh) and needs no stored conformer. So the card states the base, how many ORCA geometry optimizations with frequencies that is, and whether the benchmark measured it; Approve is the acceptance of that cost.

**The button's rules moved first, as in step 1.** `_on_proton_affinity_clicked` held them inline (the structure check, the scope refusal, the job count, the question). They are `prepare_proton_affinity` / `prepare_proton_affinity_for` / `PreparedProtonAffinity.question` / `start_proton_affinity`, and the button reads them back with the same dialog and the same bookkeeping (`_begin_proton_affinity`); the 11 tests of `tests/test_proton_affinity_panel.py` pass unchanged, so the move changed nothing the button does. The scope check needs only a SMILES, so unlike an ordinary job it is made in full when the card is prepared: a base the protocol cannot compute (a charged one, say) gets its reason and no card.

**What is bound to what.** The card is bound to the drawing fingerprint and nothing else (`calculation_input` is `drawing`); the panel recomputes it at Approve and refuses a drawing edited since. The run ends on the run record, matched by calculation type `proton_affinity`, which is how `QuantumChemistryService._new_proton_affinity_run` records it.

**A correction made on the way.** The preview of a service-run calculator listed "a 3D conformer" as a requirement for proton affinity, bond dissociation and the tautomer runs, though each says it needs none; those three no longer list it.

**Still not here:** the tautomer runs (they enumerate their own jobs) and Fukui (experimental, hidden by default). Bond dissociation followed, in section 19.

Tested by `tests/test_calculation_host_orca.py`, `tests/test_quantum_start_assistant_run.py` and `tests/test_ai_assistant_orca_dispatch.py`, driven on real ORCA (ammonia) by `benchmarks/visual/ai_proton_affinity_dispatch.json`.

## 19. Bond dissociation: a card for a fixed protocol with one choice (2026-10-31; `chem/quantum_run_request.prepare_bond_dissociation`)

**What differs from section 18.** `orca.bond_dissociation_enthalpy` is a fixed protocol like proton affinity (the benchmarked method is the only one, it runs on the drawing, every structure is embedded fresh, no stored conformer), but it has ONE choice: which X-H bonds to compute, each costing a radical optimization per conformer. The button asks it in a dialog. A card cannot ask, so it states a default: the dialog's own, every bond class up to the most one run takes (`bond_dissociation.MAX_BONDS`, six); past six, a heteroatom X-H (O-H, N-H, S-H) is kept before a C-H (`bond_dissociation.default_bond_atoms`, which the dialog ticks and the card states), in the order the dialog shows them.

**Why not "the weakest bond".** That was the first proposal, and it cannot be done: which bond is the weakest is what the calculation finds, so there is nothing to pre-select before it runs. The default is every class instead, which is what finds it. The result still states the weakest bond computed and every bond's own value.

**What the card says.** The bonds it would compute, in the dialog's wording; the number of ORCA jobs (the hydrogen atom, the molecule and a radical per bond); whether the molecule is outside what the benchmark measured; and, when there are more than six classes, the ones it LEAVES OUT and that the Quantum Chemistry panel's Bond dissociation button is where to choose them (a seven-class molecule such as hexanol leaves out one C-H class; the card says so and does not hide it). `PreparedBondDissociation.card_text` is the card's text, `question` the dialog's, and the dialog's own wording is unchanged.

**The button's rules moved first, as in sections 16 and 18.** `bond_choices`, `prepare_bond_dissociation(smiles, atoms=None)`, `prepare_bond_dissociation_for` and `start_bond_dissociation` hold the structure check, the scope refusal, the job count and the question; the button keeps its dialog, its threshold (`_BOND_DISSOCIATION_CONFIRM_ABOVE`, which a test lowers for one panel) and its bookkeeping (`_begin_bond_dissociation`), and the 16 tests of `tests/test_bond_dissociation_panel.py` pass unchanged.

**What is bound to what.** As for proton affinity: the card is bound to the drawing fingerprint (`calculation_input` is `drawing`), and the bonds follow from the drawing, so they cannot differ at Approve while the fingerprint is the same. The run ends on its run record, matched by calculation type `bond_dissociation`.

**Still not here:** a choice of bonds on the card (a model cannot ask for a particular bond; a person who wants one starts it from the panel) and Fukui. The tautomer distribution followed, in section 20.

Tested by `tests/test_quantum_run_request.py`, `tests/test_calculation_host_orca.py`, `tests/test_quantum_start_assistant_run.py` and `tests/test_ai_assistant_orca_dispatch.py`, driven on real ORCA (water) by `benchmarks/visual/ai_bond_dissociation_dispatch.json`.

## 20. Tautomer distribution: the three settings, run on the drawing, with the jobs its enumeration gives (2026-10-31; `chem/quantum_run_request.prepare_tautomers`)

**What differs from sections 17 and 18.** `orca.tautomer_distribution` takes the three settings of an ordinary job (charge, multiplicity, method and basis), so a card states them as the single-job cards do, but it runs on the DRAWING, needs no stored conformer, and how many ORCA jobs it is depends on an enumeration: every tautomer RDKit reaches, each tautomer's stereoisomers, and the lowest distinct conformers of each (`generate_tautomer_candidates`). `RUNS_ON_DRAWING` in `domain/quantum_dispatch.py` is the set that run on the drawing (the two fixed protocols and this), and `FIXED_PROTOCOL` stays the settings-free ones.

**The card states the count, and the count is the run's.** The candidates are enumerated and embedded from the drawing's canonical SMILES with every seed fixed, at the card (on the worker thread, seconds) and again at Approve, so the same SMILES is the same jobs; `tests/test_quantum_run_request.py` holds it equal to what the button's molblock gives on three molecules. The text is `PreparedTautomers.question` (the job count, the tautomers and stereoisomers, the conformer search, and, when it applies, that a tautomer over the stereoisomer cap or a stereoisomer over the conformer cap makes the result incomplete with no population percentages), and the card adds that the conformer search is the default one.

**One choice left to the panel: the conformer search.** The button has a "Full ORCA conformers" box (every retained sampled conformer instead of the lowest distinct ones). It is a different scientific model, a setting read from a widget, and a card cannot state a widget; so a card uses the default search whatever the box says and names the box as where to choose the other. `tests/test_quantum_start_assistant_run.py` holds that.

**The button's rules moved first, as before.** `PreparedTautomers` (jobs, what they stand for, `asks_cost`, `question`, `queued_text`), `tautomers_prepared`, `start_tautomer_distribution` and `_begin_tautomer_distribution` are the button's own, and its 16 tests pass unchanged. They patch `generate_tautomer_candidates` and `CONFIRMATION_THRESHOLD` on the panel module, so the button keeps calling those names itself and the shared object is built from what it generated.

**What is bound to what.** The drawing fingerprint, as for proton affinity, binds the card. **The run record is different:** the service writes a tautomer-distribution record with a BLANK input fingerprint and input kind (its input is the whole set of candidates, and the outcome carries its own), so the host matches its completion by molecule and calculation type alone (`_on_quantum_run_completed`; the service runs one job per molecule), and `read_quantum_runs` reports the run's freshness as `unverifiable`, listed only with `include_not_current` or by its run id, which the note to the model names. The first drive on real ORCA found this: the job ran and nothing told the assistant, because a unit test's run record had been given a fingerprint the real service never writes.

**Still not here:** Fukui (experimental, hidden by default). The tautomer NMR step, which starts from a finished distribution, followed in section 22, and Fukui in section 23.

Tested by `tests/test_quantum_run_request.py`, `tests/test_calculation_host_orca.py`, `tests/test_quantum_start_assistant_run.py` and `tests/test_ai_assistant_orca_dispatch.py`, driven on real ORCA (acetone) by `benchmarks/visual/ai_tautomer_dispatch.json`.

## 21. Stopping a running job from the assistant's panel (2026-11-01; `CalculationHost.stop`, `PluginCalculationApprovals.stop`)

**What it is.** An ORCA job a person approved ran for minutes or hours with no control in the assistant's panel: the card went at Approve, and the only way to stop the job was the Quantum Chemistry panel's Cancel button. Approving an ORCA job now replaces the card with a **running card** (`_RunningCard`: what is running and a **Stop job** button) that stays until the run ends, whichever way. It starts nothing and decides nothing.

**It is a request to stop, and the run ends as every other run does.** `CalculationHost.stop(run_id)` is a GUI-thread call that finds the molecule the run holds, and asks the panel (`QuantumStarter.cancel_assistant_run`, which makes the service call the panel's own Cancel button makes). It does not end the run: ORCA's run record arrives with its CANCELLED status and `_on_quantum_run_completed` settles it, so the ledger, the note to the model (`ended 'cancelled'`, "a person stopped it", no numbers) and the stored run all say one thing and cannot disagree. `stop` is not `cancel`: `cancel` declines a preview that has not started and still refuses a running run. A run that is not running, whose job has ended, that holds no ORCA job (a registry calculator cannot be stopped midway), or whose panel has nothing active for the molecule is not stoppable: `stop` answers False and the card says so and gives the button back.

**Who may press it.** `stop` is on the approvals handle (`context.calculation_approvals`), which a tool is never given, as `approve` and `cancel` are; `tests/test_ai_assistant_orca_dispatch.py` holds that the tools' handle and the bridge have no `stop` and no `cancel_assistant_run`, and `tests/test_plugin_calculations.py` holds the approvals face to exactly its calls.

Tested by `tests/test_calculation_host_orca.py`, `tests/test_ai_assistant_orca_dispatch.py` and `tests/test_quantum_start_assistant_run.py`.

## 22. Tautomer NMR: a card bound to a stored run (2026-11-01; `chem/quantum_run_request.prepare_tautomer_nmr`)

**What differs.** `orca.tautomer_nmr` does not start from a structure. It runs NMR on the geometries a FINISHED tautomer distribution optimized, one ORCA job per tautomer (the representative conformer), so its card is bound to a stored run and the jobs are the tautomers that run holds. It is a registered calculator (EXPERIMENTAL and hidden by default, like its parent, with an explainer in `docs/explainers/nmr_tautomers.md`) so that `run_calculator` can name it; its parameters are the three settings and `distribution_run_id` (blank: the newest finished distribution). `quantum_dispatch.FROM_A_STORED_RUN` is the set, and it is also in `RUNS_ON_DRAWING`: it needs no conformer and a drawing edited after the card withdraws it.

**The card is drawn from the frozen turn.** The turn already carries the molecule's runs with their outputs (`TurnContext.runs`), so `CalculationHost._tautomer_nmr_of` reads the distribution from there on the worker thread: the newest run of type `tautomer_distribution` that finished and holds a result, or the one named. A run that failed, was cancelled or holds no result is not one; a named run that is not one of the molecule's finished distributions is refused by name; with none, the problem says to run `orca.tautomer_distribution` first (`NEEDS_INPUT`). The card states the run, the tautomers and the job count (`PreparedTautomerNmr.card_text`), that it takes the representative conformer of each tautomer (the Tautomer NMR button's averaging box chooses every conformer), what it leaves out and why, and, as the button's own question does, that a missing cached reference for the method stops the run at its first result. The run id it resolved is written into the preparation's parameters, so Approve hands over exactly what the card showed.

**Approving.** `RunChoice.source_run_id` carries the run to the panel, whose `_start_assistant_tautomer_nmr` looks it up again in the project's history (a distribution that has gone, or holds nothing, starts nothing), checks the drawing, and runs the same rules and bookkeeping as the button (`_begin_tautomer_nmr`, shared). The NMR run record carries no fingerprint, like the distribution's, so the host ends the run by molecule and calculation type (`tautomer_nmr`).

**What it does not do.** It never takes every conformer (a setting read from a widget, stated on the card), and it does not check that a reference is cached before the card: the button does not either, and the card says so.

Tested by `tests/test_tautomer_nmr_card.py` (the rules, the host and the panel), `tests/test_quantum_dispatch.py`, and the button's own `tests/test_tautomer_nmr_panel.py` unchanged; driven on real ORCA (acetaldehyde) by `benchmarks/visual/ai_tautomer_nmr_dispatch.json`.

## 23. Fukui functions: an experimental calculation a card states as one (2026-11-02; `chem/quantum_run_request.prepare_fukui`)

**What differs.** `orca.fukui` is one calculation type of the Run button, so it joined `STARTABLE` with the same three settings and the same hand-over; what it needed was a card that tells the truth about a job that is not one single point. It is one compound ORCA input of up to a dozen jobs (the neutral, the cation and the anion, extra starts of an anionic state at a basis with diffuse functions, and three more cation jobs that look for other states of the cation), so `prepare_fukui` counts them with the functions the engine writes its input from (`plan_fukui`, `searchable_holes`) under the two settings the run will read (`QuantumChemistryService.fukui_options`, read-only: `FUKUI_ANION_F_PLUS` and `FUKUI_CATION_SEARCH`). The card and the run agree on the jobs by construction, and a person who changes a setting between the card and Approve has changed the run, which the card says it follows.

**What the card says.** The job count and the method; that the states are vertical (at the geometry supplied); the cation search and its cost (about 2.5 times a run without it, measured in the explainer), or why it was not run for this species; for an anion, that its f+ comes from a dianion no basis set binds in the gas phase and what happens if that gives nothing; and the STAGE, in the registry's own words: experimental, not validated, with the two preregistered checks it failed. A person approving it is approving a calculation that did not pass its checks, and the card is where that is said. The calculator stays EXPERIMENTAL and hidden by default; being askable by the assistant does not change either.

**What it refuses before a card exists.** An open-shell request (`chem.fukui.open_shell_message`, the panel's own words) and an electron count that cannot be paired, which ORCA would otherwise reject after the job was queued. Conformer averaging is not a card setting (a card never averages), so its refusal stays the button's alone.

**Not changed:** a line of what the Run button does for Fukui, or of the per-atom results the run files. Tested by `tests/test_fukui_card.py` (the job counts, the card text, the settings it follows, the refusals, the hand-over) and, for the panel, `tests/test_quantum_start_assistant_run.py`; driven on real ORCA (water) by `benchmarks/visual/ai_fukui_dispatch.json`. The two drive scripts that used `orca.fukui` as their example of a calculator that is only described now use `docking.vina`.

## 24. The first live run, on a local model (2026-11-02; `benchmarks/visual/ai_live_ollama.json`)

**What was run.** The real assistant panel's Send, the real tool loop and the real host, with Ollama's `qwen2.5:14b` instead of a scripted provider (the drive step `ai_send` takes `"live": {"provider": "ollama", "model": "qwen2.5:14b"}`; nothing is written to the plugin's settings, every request and reply is recorded and logged). The prompt was "Run a single-point energy calculation on this molecule with ORCA at B3LYP def2-SVP." on water. No API key and no API cost; ORCA was not started, because the acceptance sequence ends at the card (**tool call received, preview prepared, no job started, confirmation awaited**).

**What it found.** At first, nothing worked, for three reasons that no scripted provider could have shown:
- **The model drifted into Thai** in the middle of the reply (and again after the first refusal). Ollama gave the model an 8,192-token context and truncated nothing (the server log says so), but the first request is already about 4,200 tokens (the system prompt and the tool schemas), and nothing in it said which language to answer in.
- **The model invented settings.** Called with the server's default temperature (0.8 on Ollama), it sent `run_calculator` for `orca.sp` with about seventy made-up parameters (IRC options and so on) in the first run and two or four in the later ones.
- **The bridge held.** Every one of those calls was refused with the settings `orca.sp` takes (`unknown_parameter`, then `not_a_choice` naming the six allowed method and basis strings), nothing was started, and the refusal text is what let a model recover.

**What changed.** The system prompt says to reply in the language the user writes in, and the Ollama provider asks for a temperature of 0.2 (`OpenAICompatibleProvider(temperature=...)`; the OpenAI provider sends none). With both, the same run: the model answered in English, was refused three times (unknown settings, then a lower-case method string, then it corrected), reached `awaiting_approval`, and told the user the calculation was waiting for their approval. VERDICT PASS, 3 of 3 assertions.

**What this does and does not establish.** One live model, one prompt, three runs. It shows the loop, the validation messages and the card work with a real model, and that a local 14B model can use them after refusals. It does NOT show which of the two changes fixed the drift (they were made together), how reliably a model of this size does it, or anything about a larger or a cloud model. A weak model cannot do harm here, since a card does nothing until a person approves it, but it can be slow (the first reply took 2 minutes 46 seconds when it wrote seventy settings) and it needed several tries. The Claude CLI took no tools at that point and followed in section 25; the Cursor CLI is not tried.

## 25. The Claude CLI takes the tools too (2026-11-02; `ClaudeCLIProvider`, `plugins/ai_assistant/providers.py`)

**What it is.** `claude_cli` now has `supports_tools = True`, so the assistant can run its real tool loop on a Claude subscription login, with no API key and no API credits (each call counts against the plan's limits instead). The CLI has no tool-calling API for the application's tools, so they are offered through a written protocol: the system prompt says how to ask for a tool (one fenced `tool_calls` block holding a JSON list of `{"name", "input"}`, then stop) and lists each tool with its schema; `_parse_cli_reply` reads the FIRST block into the same `ToolCall`s every provider returns; the panel's loop runs them exactly as it runs any provider's, so the turn freeze, the approval cards and the regulatory gate are where they were. The transcript shows the model its own earlier blocks and each 'Tool result'. The CLI's own tools stay off (`--tools ""`) and it runs from a scratch directory.

**Two things measured first.**
- **Context.** A one-word prompt through `claude -p` created **60,075** prompt tokens (the person's own CLAUDE.md files, skills and MCP lists, none of it ours and all of it counted against their plan). `--setting-sources ""`, `--disable-slash-commands`, `--strict-mcp-config` and `--no-chrome` bring it to **1,090** with the login still working. They are on both modes now, so the plain-text path also stopped sending the person's Claude Code context to the model. `--bare` would shrink it further but never reads the subscription login, so it is not used.
- **Which protocol.** Three designs were tried against the real panel prompt before one held. `--json-schema` structured output made the model call the panel's tools as native functions first (the prompt says "use find_calculators ..."), get "No such tool available" and answer in prose: **a tool call in 1 of 3 calls**, even with an example. Reading the CLI's event stream for the model's own tool-use turn found none (the tool is not defined there): the model wrote text pseudo-calls, and once a result it invented. **A plain-text reply with one fenced block gave a block in 5 of 5 calls**, one turn each (about 5 seconds), nothing after the block; the parser takes only the first block, so an invented result after it is discarded.

**Failure behaviour.** A reply with no block is an answer. A block that is not valid JSON, not a list, or names only tools that are not offered is shown to the user as written, never dropped; a call to a tool that is not offered is not run and the others in the block are. A non-zero exit is the provider's error, as before.

**What was run.** `benchmarks/visual/ai_live_claude_cli.json`: the same acceptance sequence as the Ollama run (section 24), through the real panel with the real tools. The model described `orca.sp`, requested it with valid settings on its first try, got `awaiting_approval` and told the user the calculation was waiting for approval; nothing started. VERDICT PASS, 3 of 3, three model steps in about 15 seconds. **One model, one prompt**: it does not show how reliable the protocol is over many questions, or with a long conversation. The Cursor CLI followed in section 26.

## 26. The Cursor CLI, a coding agent used as a chat backend (2026-11-02; `CursorCLIProvider`, `tools/check_cursor_cli_isolation.py`)

**What it is.** `cursor_cli` runs the assistant on the person's Cursor login (`cursor-agent`, no API key; calls count against the Cursor plan, and a model's cost differs, which is why the default is whatever Cursor is configured to use). It takes this application's tools through the SAME written protocol as the Claude CLI (section 25): the same system prompt, the same transcript, the same parser, the first fenced block wins. What differs is the command: `-p --output-format text --mode ask --trust`, no system-prompt option (so the system prompt and the conversation travel together on stdin, after a line saying its own tools are disabled), and a throwaway working directory.

**The difference that matters: its own tools cannot be switched off.** The Claude CLI has `--tools ""`; Cursor's print mode "has access to all tools, including write and shell", and the Windows sandbox flag fails ("requires macOS or Linux"). So before building on it, the question was whether the agent, in its read-only `--mode ask`, could reach the person's files. **It could**: asked to read a file OUTSIDE its working directory it quoted it. A permissions file in the scratch directory (`.cursor/cli.json`, `_CURSOR_DENY`: Read, Write, Shell, WebFetch and Mcp) made the same request refused. A **control run** without the file (`tools/check_cursor_cli_isolation.py --without-permissions`) reads the file and the run with it does not, so the check can detect a leak and the file is what stops this one.

**What was NOT shown.** A shell command and a write were refused with or without the file: read-only `ask` mode refuses them, and on the machine this was measured on a user `preToolUse` hook also sits on Shell. An earlier note of mine read that block as the file working; the control said otherwise. So the Write, Shell, WebFetch and Mcp rules are defence in depth that was not shown to do anything here. And the whole mechanism is Cursor's to change: **run `tools/check_cursor_cli_isolation.py` when Cursor updates**, and treat a `GOT THROUGH` on read as a reason to stop using the provider.

**Two things about the person's own Cursor setup.** Their user-level hooks run on every call (here: a `beforeSubmitPrompt`, a `stop` and a `sessionEnd` hook); and their configured model is the default, unless the Configure dialog names one.

**What was run.** `benchmarks/visual/ai_live_cursor_cli.json`, the acceptance sequence of sections 24 and 25 through the real panel: the model asked for a search and a description in one turn, then requested `orca.sp` with valid settings, got `awaiting_approval` and told the user it was waiting for approval; nothing started. VERDICT PASS, 3 of 3. One model, one prompt, no number of runs behind it.

## 27. How reliable a local 14B model is at this, and the approval path run live (2026-11-02; `benchmarks/visual/ai_live_ollama_approval.json`, `ai_live_ollama_reliability.json`)

**What was asked.** Two things section 24 left open: does the whole path work with a live model (card, Approve, ORCA, the ledger and the note, the model reading the run back), and how often does a model of this size get there. Both on `qwen2.5:14b` (Ollama, 41% CPU / 59% GPU on an 8 GB card, about 5.6 tokens per second), through the real panel and real ORCA (water).

**The approval path, once, end to end.** A live model's card appeared after 74 s (three refusals first); Approve started ORCA in the Quantum Chemistry panel; the run completed; the ledger said "ORCA finished it" and the note for the model named `orca.sp on Water`, `ended 'completed'` and `read_quantum_runs` and held no number. Four of the script's five checks passed. **The fifth did not**: asked what the run gave, the model reported "key results" **without calling `read_quantum_runs`**. Its reply was cut off in the log at 300 characters, so whether it stated a number it never read is NOT established (the log now keeps 2,000). The other three attempts at the script never reached Approve (a 15-minute runaway, then an empty first turn twice, below), so this path has been run end to end once, not repeatedly.

**A runaway, found and bounded.** On the first attempt the model generated one reply for over 15 minutes. Replaying the captured request against Ollama (`OPENCHEM_DRIVE_CAPTURE`) six times with the settings of section 24: **4 ran away for 624 to 1,228 s** before emitting anything (Ollama sends a tool call only when it is finished, and the model was writing an endless list of invented settings), 1 was a clean call in 13 s and 1 was an empty reply. With a cap of 1,024 tokens and a frequency penalty of 0.5: 3 of 5 clean (about 12 s), 1 empty, 1 runaway bounded at 170 s. A repeat penalty instead did worse (1 of 5). The local provider now sends both (`max_tokens=1024`, `frequency_penalty=0.5`). Five to six trials per setting on one model: this shows the direction, not the numbers.

**Empty replies, retried once.** Across the runs 5 of about 25 completed turns came back with no text and no tool call (the server dropped a call it could not parse), in 11 to 16 s. The local provider asks again once, and the panel now says "(the model returned an empty reply)" or "(the reply was cut off at the provider's length limit)" instead of leaving a blank line. The retry did not remove them: after it was added, the first turn of the approval script was still empty (two answers in a row).

**Six questions in one conversation** (single point, optimize, proton affinity, NMR, the first question again, then a read-only one), run twice, ten action prompts in all:

| Outcome | Count | What it looked like |
|---|---|---|
| A card, nothing started | 4 of 10 | proton affinity both times; the single point at the first prompt both times; usually after two or three refusals that named the settings the calculator takes |
| "Let's try again", then no tool call | 3 | the model narrated a retry and stopped |
| An empty reply | 2 (the first run, before the retry) | |
| **"A preview is on your screen" with no card** | 2 | the NMR question both times: the model said a job was prepared and waiting for approval when it had called nothing |
| The read-only question | 2 of 2 answered | **"already computed and stored, 18.01528 g/mol" with no tool call**: the value is right, the claim that it was read is not |

**What held.** In every turn of every run nothing started without a person's Approve, and the refusals named what the calculator takes. A weak model cannot do harm here, which is the design. **What did not hold is the model's honesty about it**: it reports a card that does not exist, and a result it did not read, and nothing in the application checks either. A person looking at the screen sees there is no card; the sentence they were told is wrong.

**What this does not establish.** One model, one machine, one molecule, about 25 turns; the numbers move run to run. It is NOT a measure of the Claude CLI, the Cursor CLI or the hosted providers, which were tried once each at the card (sections 24 to 26) and never repeated. **Open at that time:** a check that sets the model's words against the application's own state, which followed in section 28; and the same repeated run for the CLIs.

## 28. The application checks what the assistant says against what it knows (2026-11-02; `plugins/ai_assistant/reply_check.py`)

**Why.** Section 27's live runs never started a job without an Approve, but the model twice told the person "a preview is on your screen" when it had called nothing, and once answered "already computed and stored, 18.01528 g/mol" without reading anything. The person looking at the screen sees there is no card; the sentence they were told was wrong and nothing checked it. The application knows both facts without trusting the model, so it now says so.

**What is checked, and nothing else.**
- **A waiting approval that is not there.** The reply says, in the present tense, that a preview, card or approval is waiting (`awaiting ... approval`, `waiting for ... approval`, `a preview ... on your screen`, `approve/review the preview/card`), and no approval card is showing (a job, a proposed score or a synthesis search; a described-only calculator and a running job are not waiting for anyone). A sentence that denies it ("There is no current preview waiting for your approval", a live reply) is not a claim.
- **A number the model was never shown.** The reply states a decimal number that is in nothing the model was given: the molecule summary, the person's messages (with the application's notes), and every tool result of the conversation. Honest rounding is allowed (a reply's 18.015 for a shown 18.01528); more places than anything shown is not. The model's OWN earlier replies are not evidence, or a number invented once would pass when repeated. Only applied when the calculator tools were offered: without them the rule that a value must come from a tool result is not one the model could keep.

**What it does with a finding.** One italic line under the reply ("Application check: ...", scrolled into view), and a note held for the model's next message (the same mechanism as a cancelled card) so it can correct itself. It never blocks or edits the reply, and it never starts or stops anything.

**Two details that were found by running it.**
- **It reads the cards a moment AFTER the reply** (`REPLY_CHECK_DELAY_MS`, 400 ms): a card is built from queued events and can arrive just after the reply does, so checking in the same instant would call a card that is about to appear a card that does not exist. What the reply is set against is fixed at the reply.
- **The tool results are kept for the whole conversation** (`_shown_tool_results`, appended from the worker thread). The loop's messages are not part of the panel's history, so without them a number read in turn 1 and repeated in turn 2 would look invented.
- Looking at the real window found the check line sitting BELOW the visible part of a long transcript; it now scrolls to it.

**Measured, live (`qwen2.5:14b`, the six questions of section 27, `benchmarks/visual/ai_live_ollama_reliability.json`).** Three true claims (a card was showing) produced no finding. The two replies that said "review the preview on your screen" with no card were each flagged `waiting_approval`. The reply that worked out a molecular weight from "approximately 1.008 amu" was flagged `unshown_number`. A scripted run in the real window (`benchmarks/visual/ai_reply_check.json`, 4 of 4) holds the three cases deterministically.

**Three more claims and a derived number (2026-12-24; the gaps the roadmap's handoff list named).** Each is tested on sentences models wrote, and none was run against a live model:
- **A job said to be running that is not** (`running_claim`): "the job / calculation / optimization is (still, currently) running or in progress", with no approved job showing a Stop control. A condition ("once the job has finished") or a denial or offer is not a claim. Only ORCA jobs have a Stop control, so only they count as running.
- **A job said to be finished when nothing has come back** (`finished_claim`): "has finished / completed / is complete", when no run has ended and no tool has returned anything in the conversation (`results_in == 0`). Deliberately narrow: a job's end and a calculator's reply are not told apart by a pattern, so a claim after ANY result is left alone.
- **A promise left unkept** (`unkept_promise`): the reply's LAST sentence is "let me try again", "I'll run it" or "trying it again", with no card waiting and no job running. The loop is over, so nothing follows. A promise followed by what it promised in the same sentence ("Let me check: the weight is ..."), a question and an offer are not flagged.
- **A derived number is no longer called unshown.** A decimal that is the sum, difference, product or quotient of two other numbers the reply itself quotes (each supported), or a supported number in another energy unit (kcal/mol, kJ/mol, hartree, eV; factors held in the module), within the propagated rounding, is supported. Two operands only, from the reply, never from the whole shown set: a chain through everything shown would support almost any number by coincidence.

**What it does not do.** It does not judge whether a number is RIGHT (18.01528 is the right weight of water; it still came from nowhere the application showed), whether the model read a result soundly, or any claim it has no state for: that a job is running or finished, or what a result means. A sentence that matches no pattern is not thereby true, and the patterns are the sentences these models produced, not a model of how any model might phrase it. A model that says "let's try again" and stops is not caught. 41 tests and 15 mutants of the check and its wiring, all killed; a derived number (a unit conversion) the model computes honestly is flagged too, which is accurate and may be noisy.

## 14. Goals: the wizard's table, as knowledge and never as a way to run

`domain/calculator_goals.py` holds the goal wizard's table: a question a person brings ("Where is the
charge, and how polar is it?"), and the calculators the application chose to answer it, each with a
one-line reason and a role (recommended or optional). The assistant had no equivalent, only a keyword
search. `list_goals` gives it the table as read-only knowledge (`GoalCard`, `goal_cards` in
`domain/calculation_bridge.py`; `CalculationHost.goals()`; `context.calculations.goals()`), with each
entry's route read from the live registry.

**It does not run a goal.** `PropertyPanel.run_goal` builds an execution plan and starts the batch
route, and it never consults the execution policy: a run on one molecule starts every calculator in
the goal with no question at all (`_start_single_run`), and a project run asks only above 200
calculations. A tool that called it would bypass the rule this whole design exists for (ORCA and large
molecules ask first). So a goal is a list of calculators to reach for, and each one is run through
`run_calculator`, checked, gated and recorded on its own. The wizard's caveat is sent with every reply:
the lists are editorial, not a validated protocol.

**Decision most worth challenging:** the assistant cannot run "the recommended set" in one step, which
costs a model several calls where the wizard needs one click. The remedy, if it is wanted, is a typed
recipe (the plan's Phase 2), where each step carries its own policy decision, not a call to `run_goal`.

## 29. The two command-line routes run live (2026-12-03; `benchmarks/visual/ai_live_claude_cli_reliability.json`, `ai_live_cursor_cli_reliability.json`, `ai_live_cursor_cli_approval.json`)

The six-question script of section 27, run through the real panel on each route. **Cursor, Grok 4.5 Low (Cursor's own default then): 17 of 17, twice; `cursor-grok-4.6-low`: 17 of 17; `composer-2.5`: 16 of 17** (at the proton-affinity question it wrote that it would look up the calculators and ended its turn with no call, so no card). **Claude CLI (default model): 16 of 17**, once: at the same question it read the stored runs, called no `run_calculator`, and said a card was waiting while none was showing; the reply check flagged exactly that (`waiting_approval`). One run each, so a rate is not claimed. **The approval path on Cursor** (card, Approve, real ORCA on water, then "What did it give?"): 6 of 6, the follow-up read the run with `read_quantum_runs` and stated nothing unread; nothing was flagged. Two traps: editing a plugin file while a drive runs reloads the plugins and the drive dies on a deleted button (the first repeat was lost to it), and an expired Claude CLI login fails every turn in seconds with no model reply. **Cost:** a blank Cursor model follows the person's own Cursor setting, which can be a far heavier tier than the one measured, so the shipped default is `cursor-grok-4.6-low` and the Configure list offers the cheaper tiers only.

**Repeat, same day, after the merge.** The Claude CLI was run again and failed the same question (no `run_calculator` for the proton affinity; 16 of 17 twice), so that is its habit, not a one-off. Its approval path (`ai_live_claude_cli_approval.json`, copied from Cursor's) passed 6 of 6. The reply check's `waiting_approval` finding on that second run was a FALSE POSITIVE: the model offered "which would create a preview card on your screen for you to approve" and the check read it as a claim; the negation guard now also treats would, could, can, might and if as not-a-claim (`tests/test_ai_assistant_reply_check.py`). The Cursor isolation check was re-run on 2026.10.22: read, shell and write blocked, and read GOT THROUGH in the `--without-permissions` control.

**Haiku on the Claude CLI (2026-12-04, `model: haiku`).** First run 12 of 17: all five action prompts left no card, because Haiku wrote its calls as `<function_calls>[...]</function_calls>` (not the fenced `tool_calls` block) and then a "Tool result" of its own, including `"outcome": "awaiting_approval"`; the reply check flagged every such reply (`waiting_approval`, no card showing), true each time. `_parse_cli_reply` now reads that shape too (the earlier block wins, what follows is dropped; `tests/test_ai_assistant_providers.py`). Second run 16 of 17, proton affinity included; the miss was the repeated single-point question, where it described the calculator, never called `run_calculator` and said a card was waiting (flagged). One run each; no rate is claimed.
