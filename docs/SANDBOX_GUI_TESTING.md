# Testing the frozen app with real input in Windows Sandbox

The in-process `OPENCHEM_DRIVE` steps ([DRIVE_STEPS.md](DRIVE_STEPS.md)) only do what the application
exposes to them, and never send a real click, Tab, focus change or drag. `tools/sandbox_driver/` runs the
**built** `OpenChemStudio.exe` inside Windows Sandbox (a second Windows with its own mouse, keyboard and
screen) and drives it with `SendInput`, so the developer's own pointer is never used.

It is a second layer, not a replacement: `build.ps1` still runs `tools/frozen_smoke.py` on every build
(does it start, is the help bundled, does the install check pass). This layer asks whether a person can
operate what was built.

## Needs

- Windows 11 Pro with Windows Sandbox turned on and its `wsb` command (24H2 or later).
- A frozen build made from a **clean** tree at a known commit. Make it in a separate worktree, so
  development cannot change the files under the build: `.\build.ps1` (never `-AllowDirty`), then copy
  `dist\OpenChemStudio` to `D:\_scratch\OpenChem-sandbox\app` and record the commit and the exe's SHA-256
  beside it (`build-identity.json`). The sandbox maps that copy read-only, never a live `dist`.

## Running it

```powershell
.\tools\sandbox_driver\sandbox.ps1 preflight
.\tools\sandbox_driver\sandbox.ps1 start
.\tools\sandbox_driver\sandbox.ps1 run -File .\tools\sandbox_driver\guest\Probe-Ui.ps1
.\tools\sandbox_driver\sandbox.ps1 stop
```

A sandbox window appears. Do not minimise it, and keep your pointer off it during a run (the screen
size follows the window; this run measured 1520x823 at 96 dpi). Each `start` makes a new run folder,
`<Work>\runs\<run-id>\{share,out,reports}`, so an answer left by an earlier run cannot be mistaken for a new
one. Work defaults to `D:\_scratch\OpenChem-sandbox`.

The menu inventory comes from the real window, offscreen, and is not committed:

```powershell
$env:QT_QPA_PLATFORM='offscreen'
uv run --no-sync python tools/sandbox_driver/host/menu_inventory.py D:\_scratch\OpenChem-sandbox\menu_inventory.json
```

Copy it and `guest\*.ps1` into the run's `share`, then in the guest dot-source `Start-App.ps1`,
`Check-App.ps1`, `Crawl-Menus.ps1` and call `Invoke-MenuCrawl -Inventory C:\share\menu_inventory.json`.
Afterwards `uv run --no-sync python tools/sandbox_driver/host/build_report.py <run folder>` writes
`reports\REPORT.md`.

## How it is built

- **Protocol.** The host writes `N.ps1` (a header line with run id, step, body hash and timeout, then the
  code) by writing a `.part` file and renaming it. The guest agent checks all four, runs it with a timeout,
  writes `N.start`, then `N.json`, then `N.done` last. The host accepts a result only for the same run, step
  and body hash (`host/sbx_protocol.py`). One step is in flight at a time. Each step runs in its own process,
  so state that must last lives in `C:\out`.
- **Input.** `input.ps1`: `Click`, `Right-Click`, `Drag`, `Press`, `Chord`, `Type-Text` (Unicode path),
  `Shot`. Buttons and keys are released in `finally`. UI Automation (`Find-Ui`) only *finds* things and
  returns not-found or ambiguous rather than guessing; nothing is ever invoked through it.
- **Environment.** The guest sets `OPENCHEM_DATA_ROOT=C:\out\data`, which moves files and the log only.
  **Settings are not redirected**: `QSettings` is the guest's registry, which the disposable guest isolates.
  The guest clears `OPENCHEM_DRIVE*`, `QT_QPA_PLATFORM` and `QTWEBENGINE_CHROMIUM_FLAGS`.
