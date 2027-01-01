### Windows Sandbox GUI tester
- Added `tools/sandbox_driver/`: runs the frozen build inside Windows Sandbox and drives it with real mouse and keyboard input (SendInput, UI Automation only to find controls), so checks no longer depend on the in-process `OPENCHEM_DRIVE` steps or on the developer's own pointer.
- Menu crawl through the real menu bar, with the application's log, process state and window list checked after every step; a report separates bugs, usability notes, driver problems, expected disabled or offline results and unjudged steps. See `docs/SANDBOX_GUI_TESTING.md`.