- **Judging.** The guest reports facts; `host/sbx_judge.py` decides. A PASS needs an observed
  postcondition (a window opened); otherwise the step is UNJUDGED. An entry the driver could not reach is a
  DRIVER_ERROR, never an application bug. A process ended by the harness is never called a crash. Log records
  are read by `LogCursor`, which follows rotation and truncation, and are classed error, expected-offline
  or missing-tool with the raw line always kept.
- **Measured.** Windows Sandbox 24H2: ready in about 22 s. Ketcher draws with default QtWebEngine flags on the
  virtual GPU. A dialog owned by the main window is a *descendant* of it in UI Automation, not a desktop
  child. `SetForegroundWindow` from the agent is refused, so `Focus-App` clicks the title bar.

## What it cannot check

- How input *feels* with a physical mouse or monitor, high-DPI hardware, multiple monitors, sound.
- Numbers from ORCA, Vina or xtb: none is mapped, so it sees only their "not set up" behaviour.
- Anything that needs the network, which the sandbox does not have (the offline path is what is tested).
- An effect that is not a window (a clipboard change, a toggled setting) is UNJUDGED until given its own check.
- Mol* and the 3Dmol viewer were not judged until a run shows them.

## Keyboard and flow scripts

`guest/Crawl-Keys.ps1` (`Invoke-KeyCrawl`) presses every default shortcut from `tests/fixtures/menu_commands.json` and records the windows that opened and a screenshot; `guest/Flows.ps1` (`Invoke-Flows`) runs the fixed-data flows (paste a SMILES, F5, save, new, reopen, SDF export, Series Analysis, Solution Calculator and Reaction Table windows, an online command with no network). A flow is PASS only on a file it can check; a picture-only result is UNJUDGED and a person reads the screenshot. Measured traps: the agent's job is not STA, so `Set-Clipboard` throws and the clipboard is set through `clip.exe`; Export Project as SDF asks "Include computed properties?" before it writes, so the flow answers it; `Get-FocusInfo` reported empty names in the sandbox, so the focus columns of a key step are not evidence yet.

## The host mouse and the sandbox window

**A guest mouse move moves the host's cursor.** The remote-desktop window Windows Sandbox needs applies the guest's pointer position to the host: measured with a poller on the host, every guest move (absolute or relative) put the host cursor at the guest position plus the window's offset (199, 139 here), with the window unfocused and at the bottom of the stack. A private window station (to hide the client) is refused without elevation, and the agent cannot start without the client, so the window cannot be avoided. The driver therefore clicks, drags and long-presses by **touch injection** (`TouchInput` in `input.ps1`), which measured no jump in 25 menu entries (about a hundred taps). Keys go through `SendInput` as before and do not move the cursor. Touch has no hover, no wheel, and a long press stands in for a right click; create `C:\out\input-mode-mouse` in the guest to use the real mouse for those checks, only while nobody is at the host.

The agent's job takes `input.ps1` through a file reference: pasting its text into `Start-Job -InitializationScript` put the command line over Windows' 32,768-character limit once the file passed about 13 KB.

A touch drag of a dock title bar left the window showing a half-drawn floating panel that ignored Escape, clicks and the View menu, although the process still answered (`responsive: true`). The dock drag loop is built on mouse events, so touch-synthesised ones may lose its release; whether a real touch screen can reach this is not known. Dock dragging and Reset Panel Layout therefore need a run with the real mouse (`C:\out\input-mode-mouse`), while nobody is at the host.

**Window-message mode (`C:\out\input-mode-post`).** Clicks, hovers, drags and right-clicks are posted as `WM_*` mouse messages straight to the window under the point, so nothing moves the cursor and nothing leaks to the host (a 100 s run with a 10 ms host poller saw no jump). Measured in the frozen build: a menu opens, the Project Explorer right-click menu appears at once (no long press), and a drag sends every move and the release to the window the press started in, as Windows does. It is opt-in because it skips Windows' own input path; touch stays the default. Not settled: a dock dragged out this way still ends half-drawn and View > Reset Panel Layout did not bring it back in the sandbox, although `tests/test_dock_layout_menu.py` shows the reset re-docks a floated panel in the same code. Judge dock dragging with the real mouse while nobody is at the host.
