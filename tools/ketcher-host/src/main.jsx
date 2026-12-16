import React from 'react'
import { createRoot } from 'react-dom/client'
import { Editor } from 'ketcher-react'
import { StandaloneStructServiceProvider } from 'ketcher-standalone'
import 'ketcher-react/dist/index.css'

const structServiceProvider = new StandaloneStructServiceProvider()

// Bridges the Ketcher editor instance to the Python side (see
// ui/widgets/ketcher_editor_backend.py) once both Ketcher and the
// QWebChannel transport are ready. Either can finish first, so each side
// checks whether the other is already available before wiring the
// 'change' -> structureEdited(molfile) forwarding.
let ketcherInstance = null
let bridgeObject = null
let notifiedReady = false
let controlsIntercepted = false

// Where does this pool id sit in the molfile Ketcher would write?
//
// KETCHER'S SELECTION REPORTS POOL IDS, AND A POOL ID IS NOT A POSITION.
// `Pool` extends Map and hands out ids from a `nextId` counter that only
// ever increments -- both `add` and `newId` return `this.nextId++` -- so an
// id is a permanent identity handle and a freed one is NEVER reused. The
// molfile is positional, and RDKit numbers its atoms by reading it in
// order, so the two agree only until the first atom is removed.
//
// Measured on the real vendored build: draw two benzenes, erase the first,
// and the surviving six-atom ring carries pool ids 6..11 while its molfile
// is six atoms numbered 1..6. Clicking two of its vertices sent 8 and 10,
// and the Atom Inspector answered "Atom 9 is in the 3D structure but not in
// the structure as drawn -- pick a heavy atom" about a carbon. Bonds have
// exactly the same offset, and there it is worse: the index stays in range,
// so the panel silently reports a DIFFERENT bond rather than declining.
//
// A fresh `setMolecule` rebuilds the pool from zero. That is why every
// earlier probe saw ids and positions agree -- each one loaded a molblock
// and read the ids straight back -- and why this shipped. Identical on the
// previous vite 5 bundle, so it is Ketcher's data model, not the bundler.
//
// INSERTION ORDER, NEVER SORTED. Undo re-inserts a deleted atom under its
// ORIGINAL id at the END of the Map, so the ids can run [1,2,3,4,5,0].
// Measured on a C-N-O-F-S-P chain with the carbon deleted and restored: the
// molfile comes out N O F S P C, matching insertion order exactly, and
// sorting the ids would have been wrong in all six positions.
function molfilePosition(pool, poolId) {
  return Array.from(pool.keys()).indexOf(poolId)
}

// And back: which pool id sits at this molfile position?
//
// THE SAME TRAP, AND IT FAILS WORSE IN THIS DIRECTION. Reading a position
// as though it were an id does not merely mis-report a number -- it puts
// the marquee on a DIFFERENT atom on the canvas while the Atom Inspector
// row it came from goes on naming the right one, so two panels disagree
// with complete confidence and nothing declines. Measured on `CCNCCO`
// with the nitrogen erased: the surviving pool ids are 0,1,3,4,5 against
// molfile positions 0..4, so asking for the oxygen (position 4) naively
// selects pool id 4, which is a CARBON.
//
// INSERTION ORDER, NEVER SORTED, for the reason above: undo re-inserts a
// deleted atom under its ORIGINAL id at the END of the Map, so sorting
// would be wrong in every position while still producing entirely
// plausible ids.
//
// Out of range answers `undefined` rather than throwing. `Editor.selection`
// does not validate the ids it is handed -- read from its TypeScript
// source, not the bundle -- so a stray one reaches `explicitSelected()`
// as a lookup for an atom that is not there; the caller filters instead.
function poolIdAt(pool, position) {
  const keys = Array.from(pool.keys())
  return position >= 0 && position < keys.length ? keys[position] : undefined
}

// Select atoms by MOLFILE POSITION -- the index space every other part of
// this application speaks, and the only one Python has.
//
// `editor.selection(null)` clears; `selection({atoms: ids})` sets. Both
// dispatch `selectionChange`, unconditionally, so a selection set from
// Python comes straight back through `bridgeObject.atomSelected()` as an
// echo. That is not a bug to suppress here -- the page cannot tell its own
// echo from a user's click -- so the loop is terminated on the Python side,
// where the two selections can be compared. See `_on_inspector_atom_selected`
// in app/main_window.py.
//
// Returns how many positions RESOLVED, so a request that named nothing on
// this structure is distinguishable from one that named nothing at all.
function selectAtomsByPosition(positions) {
  if (!ketcherInstance) return -1
  const editor = ketcherInstance.editor
  const struct = editor.struct()
  const ids = (positions || [])
    .map(function (position) {
      return poolIdAt(struct.atoms, position)
    })
    .filter(function (id) {
      return id !== undefined
    })
  if (!ids.length) {
    editor.selection(null)
    return 0
  }
  editor.selection({ atoms: ids })
  return ids.length
}

// What is selected, in BOTH id spaces at once.
//
// The probe the driven check reads, and the reason it can ASSERT rather
// than photograph: a selection is a few highlighted pixels, and the whole
// failure this guards against is a plausible-looking one. `poolOrder` is
// here because it is the measurement -- it is what makes the divergence
// between the two spaces visible in the log instead of inferred.
function selectionReport() {
  if (!ketcherInstance) return JSON.stringify({ ready: false })
  const struct = ketcherInstance.editor.struct()
  const selection = ketcherInstance.editor.selection()
  const ids = (selection && selection.atoms) || []
  return JSON.stringify({
    ready: true,
    poolOrder: Array.from(struct.atoms.keys()),
    poolIds: ids,
    positions: ids.map(function (id) {
      return molfilePosition(struct.atoms, id)
    }),
    labels: ids.map(function (id) {
      const atom = struct.atoms.get(id)
      return atom ? atom.label : null
    }),
  })
}

function tryWireBridge() {
  if (!ketcherInstance || !bridgeObject) return
  if (!notifiedReady) {
    notifiedReady = true
    bridgeObject.ketcherReady()
  }
  // Guarded: `tryWireBridge` runs from BOTH sides (whichever of Ketcher
  // and the QWebChannel finishes last), so unguarded listeners would be
  // registered twice and answer one click twice.
  if (!controlsIntercepted) {
    controlsIntercepted = true
    interceptDuplicatedControls()
    interceptUndoShortcuts()
    interceptBondOrderKeys()
    interceptBondClick()
  }
  try {
    ketcherInstance.editor.subscribe('change', () => {
      // The overlay's POSITIONS tier: atoms may have moved (Layout, Clean
      // Up, a drag) without the chemistry changing. Placement is
      // recomputed from the struct; the counts are Python's job and are
      // reused until Python sends new ones.
      refreshElectrons(false)
      ketcherInstance.getMolfile().then((molfile) => {
        bridgeObject.structureEdited(molfile)
      })
    })
  } catch (e) {
    console.error('[ketcher-host] failed to subscribe to change event', e)
  }

  // Which atom is selected, for the Atom Inspector.
  //
  // `selectionChange` is NOT on ketcher.subscribe's switch -- that facade
  // only knows 'change' and 'libraryUpdate' -- but it IS on the editor's
  // own event object, confirmed by probing the real vendored build rather
  // than by reading the minified bundle. `editor.selection()` returns null
  // when nothing is selected, so the payload is nullable and the guard
  // below is load-bearing.
  //
  // Only single-atom selections are forwarded. The inspector describes ONE
  // atom, and a marquee across half the structure is a different gesture
  // that would otherwise make it flicker through whatever came last.
  // THE DISPATCHED ARGUMENT IS USELESS HERE -- read the selection back off
  // the editor instead. `selectionChange` is a PipelineSubscription, which
  // feeds each handler the PREVIOUS handler's return value rather than the
  // original payload. Ketcher registers its own handler first and that one
  // returns nothing, so anything added afterwards receives `undefined`.
  // Measured: a probe handler saw `typeof sel === 'undefined'` on every
  // dispatch while the event itself fired correctly.
  //
  // 'change' above does not have this problem because it is a plain
  // Subscription, which is why the two look like they should behave the
  // same and do not.
  try {
    ketcherInstance.editor.event.selectionChange.add(() => {
      const selection = ketcherInstance.editor.selection()
      if (!selection) {
        bridgeObject.atomSelectionCleared()
        return
      }
      const struct = ketcherInstance.editor.struct()
      const atoms = selection.atoms
      const bonds = selection.bonds
      // Single atoms and single bonds only: the inspector describes ONE
      // subject, and a marquee across half the structure would make it
      // flicker through whatever came last.
      //
      // The selection object carries ONLY the keys that have something in
      // them -- clicking a bond gives `{bonds: [0]}` with no `atoms` key at
      // all -- so both are checked rather than assuming one shape.
      // Confirmed against the real vendored build.
      //
      // Both ids go through molfilePosition() -- see there for why sending
      // them raw told a user who had clicked a carbon to pick a heavy atom.
      if (atoms && atoms.length === 1) {
        const position = molfilePosition(struct.atoms, atoms[0])
        if (position >= 0) bridgeObject.atomSelected(position)
      } else if (!(bonds && bonds.length === 1)) {
        bridgeObject.atomSelectionCleared()
      }
      if (bonds && bonds.length === 1) {
        const position = molfilePosition(struct.bonds, bonds[0])
        if (position >= 0) bridgeObject.bondSelected(position)
      }
    })
  } catch (e) {
    console.error('[ketcher-host] failed to subscribe to selectionChange', e)
  }
  // `ketcherInstance.editor`, not a bare `editor`: this function takes no
  // such parameter, and the ReferenceError that mistake raises is SILENT
  // -- it aborts the rest of the function and the feature simply never
  // installs, which from outside looks exactly like a listener that never
  // fires. `window.openchemContextMenuInstalled` exists to tell the two
  // apart.
  installAtomContextMenu(ketcherInstance.editor)
}

// RIGHT-CLICK ON AN ATOM IS OURS; EVERYWHERE ELSE IS KETCHER'S.
//
// ketcher-react exposes NO context-menu extension point -- its `Config`
// declares `buttons`, `customButtons` and `togglerComponent` and nothing
// else -- so an item cannot be appended to the atom menu it renders with
// react-contexify. Intercepting the gesture is the only route, and it is
// deliberately narrow: off an atom this listener does nothing at all and
// Ketcher's own menu opens exactly as it always has.
//
// **`findItem` DOES THE COORDINATE CONVERSION**, which is worth stating
// because the obvious plan was to invert `page2obj` the way the lone-pair
// overlay does. It is not needed and would not have worked: measured in
// the running app, `render.page2obj({pageX: 100, pageY: 100})` answers
// {x: 0, y: 0, z: 0}. `findItem` takes the browser event itself.
//
// The id it returns is a POOL id, so it goes through molfilePosition()
// like every other id crossing this bridge -- sending one raw is the bug
// that told a user who had clicked a carbon to pick a heavy atom.
function installAtomContextMenu(editor) {
  try {
    const area = editor.render && editor.render.clientArea
    if (!area) {
      console.warn('[ketcher-host] no clientArea; atom context menu not installed')
      return
    }
    // A flag the drive harness can read: "installed" and "never ran" look
    // identical from outside, and this project has spent a run on that
    // distinction before.
    window.openchemContextMenuInstalled = true
    area.addEventListener(
      'contextmenu',
      (event) => {
        let hit = null
        try {
          hit = editor.findItem(event, ['atoms'])
        } catch (e) {
          console.warn('[ketcher-host] findItem failed on right-click', e)
          return
        }
        if (!hit || hit.map !== 'atoms') return
        const position = molfilePosition(editor.struct().atoms, hit.id)
        if (position < 0) return
        // Both, and in this order: preventDefault stops the browser menu
        // and stopPropagation stops react-contexify, which listens further
        // up. Measured: with both, zero `.contexify` roots open.
        event.preventDefault()
        event.stopPropagation()
        if (bridgeObject) {
          bridgeObject.atomContextMenu(position, event.clientX, event.clientY)
        }
      },
      true,
    )
  } catch (e) {
    console.error('[ketcher-host] failed to install the atom context menu', e)
  }
}

// ONE OF EACH, NOT TWO.
//
// Ketcher ships its own periodic table, file open/save, About, Help,
// settings and 3D viewer, and the application has all of them already.
// Two controls that look alike and behave differently read as one
// feature that has lost half its capability depending which you pressed
// -- which is exactly how the first of them was reported: "the periodic
// table reverted to vanilla".
//
// Each entry is a `data-testid` -> bridge call. The ids are read off the
// live DOM rather than the bundle; Ketcher's own e2e tests key on them,
// so they are as stable as anything in a vendored build gets.
//
// WHAT IS DELIBERATELY ABSENT, because replacing it would lose a
// capability rather than a duplicate:
//
//   any-atom        query atoms (any / list / not-list), which the
//                   application's periodic table cannot express
//   template-lib    Ketcher's template library, which has no equivalent
//   clear-canvas    emptying the drawing is a drawing operation, and its
//                   `change` already flows into the application's undo
//                   stack, so it is undoable rather than destructive
//   polymer-toggler Ketcher can DRAW rna/dna/peptide; the Macromolecule
//                   Viewer only shows one. Intercepting would remove the
//                   only way to draw a polymer in this application.
//   settings-button Ketcher's Settings holds render options -- bond
//                   thickness, fonts, stereo labels -- of which this
//                   application proxies only a few under View > 2D
//                   Structure Display. There is no dialog here to route
//                   it to, and sending it to External Tools (ORCA and
//                   Vina paths) would answer a different question. It is
//                   a duplicate only in name.
const INTERCEPTED = {
  'period-table': 'periodicTableRequested',
  'open-file-button': 'importRequested',
  'save-file-button': 'exportRequested',
  'about-button': 'aboutRequested',
  'help-button': 'helpRequested',
  '3D Viewer button': 'viewer3dRequested',
  // Undo and redo are the two that are not merely duplication. Measured:
  // Ketcher's undo does NOT unwind the application's QUndoStack -- it
  // edits the canvas, which fires `change`, which pushes a NEW
  // EditStructureCommand. The stack grew 3 -> 4 on an undo. And undoing
  // past our own `setMolecule` empties the canvas, with the project
  // model following it to zero atoms.
  undo: 'undoRequested',
  redo: 'redoRequested',
}

// CAPTURE PHASE, and `stopPropagation` rather than only
// `preventDefault`. The handler is React's, bound at the root, so a
// bubble-phase listener runs AFTER Ketcher has already acted, and
// `preventDefault` alone would leave both the application's answer and
// Ketcher's on screen.
function interceptDuplicatedControls() {
  document.addEventListener(
    'click',
    (event) => {
      if (!bridgeObject) return
      for (const testid of Object.keys(INTERCEPTED)) {
        // `closest` because the click usually lands on an icon INSIDE
        // the button, not on the button itself.
        if (event.target.closest?.(`[data-testid="${CSS.escape(testid)}"]`)) {
          event.preventDefault()
          event.stopPropagation()
          bridgeObject[INTERCEPTED[testid]]()
          return
        }
      }
    },
    true,
  )
}

// THE KEYBOARD IS THE PATH A USER ACTUALLY TAKES, and it is a separate
// interception because a shortcut never goes near a button.
//
// Ketcher binds `Mod+z` and `Mod+Shift+z` itself (both present in the
// vendored bundle) while the application binds Ctrl+Z to its own undo
// action. Whichever has focus wins, which is the same collision that
// already forced paste onto Ctrl+Shift+V. With the canvas focused --
// the normal case while drawing -- Ketcher's wins, and Ketcher's undo is
// the one measured above that grows the application's stack instead of
// unwinding it.
//
// Captured on `document` for the same reason as the clicks, and BEFORE
// Ketcher's own handler: it registers on the editor element, which is a
// descendant.
function interceptUndoShortcuts() {
  document.addEventListener(
    'keydown',
    (event) => {
      if (!bridgeObject) return
      if (!(event.ctrlKey || event.metaKey)) return
      if (event.key.toLowerCase() !== 'z' && event.key.toLowerCase() !== 'y') return
      event.preventDefault()
      event.stopPropagation()
      // Ctrl+Y as well as Ctrl+Shift+Z: the application's redo is bound
      // to Ctrl+Y, and somebody who has learned that should not find it
      // doing nothing inside the canvas.
      const redo = event.key.toLowerCase() === 'y' || event.shiftKey
      if (redo) {
        bridgeObject.redoRequested()
      } else {
        bridgeObject.undoRequested()
      }
    },
    true,
  )
}


// A NUMBER KEY OVER A HOVERED BOND SETS ITS ORDER, and Ketcher does not do that itself.
//
// Measured (`benchmarks/visual/ketcher_hover_keys.json`): hovering an ATOM and pressing `n`
// replaces it, and `/` over a bond opens its properties, but `2` over a hovered bond is
// handled and changes nothing -- the bundle's hotkey table has tool handlers for atoms and
// s-groups and none for bonds. So this is ours, and it does not touch the structure here: it
// reports the bond's MOLFILE POSITION and the order, and the application makes the change as
// one undoable edit (`ChemistryEngine.edit_bond`). Ketcher's own bond tool cannot be driven
// by a synthetic event, and its history would grow a second stack.
//
// Captured on `document` BEFORE Ketcher's listener (which sits on the editor element), so a
// key that becomes a bond edit is never also read as an abbreviation lookup. Left alone, so
// Ketcher answers exactly as it always did: over an ATOM (1/2/3 there start a bond from it),
// with no hover, with any modifier held, inside a text field or a dialog, and while the
// setting is off (`window.__openchemBondKeys`, pushed from Python).
function interceptBondOrderKeys() {
  const ORDERS = { 1: 1, 2: 2, 3: 3 }
  document.addEventListener(
    'keydown',
    (event) => {
      if (!bridgeObject || window.__openchemBondKeys === false) return
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return
      const order = ORDERS[event.key]
      if (!order) return
      const target = event.target
      if (
        target &&
        target.closest &&
        target.closest('input, textarea, select, [contenteditable="true"], [role="dialog"]')
      ) {
        return
      }
      try {
        const editor = window.ketcher && window.ketcher.editor
        if (!editor || !editor.render || !editor.render.ctab) return
        const ctab = editor.render.ctab
        // Ketcher hovers ONE item; an atom under the pointer means the key is for the atom.
        let atomHovered = false
        ctab.atoms.forEach((item) => {
          if (item.hover) atomHovered = true
        })
        if (atomHovered) return
        let bondId = null
        ctab.bonds.forEach((item, id) => {
          if (item.hover) bondId = id
        })
        if (bondId === null) return
        const position = molfilePosition(editor.struct().bonds, bondId)
        if (position < 0) return
        event.preventDefault()
        event.stopPropagation()
        bridgeObject.bondOrderKey(position, order)
      } catch (e) {
        console.warn('[ketcher-host] bond order key failed', e)
      }
    },
    true,
  )
}


// A click on a bond cycles its order: single, double, triple, single. OFF BY DEFAULT and only ever
// on by choice (`window.__openchemBondClick`, pushed from Python, Settings > Drawing), because a click
// on a bond in the Select tool SELECTS it and cycling takes that away.
//
// WHICH TOOLS: the Select tool, and ANY ATOM TOOL (C, N, O, ... -- every element button, plus the periodic
// table's, is the same `AtomTool`). The atom tool is the reason it exists: with an element armed a click
// on a bond does nothing in Ketcher, so cycling costs nothing, and it saves going back to the bond tool
// for each order change. The bond tool already cycles natively. The Select tool is a click that would
// otherwise select, which is why the gesture is opt-in at all.
//
// What it is and is not: it reads a click and reports the SAME thing the number keys do
// (`bridgeObject.bondOrderKey(position, order)`), so the change is made by the application as one
// undoable edit and every refusal (an aromatic bond, a wedge, a valence that would break) is the one
// the keys already have. Nothing here touches the structure. It does not stop Ketcher's own mouse
// handling, so the click still selects for the instant before the edit reloads the drawing.
//
// Only a CLICK: left button, no modifier, the pointer not moved (a drag is a move or a marquee), on the
// canvas, in a Select or an Atom tool (their classes are `SelectTool2` and `AtomTool2` in the vendored
// build and are matched by prefix; a Ketcher upgrade that renames either turns the gesture off rather
// than into an edit, and `benchmarks/visual/bond_click_cycle.json` fails). With the bond tool, the chain
// tool or the eraser active a click means something else and is left entirely alone. A bond that is not
// single, double or triple (aromatic, query, "any") is left alone, and an ATOM under the pointer means
// the click is for the atom (in the Atom tool that is what sets the element).
function interceptBondClick() {
  const NEXT = { 1: 2, 2: 3, 3: 1 }
  let down = null
  const editorOf = () => (window.ketcher && window.ketcher.editor) || null
  const inCanvas = (target) => {
    const editor = editorOf()
    return !!(target && editor && editor.render && editor.render.clientArea && editor.render.clientArea.contains(target))
  }
  const toolName = () => {
    const editor = editorOf()
    const tool = editor && editor.tool && editor.tool()
    return (tool && tool.constructor && tool.constructor.name) || ''
  }
  // THE ATOM TOOL ACTS ON A BOND CLICK ITSELF, which is why this has to SWALLOW the press and not merely
  // add a bond edit beside it: measured with the nitrogen tool armed, a click on a bond's midpoint made
  // the bond double AND turned one of its carbons into nitrogen (C=N from C-C). With the carbon tool the
  // same native action is invisible (carbon onto carbon), which is why only the first element tried looked
  // right. So a press that lands on a bond with an atom tool armed is withheld from Ketcher, together with
  // the release and click that complete it, and this module makes the one edit.
  let swallowing = false
  let swallowClick = false
  document.addEventListener(
    'mousedown',
    (event) => {
      down = event.button === 0 && inCanvas(event.target) ? { x: event.clientX, y: event.clientY } : null
      swallowing = false
      swallowClick = false // a release that moved away produces no click; never carry the flag over
      if (!down || !bridgeObject || window.__openchemBondClick !== true) return
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return
      if (!/^AtomTool/.test(toolName())) return
      try {
        const hit = editorOf().findItem(event, ['atoms', 'bonds'])
        if (hit && hit.map === 'bonds') {
          swallowing = true
          event.stopImmediatePropagation()
          event.preventDefault()
        }
      } catch (e) {
        console.warn('[ketcher-host] bond press check failed', e)
      }
    },
    true,
  )
  document.addEventListener(
    'click',
    (event) => {
      if (!swallowClick) return
      swallowClick = false
      event.stopImmediatePropagation()
      event.preventDefault()
    },
    true,
  )
  document.addEventListener(
    'mouseup',
    (event) => {
      const start = down
      down = null
      // Complete the withheld press: Ketcher never saw its mousedown, so it must not see this mouseup
      // or the click that follows it either.
      if (swallowing) {
        swallowing = false
        swallowClick = true
        event.stopImmediatePropagation()
        event.preventDefault()
      }
      if (!bridgeObject || window.__openchemBondClick !== true || !start) return
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return
      if (Math.hypot(event.clientX - start.x, event.clientY - start.y) > 4) return
      if (!inCanvas(event.target)) return
      try {
        const editor = editorOf()
        const tool = editor.tool && editor.tool()
        const name = tool && tool.constructor && tool.constructor.name
        if (!name || !/^(SelectTool|AtomTool)/.test(name)) return
        let bondId = null
        if (/^SelectTool/.test(name)) {
          // The Select tool keeps the hover flag current as the pointer moves.
          const ctab = editor.render.ctab
          let atomHovered = false
          ctab.atoms.forEach((item) => {
            if (item.hover) atomHovered = true
          })
          if (atomHovered) return
          ctab.bonds.forEach((item, id) => {
            if (item.hover) bondId = id
          })
        } else {
          // An atom tool does not hover bonds, so ask the editor what is under the pointer the way its own
          // tools do. An atom wins over a bond (the click is for the atom, and sets the element).
          const hit = editor.findItem(event, ['atoms', 'bonds'])
          if (!hit || hit.map !== 'bonds') return
          bondId = hit.id
        }
        if (bondId === null) return
        const struct = editor.struct()
        const bond = struct.bonds.get(bondId)
        const next = bond && NEXT[bond.type]
        if (!next) return
        const position = molfilePosition(struct.bonds, bondId)
        if (position < 0) return
        bridgeObject.bondOrderKey(position, next)
      } catch (e) {
        console.warn('[ketcher-host] bond click failed', e)
      }
    },
    true,
  )
}


// The rotation overlay's styles, injected rather than kept in a stylesheet:
// this bundle has no CSS of its own beyond Ketcher's, and a second file
// would be one more thing to remember to ship.
const ROTATION_STYLES = `
.openchem-rotate { position:absolute; inset:0; z-index:20; cursor:grab;
                   background:rgba(25,118,210,0.03); }
.openchem-rotate:active { cursor:grabbing; }
.openchem-rotate .rot-banner {
  position:absolute; top:0; left:0; right:0; height:24px; line-height:24px;
  background:#1976d2; color:#fff; font:12px system-ui, sans-serif;
  padding:0 10px; box-sizing:border-box; pointer-events:none; }
.openchem-rotate .rot-readout { float:right; font-variant-numeric:tabular-nums;
  margin:0 10px; }
/* The BANNER is pointer-events:none so a drag that starts on it still
   rotates; these are the only things in it that take a click. Without the
   re-enable they would be decoration -- which is how the mode came to have
   no visible way out at all. */
.openchem-rotate .rot-exit {
  pointer-events:auto; float:right; margin:3px 0 0 6px; padding:0 8px;
  height:18px; line-height:16px; cursor:pointer;
  font:11px system-ui, sans-serif; color:#1976d2;
  background:#fff; border:1px solid #fff; border-radius:3px; }
.openchem-rotate .rot-exit:hover { background:#e3f0fb; }
.openchem-rotate .rot-ruler { position:absolute; pointer-events:none;
  font:10px system-ui, sans-serif; color:#1976d2; }
.openchem-rotate .rot-top { top:24px; left:0; right:0; height:16px;
  border-bottom:1px solid rgba(25,118,210,0.35); }
.openchem-rotate .rot-left { top:40px; left:0; bottom:0; width:34px;
  border-right:1px solid rgba(25,118,210,0.35); }
.openchem-rotate .rot-top .rot-tick { position:absolute; transform:translateX(-50%); }
.openchem-rotate .rot-left .rot-tick { position:absolute; left:2px;
                                       transform:translateY(-50%); }
`

function ensureRotationStyles() {
  if (document.getElementById('openchem-rotate-styles')) return
  const style = document.createElement('style')
  style.id = 'openchem-rotate-styles'
  style.textContent = ROTATION_STYLES
  document.head.appendChild(style)
}

// --- 3D rotation mode --------------------------------------------------
//
// "we need the rotation rulers and live angle readouts too inside the 2d
// editor definitely", against the reference editor screenshot.
//
// **MEASURED BEFORE IT WAS BUILT** (the gate in
// tests/test_ketcher_holds_3d_coordinates.py and its spike):
//
//   an atom's `pp` really carries a z, populated from a 3D molfile
//   mutating positions + render.update fires NO `change` event
//   Ketcher's own undo history is unchanged by the preview
//   selection and the active tool survive, and atom 3 is still atom 3
//   getMolfile afterwards reports the NEW coordinates
//   ~32 ms per redraw at 20 atoms, ~40 ms at 32
//
// The last one is why a drag coalesces onto animation frames instead of
// redrawing per mouse event: at 30 ms a frame, a queue of mousemoves
// would run further and further behind the pointer.
//
// **ANGLES ARE ABSOLUTE FROM ENTRY, applied to a snapshot** rather than
// accumulated frame to frame. That is what makes re-entering read 0, 0
// and what stops repeated drags drifting.
let rotationBase = null       // [{id, x, y, z}] as the mode was entered
let rotationAngles = {x: 0, y: 0}
let rotationFrame = null
let rotationOverlay = null

function enterRotationMode() {
  if (!ketcherInstance) return
  const struct = ketcherInstance.editor.struct()
  rotationBase = []
  struct.atoms.forEach(function (atom, id) {
    rotationBase.push({id: id, x: atom.pp.x, y: atom.pp.y, z: atom.pp.z || 0})
  })
  rotationAngles = {x: 0, y: 0}
  ensureRotationStyles()
  buildRotationOverlay()
  reportRotation()
}

function leaveRotationMode(restore) {
  if (restore && rotationBase) applyRotation(0, 0)
  rotationBase = null
  rotationAngles = {x: 0, y: 0}
  if (rotationOverlay) {
    // **THE WINDOW LISTENERS COME OFF WITH IT.** A drag has to follow the
    // pointer outside the overlay, so mousemove/mouseup live on `window`
    // -- and a version of this that only removed the element left one
    // pair behind per entry, for the life of the page. They were inert
    // (each closure checks its own `dragging`), which is exactly why
    // nothing would ever have noticed.
    if (rotationOverlay.__openchemDetach) rotationOverlay.__openchemDetach()
    rotationOverlay.remove()
    rotationOverlay = null
  }
}

// Applied to the SNAPSHOT, never to the current positions. Composition is
// R_x . R_y, matching chem/camera_orientation.py's `rotation_from_degrees`
// -- the two must agree, because Python is what finally writes the
// molblock and a different order there would move the structure again on
// commit.
function applyRotation(xDegrees, yDegrees) {
  if (!rotationBase || !ketcherInstance) return
  const rx = (xDegrees * Math.PI) / 180
  const ry = (yDegrees * Math.PI) / 180
  const cx = Math.cos(rx), sx = Math.sin(rx)
  const cy = Math.cos(ry), sy = Math.sin(ry)
  const struct = ketcherInstance.editor.struct()

  // Rotate about the CENTROID, so the structure turns in place instead of
  // swinging around whatever the origin happens to be.
  let mx = 0, my = 0, mz = 0
  rotationBase.forEach(function (p) { mx += p.x; my += p.y; mz += p.z })
  mx /= rotationBase.length; my /= rotationBase.length; mz /= rotationBase.length

  rotationBase.forEach(function (p) {
    const atom = struct.atoms.get(p.id)
    if (!atom) return
    const x0 = p.x - mx, y0 = p.y - my, z0 = p.z - mz
    // R_y first, then R_x -- the same order Python composes.
    const x1 = x0 * cy + z0 * sy
    const z1 = -x0 * sy + z0 * cy
    const y2 = y0 * cx - z1 * sx
    const z2 = y0 * sx + z1 * cx
    atom.pp.x = x1 + mx
    atom.pp.y = y2 + my
    atom.pp.z = z2 + mz
  })
  ketcherInstance.editor.render.update(true)
}

function scheduleRotation() {
  // Coalesced onto one animation frame: a redraw costs ~30 ms, so one
  // per mousemove would fall progressively behind the pointer.
  if (rotationFrame !== null) return
  rotationFrame = window.requestAnimationFrame(function () {
    rotationFrame = null
    applyRotation(rotationAngles.x, rotationAngles.y)
    reportRotation()
    // Turning the molecule really does move the atoms, so the slots
    // legitimately move with them -- the POSITIONS tier, not the
    // chemistry one. `refreshElectrons` sees the changed positions key
    // and recomputes placement without re-measuring a single label.
    refreshElectrons(false)
  })
}

function reportRotation() {
  if (bridgeObject) bridgeObject.rotationAngles(rotationAngles.x, rotationAngles.y)
  if (rotationOverlay) {
    const readout = rotationOverlay.querySelector('.rot-readout')
    if (readout) {
      readout.textContent =
        'X ' + Math.round(rotationAngles.x) + '°   Y ' + Math.round(rotationAngles.y) + '°'
    }
  }
}

// Rulers along the top and left, and a banner. The mode deliberately
// steals the drag gesture, so it has to be unmistakable that drawing is
// not what a drag will do.
// The DRAWING SURFACE, not the whole editor.
//
// **PICKED BY AREA, never by class name.** Ketcher's canvas has no stable
// public selector and its toolbars are full of small inline `<svg>` icons,
// so "the biggest svg under the root" identifies it without depending on
// a Ketcher internal that a version bump would rename. Measured in the
// running app: covering the whole root instead drew the degree ruler
// straight across the toolbars, which reads as a broken overlay rather
// than as an inert toolbar.
//
// Returns null when there is nothing to measure, and the caller then
// covers everything -- a mode that fails to cover the canvas would let a
// drag draw a bond, which is far worse than an untidy ruler.
function canvasBounds(host) {
  const outer = host.getBoundingClientRect()
  let best = null, bestArea = 0
  const svgs = host.querySelectorAll('svg')
  for (let i = 0; i < svgs.length; i++) {
    const rect = svgs[i].getBoundingClientRect()
    const area = rect.width * rect.height
    if (area > bestArea) { bestArea = area; best = rect }
  }
  if (!best || bestArea < 100) return null
  return {
    left: best.left - outer.left,
    top: best.top - outer.top,
    width: best.width,
    height: best.height
  }
}

function positionRotationOverlay(overlay) {
  const bounds = canvasBounds(overlay.parentNode)
  if (!bounds) return
  overlay.style.left = bounds.left + 'px'
  overlay.style.top = bounds.top + 'px'
  overlay.style.right = 'auto'
  overlay.style.bottom = 'auto'
  overlay.style.width = bounds.width + 'px'
  overlay.style.height = bounds.height + 'px'
}

function buildRotationOverlay() {
  const host = document.querySelector('.Ketcher-root') || document.body
  const overlay = document.createElement('div')
  overlay.className = 'openchem-rotate'
  // **THE WAY OUT LIVES ON THE THING THAT COVERS THE CANVAS.** The
  // overlay is inset:0 z-index:20, so while it is up it is the only
  // thing the eye is on -- and the application's own Cancel button sits
  // above the web view, where it was reported as not found. Floated
  // right in DOM order, so they read Done, Cancel, readout from the
  // right edge.
  overlay.innerHTML =
    '<div class="rot-banner">3D rotation — drag to turn' +
    '<button type="button" class="rot-exit" data-openchem-rotate="done">'
    + 'Done (Esc)</button>' +
    '<button type="button" class="rot-exit" data-openchem-rotate="cancel">'
    + 'Cancel</button>' +
    '<span class="rot-readout">X 0°   Y 0°</span></div>' +
    '<div class="rot-ruler rot-top"></div><div class="rot-ruler rot-left"></div>'
  host.appendChild(overlay)
  rotationOverlay = overlay
  positionRotationOverlay(overlay)
  drawRulerTicks(overlay)

  let dragging = false
  let startX = 0, startY = 0, baseX = 0, baseY = 0
  overlay.addEventListener('mousedown', function (event) {
    // A press on Done or Cancel must not also begin a rotation: the whole
    // overlay is the drag surface, so without this the button works AND
    // turns the molecule on the way out.
    if (event.target.closest('[data-openchem-rotate]')) return
    dragging = true
    startX = event.clientX; startY = event.clientY
    baseX = rotationAngles.x; baseY = rotationAngles.y
    event.preventDefault()
  })
  const onMove = function (event) {
    if (!dragging) return
    // Half a degree per pixel: a full turn is a comfortable drag across
    // a typical canvas rather than a flick.
    rotationAngles.y = baseY + (event.clientX - startX) * 0.5
    rotationAngles.x = baseX + (event.clientY - startY) * 0.5
    scheduleRotation()
  }
  const onUp = function () {
    if (!dragging) return
    dragging = false
    if (bridgeObject) bridgeObject.rotationFinished()
  }
  const onResize = function () { positionRotationOverlay(overlay) }
  // **NEITHER OF THESE LEAVES THE MODE ITSELF.** The page cannot uncheck
  // the application's button, so a page that dismissed its own overlay
  // would leave every other control claiming a mode nothing is in -- the
  // defect this file's interception comments keep naming. They ASK, and
  // Python drives the same exit the button does.
  const onExit = function (event) {
    const control = event.target.closest('[data-openchem-rotate]')
    if (!control || !bridgeObject) return
    event.preventDefault()
    event.stopPropagation()
    if (control.getAttribute('data-openchem-rotate') === 'cancel') {
      bridgeObject.rotationCancelRequested()
    } else {
      bridgeObject.rotationExitRequested()
    }
  }
  // ON `document`, IN CAPTURE, not on the overlay: Ketcher's own canvas and
  // its toolbar are siblings of this element, so a listener on the overlay
  // hears nothing once focus has moved off it -- and "Escape works, but only
  // if you click the canvas first" is the same trap as a hidden Cancel.
  // Focus outside the PAGE entirely is Qt's half; see `_rotate_escape`.
  const onKey = function (event) {
    if (event.key !== 'Escape' || !bridgeObject) return
    event.preventDefault()
    event.stopPropagation()
    bridgeObject.rotationExitRequested()
  }
  overlay.addEventListener('click', onExit)
  document.addEventListener('keydown', onKey, true)
  window.addEventListener('mousemove', onMove)
  window.addEventListener('mouseup', onUp)
  window.addEventListener('resize', onResize)
  overlay.__openchemDetach = function () {
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
    window.removeEventListener('resize', onResize)
    // The key listener is on `document`, so it outlives the element unless
    // it is taken off here -- the leak `leaveRotationMode` already records
    // for mousemove/mouseup, one listener along.
    document.removeEventListener('keydown', onKey, true)
  }
}

function drawRulerTicks(overlay) {
  const top = overlay.querySelector('.rot-top')
  const left = overlay.querySelector('.rot-left')
  for (let degrees = -180; degrees <= 180; degrees += 30) {
    const horizontal = document.createElement('span')
    horizontal.className = 'rot-tick'
    horizontal.style.left = (50 + degrees / 3.6) + '%'
    horizontal.textContent = degrees + '°'
    top.appendChild(horizontal)
    const vertical = document.createElement('span')
    vertical.className = 'rot-tick'
    vertical.style.top = (50 + degrees / 3.6) + '%'
    vertical.textContent = degrees + '°'
    left.appendChild(vertical)
  }
}

// --- the electron overlay ------------------------------------------------
//
// Lone pairs, drawn on the canvas. Ketcher cannot draw them -- `lonePair`
// appears ZERO times in this bundle -- and its only annotation surfaces
// (text objects, data S-groups) are written into the molfile, so either
// would make the dots part of the molecule and fire a `change`. These dots
// are OpenChem's: one layer, `pointer-events: none`, never inserted into
// Ketcher's render tree, never serialized.
//
// **EVERYTHING IS COMPUTED IN MODEL SPACE, and that is what makes pan and
// zoom free.** Ketcher's viewport transform is scale + translate with NO
// rotation, so a label box is axis-aligned in model units just as it is on
// screen, and nothing a pan or a zoom does can change a slot. The layer's
// single <g> carries the whole viewport; a viewport change rewrites one
// transform attribute and touches no dot.
//
// The forward map is obtained by INVERTING `render.page2obj` -- the only
// mapping this build exposes, and it runs backwards. Measured accurate to
// under a pixel, and it tracks zoom exactly, because Ketcher zooms by
// changing the viewBox and page2obj already accounts for that. See
// tests/test_ketcher_viewport_transform.py for the whole gate.

const ELECTRON_STYLES = `
.openchem-electrons { position:absolute; pointer-events:none; z-index:15; overflow:visible; }
.openchem-electrons circle { fill:#1b5e20; }
.openchem-electrons .el-note {
  font:12px system-ui, sans-serif; fill:#b26a00; }
`

// Shared with chem/electron_layout.py, which judges what this produces.
// tests/test_ketcher_bundle_is_current.py asserts the numbers match; a
// constant that drifts on one side is what nothing else would notice.
const MIN_SLOT_SEPARATION_DEGREES = 40.0
const MIN_BOND_CLEARANCE_DEGREES = 25.0
const SLOT_RADIUS_FRACTION = 0.33
const PAIR_HALF_GAP_FRACTION = 0.055
const LABEL_PADDING_FRACTION = 0.05
const SLOT_STEP_DEGREES = 10.0

let electronLayer = null
let electronGroup = null
let electronNote = null
let electronWatching = false
const electronState = {
  mode: 'off',
  payload: null,
  placement: null,
  transform: null,
  labelBoxes: {},
  positionsKey: null,
}

// Counters for the WORK TIERS, so a test can assert that nothing does
// more than its tier -- a pan must not re-measure a label, and sixty
// rotation frames must not re-measure one either. Cheap enough to leave
// in: three integers, incremented where the work happens, and the only
// way to check a performance boundary that is otherwise invisible until
// somebody notices the editor has gone sticky.
const electronWork = { placements: 0, labelMeasurements: 0, transforms: 0, watchers: 0 }

function ensureElectronStyles() {
  if (document.getElementById('openchem-electron-styles')) return
  const style = document.createElement('style')
  style.id = 'openchem-electron-styles'
  style.textContent = ELECTRON_STYLES
  document.head.appendChild(style)
}

// ONE layer for the life of the editor. Created on first use and then
// hidden and shown -- never rebuilt, because a layer per toggle is how a
// DOM quietly accumulates a hundred of them, and the rotation overlay in
// this same file already leaked a listener pair per entry.
function ensureElectronLayer() {
  if (electronLayer && electronLayer.isConnected) return electronLayer
  ensureElectronStyles()
  const host = document.querySelector('.Ketcher-root') || document.body
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('class', 'openchem-electrons')
  svg.style.pointerEvents = 'none'
  electronGroup = document.createElementNS('http://www.w3.org/2000/svg', 'g')
  svg.appendChild(electronGroup)
  electronNote = document.createElementNS('http://www.w3.org/2000/svg', 'text')
  electronNote.setAttribute('class', 'el-note')
  electronNote.setAttribute('x', '8')
  electronNote.setAttribute('y', '18')
  svg.appendChild(electronNote)
  host.appendChild(svg)
  electronLayer = svg
  return svg
}

function ketcherCanvas() {
  const host = document.querySelector('.Ketcher-root') || document.body
  let best = null
  let area = 0
  const svgs = host.querySelectorAll('svg')
  for (let i = 0; i < svgs.length; i++) {
    if (svgs[i].classList.contains('openchem-electrons')) continue
    const rect = svgs[i].getBoundingClientRect()
    if (rect.width * rect.height > area) {
      area = rect.width * rect.height
      best = svgs[i]
    }
  }
  return best
}

// The forward map, model -> CSS pixels, by inverting page2obj at two
// probe points. Returns null when the editor is not ready to answer.
function electronTransform() {
  if (!ketcherInstance) return null
  try {
    const render = ketcherInstance.editor.render
    const a = render.page2obj({ clientX: 0, clientY: 0 })
    const b = render.page2obj({ clientX: 100, clientY: 100 })
    const sx = 100 / (b.x - a.x)
    const sy = 100 / (b.y - a.y)
    if (!isFinite(sx) || !isFinite(sy) || sx === 0) return null
    return { sx: sx, sy: sy, tx: -a.x * sx, ty: -a.y * sy }
  } catch (e) {
    return null
  }
}

function sameTransform(a, b) {
  if (!a || !b) return false
  return a.sx === b.sx && a.sy === b.sy && a.tx === b.tx && a.ty === b.ty
}

// The label Ketcher will draw, composed from the STRUCT rather than read
// back off the canvas -- `label` plus implicit hydrogens plus charge.
// Carbon is normally unlabelled, so it contributes no obstacle.
function atomLabelText(atom) {
  if (!atom || !atom.label) return ''
  if (atom.label === 'C' && !atom.charge && !atom.isotope) return ''
  let text = atom.label
  if (atom.implicitH > 0) text += atom.implicitH > 1 ? 'H' + atom.implicitH : 'H'
  if (atom.charge) text += atom.charge > 0 ? '+' : '-'
  return text
}

// Measured in OUR OWN svg at Ketcher's font size, cached per string, and
// returned in MODEL UNITS so it is zoom-invariant. Never reads Ketcher's
// DOM. `options.font` is a CSS shorthand ("30px Arial") rather than a
// family, so the size is set separately or the box comes back at 30px.
//
// **THE HORIZONTAL REACH IS THE FULL TEXT WIDTH, NOT HALF OF IT**, and
// that is a deliberate over-estimate rather than a slip. Ketcher anchors
// the element symbol on the atom and hangs the hydrogens off ONE SIDE --
// which side depending on where the bonds are, and on conventions of its
// own. Measured, as offsets from the atom in bond lengths:
//
//     methanol   O  symbol -0.13..0.13   H at  +0.12..+0.35   (right)
//     water      O  symbol -0.13..0.13   H at  -0.57..-0.33   (left)
//     ammonia    N  symbol -0.12..0.12   H3 at +0.11..+0.52   (right)
//     ammonium   N  the '+' reaches      +0.81
//     methyl     C  H3 at -0.57..-0.13                        (left)
//
// A box half the text wide, centred on the atom, therefore under-covers
// whichever side the hydrogens went -- and it shipped that way for one
// commit: methanol's second lone pair was drawn straight through the H
// of "OH", and the checker agreed with it, because the checker was given
// the same wrong box. Reaching the full width on BOTH sides costs some
// placement freedom and needs no knowledge of Ketcher's side-picking.
//
// The VERTICAL half-height is exact (~0.19), since nothing hangs above or
// below -- subscripts reach 0.26 and are covered by the padding.
function labelBoxModelUnits(text) {
  if (!text) return null
  if (electronState.labelBoxes[text]) return electronState.labelBoxes[text]
  electronWork.labelMeasurements++
  const options = ketcherInstance.editor.render.options
  const unit = options.microModeScale || options.bondLength || 40
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('style', 'position:absolute;left:-9999px;top:0;width:200px;height:60px')
  document.body.appendChild(svg)
  const node = document.createElementNS('http://www.w3.org/2000/svg', 'text')
  node.setAttribute('font-size', options.fontsz || 13)
  node.setAttribute('font-family', 'Arial')
  node.textContent = text
  svg.appendChild(node)
  const box = node.getBBox()
  document.body.removeChild(svg)
  // Raw reach, unpadded: the padding is applied where the obstacle is
  // TESTED, so the number here means the same thing as the one
  // chem/electron_layout.py's checker is handed.
  const measured = { reachX: box.width / unit, reachY: box.height / 2 / unit }
  electronState.labelBoxes[text] = measured
  return measured
}

function separationDegrees(a, b) {
  return Math.abs((((a - b + 180) % 360) + 360) % 360 - 180)
}

// A slot is rejected outright when its DOTS would land inside the label
// box -- not when its direction points at the box, which would forbid
// every bearing on that side of a wide label like NH3+.
function slotHitsLabel(bearing, box) {
  if (!box) return false
  const radians = (bearing * Math.PI) / 180
  const radius = SLOT_RADIUS_FRACTION
  const gap = PAIR_HALF_GAP_FRACTION
  const cx = radius * Math.cos(radians)
  const cy = radius * Math.sin(radians)
  const px = -Math.sin(radians) * gap
  const py = Math.cos(radians) * gap
  const dots = [
    [cx + px, cy + py],
    [cx - px, cy - py],
  ]
  const reachX = box.reachX + LABEL_PADDING_FRACTION
  const reachY = box.reachY + LABEL_PADDING_FRACTION
  for (let i = 0; i < dots.length; i++) {
    if (Math.abs(dots[i][0]) <= reachX && Math.abs(dots[i][1]) <= reachY) {
      return true
    }
  }
  return false
}

function bondClearance(bearing, bondBearings) {
  let worst = 180
  for (let i = 0; i < bondBearings.length; i++) {
    const gap = separationDegrees(bearing, bondBearings[i])
    if (gap < worst) worst = gap
  }
  return worst
}

// **JOINTLY, NOT GREEDILY.** Picking the best slot and then the next best
// lets two nearly-equivalent candidates trade places on a tiny geometry
// change, so an oxygen's pairs swap sides for no reason the user can
// see -- the same "why did it move when I didn't move it" this project
// already earned from the conformer viewer. Scoring the SET, with a fixed
// tie-break, is what makes the answer stable.
function chooseSlots(bondBearings, labelBox, pairCount) {
  if (pairCount <= 0) return []
  const candidates = []
  for (let d = -180; d < 180; d += SLOT_STEP_DEGREES) candidates.push(d)

  const tiers = [
    { bond: MIN_BOND_CLEARANCE_DEGREES, separation: MIN_SLOT_SEPARATION_DEGREES, label: true },
    { bond: MIN_BOND_CLEARANCE_DEGREES, separation: MIN_SLOT_SEPARATION_DEGREES, label: false },
    { bond: 15, separation: 30, label: false },
    { bond: 0, separation: 20, label: false },
  ]
  for (let t = 0; t < tiers.length; t++) {
    const tier = tiers[t]
    const allowed = candidates.filter(function (bearing) {
      if (bondClearance(bearing, bondBearings) < tier.bond) return false
      if (tier.label && slotHitsLabel(bearing, labelBox)) return false
      return true
    })
    const chosen = bestCombination(allowed, bondBearings, tier.separation, pairCount)
    if (chosen) return chosen
  }
  // Nothing satisfies even the loosest tier, so spread evenly and draw
  // SOMETHING: an atom that has pairs and shows none is a lie, and a
  // crowded drawing is merely ugly.
  const evenly = []
  for (let i = 0; i < pairCount; i++) evenly.push(-180 + (360 / pairCount) * i)
  return evenly
}

function bestCombination(allowed, bondBearings, minSeparation, pairCount) {
  if (allowed.length < pairCount) return null
  let best = null
  let bestScore = -Infinity
  const chosen = []

  function score(set) {
    let total = 0
    let closest = 360
    for (let i = 0; i < set.length; i++) {
      total += bondClearance(set[i], bondBearings)
      for (let j = i + 1; j < set.length; j++) {
        const gap = separationDegrees(set[i], set[j])
        if (gap < closest) closest = gap
      }
    }
    // The spread term is what stops two pairs hugging one open side when
    // the atom has a whole free hemisphere.
    return total + (set.length > 1 ? closest : 0)
  }

  function walk(start) {
    if (chosen.length === pairCount) {
      const value = score(chosen)
      // **DETERMINISTIC TIE-BREAK**: strictly greater, and the candidates
      // are walked in ascending order, so an exact tie keeps the set with
      // the smallest bearings. Without it two equal arrangements swap on
      // a rounding difference.
      if (value > bestScore + 1e-9) {
        bestScore = value
        best = chosen.slice()
      }
      return
    }
    for (let i = start; i < allowed.length; i++) {
      const bearing = allowed[i]
      let ok = true
      for (let k = 0; k < chosen.length; k++) {
        if (separationDegrees(bearing, chosen[k]) < minSeparation) {
          ok = false
          break
        }
      }
      if (!ok) continue
      chosen.push(bearing)
      walk(i + 1)
      chosen.pop()
    }
  }

  walk(0)
  return best
}

// A stable fingerprint of where the atoms are, so a redraw can tell a
// viewport change (nothing here moved) from a geometry change.
function atomPositionsKey(struct) {
  const parts = []
  struct.atoms.forEach(function (atom, id) {
    parts.push(id + ':' + atom.pp.x.toFixed(4) + ',' + atom.pp.y.toFixed(4))
  })
  return parts.join('|')
}

// Dots in MODEL UNITS, relative to nothing -- absolute model coordinates,
// so the layer's single transform can place all of them.
function computeElectronPlacement() {
  electronWork.placements++
  if (!ketcherInstance || !electronState.payload || electronState.payload.refused) return []
  const struct = ketcherInstance.editor.struct()
  const counts = electronState.payload.counts || {}
  // Molfile position -> pool id, by INSERTION ORDER, never sorted: the
  // inverse of molfilePosition(), and the two diverge the moment anything
  // is deleted.
  const poolIds = Array.from(struct.atoms.keys())
  const out = []

  Object.keys(counts).forEach(function (positionKey) {
    const pairs = counts[positionKey]
    if (!pairs) return
    const poolId = poolIds[parseInt(positionKey, 10)]
    if (poolId === undefined) return
    const atom = struct.atoms.get(poolId)
    if (!atom) return

    const bondBearings = []
    struct.bonds.forEach(function (bond) {
      let otherId = null
      if (bond.begin === poolId) otherId = bond.end
      else if (bond.end === poolId) otherId = bond.begin
      if (otherId === null) return
      const other = struct.atoms.get(otherId)
      if (!other) return
      bondBearings.push(
        (Math.atan2(other.pp.y - atom.pp.y, other.pp.x - atom.pp.x) * 180) / Math.PI
      )
    })

    const box = labelBoxModelUnits(atomLabelText(atom))
    const slots = chooseSlots(bondBearings, box, pairs)
    const dots = []
    slots.forEach(function (bearing) {
      const radians = (bearing * Math.PI) / 180
      const cx = atom.pp.x + SLOT_RADIUS_FRACTION * Math.cos(radians)
      const cy = atom.pp.y + SLOT_RADIUS_FRACTION * Math.sin(radians)
      const px = -Math.sin(radians) * PAIR_HALF_GAP_FRACTION
      const py = Math.cos(radians) * PAIR_HALF_GAP_FRACTION
      dots.push([cx + px, cy + py], [cx - px, cy - py])
    })
    out.push({ poolId: poolId, position: parseInt(positionKey, 10), pairs: pairs, dots: dots })
  })
  return out
}

function renderElectronDots() {
  const layer = ensureElectronLayer()
  while (electronGroup.firstChild) electronGroup.removeChild(electronGroup.firstChild)
  const placement = electronState.placement || []
  placement.forEach(function (entry) {
    entry.dots.forEach(function (dot) {
      const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle')
      circle.setAttribute('cx', dot[0])
      circle.setAttribute('cy', dot[1])
      // In model units, so the group's scale grows it with the drawing.
      circle.setAttribute('r', 0.045)
      circle.setAttribute('data-atom', String(entry.position))
      electronGroup.appendChild(circle)
    })
  })
  const payload = electronState.payload
  // The corner note, only when the mode is ON and the analysis could not
  // answer. Silence there would read as "this molecule has no lone
  // pairs", which is a claim `analyse` explicitly declined to make.
  electronNote.textContent =
    payload && payload.refused && electronState.mode !== 'off' ? payload.reason || '' : ''
  return layer
}

function applyElectronTransform(transform) {
  if (!electronLayer || !transform) return
  electronWork.transforms++
  const canvas = ketcherCanvas()
  if (canvas) {
    const host = electronLayer.parentNode.getBoundingClientRect()
    const rect = canvas.getBoundingClientRect()
    electronLayer.style.left = rect.left - host.left + 'px'
    electronLayer.style.top = rect.top - host.top + 'px'
    electronLayer.style.width = rect.width + 'px'
    electronLayer.style.height = rect.height + 'px'
  }
  const rect = canvas ? canvas.getBoundingClientRect() : { left: 0, top: 0 }
  // The layer is positioned at the canvas, so the group's translate is
  // the transform's offset relative to that corner.
  electronGroup.setAttribute(
    'transform',
    'translate(' +
      (transform.tx - rect.left) +
      ',' +
      (transform.ty - rect.top) +
      ') scale(' +
      transform.sx +
      ',' +
      transform.sy +
      ')'
  )
  electronState.transform = transform
}

// The tier dispatcher. Nothing does more than its tier: a viewport change
// rewrites one transform attribute, a geometry change recomputes
// placement, and the chemistry is recomputed by PYTHON only when the
// structure revision changes -- never here.
function refreshElectrons(force) {
  if (electronState.mode === 'off') {
    // **EMPTIED, not merely hidden.** Hiding alone leaves the previous
    // molecule's dots in the DOM, invisible and stale -- so any future
    // path that shows the layer before recomputing would flash the wrong
    // structure's electrons. The layer survives; its contents do not.
    if (electronLayer) {
      electronLayer.style.display = 'none'
      while (electronGroup.firstChild) electronGroup.removeChild(electronGroup.firstChild)
      electronNote.textContent = ''
    }
    electronState.placement = null
    electronState.positionsKey = null
    return
  }
  const layer = ensureElectronLayer()
  layer.style.display = ''
  const struct = ketcherInstance ? ketcherInstance.editor.struct() : null
  const key = struct ? atomPositionsKey(struct) : null
  if (force || key !== electronState.positionsKey) {
    electronState.positionsKey = key
    electronState.placement = computeElectronPlacement()
    renderElectronDots()
  }
  const transform = electronTransform()
  if (transform && !sameTransform(transform, electronState.transform)) {
    applyElectronTransform(transform)
  }
}

// Pan and zoom are announced by NOTHING -- `zoomChanged` does not fire for
// a real zoom, and Ketcher does not pan by scrolling, so there is no
// scroll event either. Both are viewBox changes, and both show up in the
// derived affine. Comparing it costs 0.009 ms against a 16 ms frame, so
// the layer watches. One loop for the life of the page.
function watchElectronViewport() {
  if (electronWatching) return
  electronWatching = true
  electronWork.watchers++
  const tick = function () {
    if (electronState.mode !== 'off' && ketcherInstance) {
      const transform = electronTransform()
      if (transform && !sameTransform(transform, electronState.transform)) {
        applyElectronTransform(transform)
      }
    }
    window.requestAnimationFrame(tick)
  }
  window.requestAnimationFrame(tick)
}

function setElectronOverlay(payload) {
  electronState.payload = payload
  electronState.mode = payload ? payload.mode || 'pairs' : 'off'
  electronState.positionsKey = null
  refreshElectrons(true)
  watchElectronViewport()
}

// --- Atom numbers ---------------------------------------------------------
//
// Ketcher's own `showAtomIds` debug option draws POOL IDS, 0-based, which is
// the wrong index space -- see molfilePosition above for what reading one as
// the other costs. So the numbers come from Python, keyed by molfile
// position, and this draws them.
//
// PRESENTATION ONLY, like the CIP labels and the electron dots: nothing is
// written to the struct, no `change` fires, Ketcher's history does not grow,
// and nothing here reaches serialisation or the dirty flag.
//
// It reuses the electron overlay's machinery rather than a second coordinate
// path: the same derived affine (`electronTransform`), the same "position the
// layer at the canvas" step, and the same rAF viewport watch. Labels are
// COMPUTED by Python only when the structure changes; a pan or a zoom
// rewrites one transform attribute and nothing else.
const ATOM_NUMBER_STYLES = `
.openchem-numbers { position:absolute; pointer-events:none; z-index:16; overflow:visible; }
.openchem-numbers text {
  font:0.34px system-ui, sans-serif; fill:#00695c; text-anchor:middle; }
`

let numberLayer = null
let numberGroup = null
let numberWatching = false
const numberState = {
  generation: 0,
  fingerprint: null,
  labels: null,
  transform: null,
  topology: null,
  drawn: 0,
  dropped: 0,
  reason: '',
}

function ensureNumberStyles() {
  if (document.getElementById('openchem-number-styles')) return
  const style = document.createElement('style')
  style.id = 'openchem-number-styles'
  style.textContent = ATOM_NUMBER_STYLES
  document.head.appendChild(style)
}

// ONE layer for the life of the editor, hidden and shown -- never rebuilt,
// for the reason ensureElectronLayer gives.
function ensureNumberLayer() {
  if (numberLayer && numberLayer.isConnected) return numberLayer
  ensureNumberStyles()
  const host = document.querySelector('.Ketcher-root') || document.body
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('class', 'openchem-numbers')
  svg.style.pointerEvents = 'none'
  numberGroup = document.createElementNS('http://www.w3.org/2000/svg', 'g')
  svg.appendChild(numberGroup)
  host.appendChild(svg)
  numberLayer = svg
  return svg
}

// WHICH ATOMS EXIST AND WHAT THEY ARE, with no coordinates in it: a drag
// moves atoms without invalidating a numbering, an edit invalidates it.
// Insertion order, never sorted -- undo re-inserts a deleted atom under its
// original id at the END of the Map.
function atomTopologyKey(struct) {
  if (!struct) return null
  const parts = []
  struct.atoms.forEach(function (atom, id) {
    parts.push(id + ':' + (atom.label || ''))
  })
  parts.push('b' + struct.bonds.size)
  return parts.join('|')
}

// THE KEY PYTHON CAN ALSO COMPUTE, which the one above is not: it carries
// pool ids, and Python has never seen them. Elements in MOLFILE POSITION
// order plus the bond count, so the two sides can compare what they are
// each holding.
//
// **WITHOUT THIS THE PAGE CANNOT SPOT A STALE PAYLOAD.** Labels computed for
// the structure before an edit resolve perfectly well against the structure
// after it whenever the atom count did not shrink -- every number then lands
// on a plausible wrong atom, which is the failure the fail-closed check was
// supposed to prevent and did not. The generation counter cannot see it
// either: a later payload is not necessarily a payload for what is on
// screen.
function atomElementKey(struct) {
  if (!struct) return null
  const parts = []
  struct.atoms.forEach(function (atom) {
    parts.push(atom.label || '*')
  })
  return parts.join(',') + '|b' + struct.bonds.size
}

function clearAtomNumbers() {
  if (numberLayer) {
    numberLayer.style.display = 'none'
    while (numberGroup.firstChild) numberGroup.removeChild(numberGroup.firstChild)
  }
  numberState.labels = null
  numberState.topology = null
  numberState.fingerprint = null
  numberState.drawn = 0
  numberState.dropped = 0
  numberState.reason = ''
  return 1
}

// FAILS CLOSED. Every label must resolve to exactly one atom of the CURRENT
// struct; if one does not, NOTHING is drawn. A partial overlay is the
// dangerous outcome -- a molecule wearing most of a numbering reads as an
// answer, and the atom that was dropped is invisible.
function showAtomNumbers(payload) {
  const struct = ketcherInstance ? ketcherInstance.editor.struct() : null
  if (!payload || !struct) return clearAtomNumbers()
  const labels = payload.labels || {}
  // The payload says which structure it is FOR. Refuse it whole if that is
  // not the structure on the canvas -- and refuse it if it does not say,
  // because an ABSENT key would disable this check silently, which is the
  // way a fail-closed guard usually stops being one. Every payload the
  // application sends carries it.
  const live = atomElementKey(struct)
  if (!payload.structure || payload.structure !== live) {
    const reason = payload.structure
      ? 'payload is for a different structure (' + payload.structure + ' vs ' + live + ')'
      : 'payload does not say which structure it is for'
    clearAtomNumbers()
    numberState.dropped = Object.keys(labels).length
    numberState.reason = reason
    return 0
  }
  const positions = Object.keys(labels)
  const resolved = []
  for (let i = 0; i < positions.length; i++) {
    const position = parseInt(positions[i], 10)
    const poolId = poolIdAt(struct.atoms, position)
    const atom = poolId === undefined ? undefined : struct.atoms.get(poolId)
    if (!atom) {
      const reason =
        'position ' + position + ' does not exist in a struct of ' + struct.atoms.size + ' atoms'
      clearAtomNumbers()
      numberState.dropped = positions.length
      numberState.reason = reason
      return 0
    }
    resolved.push({ position: position, atom: atom, text: String(labels[positions[i]]) })
  }
  numberState.generation = payload.generation || 0
  numberState.fingerprint = payload.fingerprint || null
  numberState.labels = resolved
  numberState.topology = atomTopologyKey(struct)
  numberState.dropped = 0
  numberState.reason = ''
  renderAtomNumbers()
  applyNumberTransform(electronTransform())
  watchNumberViewport()
  return 1
}

function renderAtomNumbers() {
  const layer = ensureNumberLayer()
  while (numberGroup.firstChild) numberGroup.removeChild(numberGroup.firstChild)
  const labels = numberState.labels || []
  labels.forEach(function (entry) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', 'text')
    // Up and to the right of the atom, in MODEL units, so the offset grows
    // with the drawing exactly as the glyph does. Ketcher's own labels sit
    // ON the atom, and a number stacked there is unreadable.
    //
    // **`pp.y` AS IT IS, NOT NEGATED**, which cost a driven run: the model's
    // y already grows downward, the same way the electron dots use it. With
    // the sign flipped the page reported 7 labels drawn, `dropped: 0`, and
    // the canvas showed none -- every label was mirrored off the visible
    // area. Hence `screen` in the report below.
    node.setAttribute('x', entry.atom.pp.x + 0.22)
    node.setAttribute('y', entry.atom.pp.y - 0.2)
    node.setAttribute('data-atom', String(entry.position))
    node.textContent = entry.text
    numberGroup.appendChild(node)
  })
  layer.style.display = labels.length ? '' : 'none'
  numberState.drawn = labels.length
  return layer
}

function applyNumberTransform(transform) {
  if (!numberLayer || !transform) return
  const canvas = ketcherCanvas()
  if (canvas) {
    const host = numberLayer.parentNode.getBoundingClientRect()
    const rect = canvas.getBoundingClientRect()
    numberLayer.style.left = rect.left - host.left + 'px'
    numberLayer.style.top = rect.top - host.top + 'px'
    numberLayer.style.width = rect.width + 'px'
    numberLayer.style.height = rect.height + 'px'
  }
  const rect = canvas ? canvas.getBoundingClientRect() : { left: 0, top: 0 }
  numberGroup.setAttribute(
    'transform',
    'translate(' + (transform.tx - rect.left) + ',' + (transform.ty - rect.top) +
      ') scale(' + transform.sx + ',' + transform.sy + ')'
  )
  numberState.transform = transform
}

// Pan and zoom are announced by nothing (see watchElectronViewport), and an
// EDIT must drop the labels at once rather than leave the previous
// structure's numbers on the new one -- Python sends the next set when it
// has recomputed them.
function watchNumberViewport() {
  if (numberWatching) return
  numberWatching = true
  const tick = function () {
    if (numberState.labels && ketcherInstance) {
      const struct = ketcherInstance.editor.struct()
      if (atomTopologyKey(struct) !== numberState.topology) {
        clearAtomNumbers()
        numberState.reason = 'the structure changed'
      } else {
        const transform = electronTransform()
        if (transform && !sameTransform(transform, numberState.transform)) {
          applyNumberTransform(transform)
        }
      }
    }
    window.requestAnimationFrame(tick)
  }
  window.requestAnimationFrame(tick)
}

// WHAT THE PAGE DREW, by molfile position, for a driven check: a screenshot
// cannot say whether a number landed on the atom Python meant, and the two
// id spaces agree on a freshly loaded structure and diverge after an edit.
function atomNumberReport() {
  // WHERE THE LABELS ARE, not merely that they exist. A count of 7 with
  // `dropped: 0` was reported while the canvas showed nothing, because the
  // labels were drawn off the visible area -- so the report carries the
  // canvas rect and each label's own screen box, and `onscreen` counts the
  // ones actually inside it.
  const canvas = ketcherCanvas()
  const bounds = canvas ? canvas.getBoundingClientRect() : null
  const boxes = []
  let onscreen = 0
  if (numberGroup) {
    const nodes = numberGroup.childNodes
    for (let i = 0; i < nodes.length; i++) {
      const box = nodes[i].getBoundingClientRect()
      const inside =
        !!bounds &&
        box.width > 0 &&
        box.height > 0 &&
        box.left >= bounds.left - 1 &&
        box.right <= bounds.right + 1 &&
        box.top >= bounds.top - 1 &&
        box.bottom <= bounds.bottom + 1
      if (inside) onscreen++
      boxes.push({
        position: parseInt(nodes[i].getAttribute('data-atom'), 10),
        text: nodes[i].textContent,
        left: Math.round(box.left),
        top: Math.round(box.top),
        width: Math.round(box.width),
        height: Math.round(box.height),
        inside: inside,
      })
    }
  }
  return JSON.stringify({
    generation: numberState.generation,
    fingerprint: numberState.fingerprint,
    drawn: numberState.drawn,
    onscreen: onscreen,
    dropped: numberState.dropped,
    reason: numberState.reason,
    canvas: bounds
      ? { left: Math.round(bounds.left), top: Math.round(bounds.top),
          width: Math.round(bounds.width), height: Math.round(bounds.height) }
      : null,
    screen: boxes,
  })
}

// --- CIP stereo descriptors ----------------------------------------------
//
// R/S and E/Z, as CALCULATED ANNOTATION STATE rather than as a one-shot
// edit. Reported as a bug: "if a molecule is changed while the label is
// turned on, it won't update... it will only update once the R/S option is
// clicked again".
//
// **THE TOOLBAR BUTTON IS THE WRONG DOOR, and it is measurably wrong.**
// The app used to reach this through Ketcher's own "Calculate CIP" button.
// Measured against this bundle, that route fires a `change` -- ASYNCHRONOUSLY,
// so nothing can correlate it with the click that caused it -- and grows
// Ketcher's own undo history 3 -> 4. A `change` becomes an
// EditStructureCommand on the application's stack, so recomputing after
// every edit that way would leave an undo step per edit that undoes to
// nothing visible, and no safe way to tell that step from a real one.
//
// `ketcher.indigo.calculateCip(struct)` is the door that works. Measured:
//
//     returns                a Promise resolving to a REPLACEMENT Struct
//                            carrying the cip fields, on ITS OWN dense
//                            pool -- see copyCipByPosition below, which is
//                            where the first version of this went wrong
//     change events          0, synchronously and after settling
//     Ketcher history        undo 1 -> 1, unchanged
//     the live struct        UNTOUCHED -- nothing is applied for you
//
// So the whole flow is compute, clear, copy the fields across, redraw --
// and `render.update(true)` fires no `change` either, which the rotation
// preview in this same file already relies on. End to end: 0 change
// events, no history growth, no undo entry, and therefore no recursion to
// guard against.
//
// **CLEAR BEFORE COPYING, ALWAYS.** A centre that stops being a
// stereocentre keeps its old `cip` otherwise, and a stale (S) beside a
// structure that no longer has one is the worst form of this bug -- it
// looks exactly like an answer. Measured on the fixture: delete the amine
// and the canvas still reads `(S)` until the fields are wiped; after a
// clear-then-recompute it reads `(E)` alone, which is correct.
let cipGeneration = 0
const cipWork = { refreshes: 0, applied: 0, superseded: 0, failed: 0 }

function wipeCipFields(struct) {
  struct.atoms.forEach(function (atom) { delete atom.cip })
  struct.bonds.forEach(function (bond) { delete bond.cip })
}

// **BY POSITION, NEVER BY POOL ID**, and this is the second time this
// project has paid for that distinction -- see molfilePosition() above.
//
// `calculateCip` round-trips the struct through indigo, which parses the
// answer back into a POOL STARTING AT ZERO. The live struct's pool only
// starts at zero until the first deletion. Measured on a molecule with one
// atom erased:
//
//     live pool          [1, 2, 3, 4, 5, 6]     the stereocentre is id 3
//     calculateCip's     [0, 1, 2, 3, 4, 5]     the stereocentre is id 2
//
// so copying by id wrote the descriptor onto the atom one position early.
// Reported from the running app as the label appearing "way to the left of
// the molecule" -- on a ring carbon nowhere near the centre -- and fixed by
// pressing Ctrl+Z, because undo reloads through `setMolecule`, which
// rebuilds the pool dense and makes the two agree again by coincidence.
//
// **A FRESH LOAD HIDES IT COMPLETELY**, which is exactly how it shipped: a
// probe that loads a molblock and reads the ids straight back sees two
// dense pools and reports a perfect match. So does a check that only asks
// whether each id EXISTS in the target -- both pools have the same SIZE, so
// every lookup succeeds and every one of them is off by one.
//
// INSERTION ORDER on both sides, never sorted: the molfile is written in
// the live struct's order and parsed back in that same order, and undo can
// leave a pool out of numeric order (ids running [1,2,3,4,5,0]).
function copyCipByPosition(computedPool, computedIds, livePool, liveIds) {
  computedIds.forEach(function (computedId, position) {
    const source = computedPool.get(computedId)
    const target = livePool.get(liveIds[position])
    if (target && source && source.cip) target.cip = source.cip
  })
}

function clearCipLabels() {
  if (!ketcherInstance) return
  // Bumped so a calculation already in flight cannot land after the
  // display has been switched off and redraw what was just removed.
  cipGeneration++
  const editor = ketcherInstance.editor
  wipeCipFields(editor.struct())
  editor.render.update(true)
}

function refreshCipLabels() {
  if (!ketcherInstance) return
  cipWork.refreshes++
  const generation = ++cipGeneration
  const editor = ketcherInstance.editor
  const live = editor.struct()
  ketcherInstance.indigo.calculateCip(live).then(
    function (computed) {
      // **TWO GUARDS, AND THEY CATCH DIFFERENT THINGS.** The generation
      // covers a newer refresh (or a clear) issued while this one was in
      // flight -- the superseded-build race the conformer gallery already
      // records. The struct IDENTITY covers a `setMolecule` landing
      // meanwhile: that builds a fresh Struct from a pool starting at
      // zero, so copying this answer onto it would write one molecule's
      // descriptors onto another's atoms and be entirely plausible.
      if (generation !== cipGeneration || editor.struct() !== live) {
        cipWork.superseded++
        return
      }
      // Wiped BEFORE the length check, so a structure this cannot answer
      // for shows nothing rather than the previous structure's labels.
      wipeCipFields(live)
      const liveAtoms = Array.from(live.atoms.keys())
      const liveBonds = Array.from(live.bonds.keys())
      const computedAtoms = Array.from(computed.atoms.keys())
      const computedBonds = Array.from(computed.bonds.keys())
      if (liveAtoms.length !== computedAtoms.length ||
          liveBonds.length !== computedBonds.length) {
        cipWork.failed++
      } else {
        copyCipByPosition(computed.atoms, computedAtoms, live.atoms, liveAtoms)
        copyCipByPosition(computed.bonds, computedBonds, live.bonds, liveBonds)
        cipWork.applied++
      }
      editor.render.update(true)
    },
    function (error) {
      // The structure cannot be read -- leave the labels cleared rather
      // than leaving the previous structure's on screen.
      cipWork.failed++
      console.warn('[ketcher-host] CIP calculation failed: ' + error)
    },
  )
}

// MOLFILE POSITIONS, not pool ids, for the same reason every other value
// crossing this boundary is translated -- see molfilePosition(). A test
// reading this is asking what the PAGE drew, in the index space Python
// speaks, which is the distinction the gallery overlay work turned on.
function cipLabels() {
  if (!ketcherInstance) return JSON.stringify({ atoms: [], bonds: [] })
  const struct = ketcherInstance.editor.struct()
  const atoms = []
  const bonds = []
  struct.atoms.forEach(function (atom, id) {
    if (atom.cip) atoms.push([molfilePosition(struct.atoms, id), atom.cip])
  })
  struct.bonds.forEach(function (bond, id) {
    if (bond.cip) bonds.push([molfilePosition(struct.bonds, id), bond.cip])
  })
  return JSON.stringify({ atoms: atoms, bonds: bonds })
}

function handleKetcherInit(ketcher) {
  ketcherInstance = ketcher
  window.ketcher = ketcher // used by Python's fire-and-forget runJavaScript calls (e.g. setMolecule)
  // The rotation mode is driven from Python. **This assignment is what
  // keeps the code in the bundle at all**: without a reference reachable
  // from the entry point, vite tree-shakes every rotation function away
  // and the feature is silently absent -- which is exactly what
  // test_ketcher_bundle_is_current.py caught the first time round.
  window.openchemRotation = {
    enter: enterRotationMode,
    leave: leaveRotationMode,
    angles: function () {
      return JSON.stringify(rotationAngles)
    },
  }
  // Same reason as the rotation assignment above: without a reference
  // reachable from the entry point vite tree-shakes the whole overlay
  // away and the feature is silently absent.
  window.openchemElectrons = {
    set: setElectronOverlay,
    refresh: function () {
      refreshElectrons(true)
    },
    work: function () {
      return JSON.stringify(electronWork)
    },
    resetWork: function () {
      electronWork.placements = 0
      electronWork.labelMeasurements = 0
      electronWork.transforms = 0
      return 1
    },
    state: function () {
      return JSON.stringify({
        mode: electronState.mode,
        refused: !!(electronState.payload && electronState.payload.refused),
        placement: (electronState.placement || []).map(function (entry) {
          return { position: entry.position, pairs: entry.pairs, dots: entry.dots }
        }),
      })
    },
  }
  // Third global, same reason as the two above: without a reference
  // reachable from the entry point vite tree-shakes the whole thing away
  // and the feature is silently absent.
  window.openchemCip = {
    refresh: refreshCipLabels,
    clear: clearCipLabels,
    labels: cipLabels,
    work: function () {
      return JSON.stringify(cipWork)
    },
    resetWork: function () {
      cipWork.refreshes = 0
      cipWork.applied = 0
      cipWork.superseded = 0
      cipWork.failed = 0
      return 1
    },
  }
  // Fifth global, same reason as the four above: without a reference
  // reachable from the entry point vite tree-shakes the whole thing away
  // and the feature is silently absent.
  window.openchemAtomNumbers = {
    show: showAtomNumbers,
    clear: clearAtomNumbers,
    report: atomNumberReport,
  }
  window.openchemSelection = {
    set: selectAtomsByPosition,
    report: selectionReport,
  }
  tryWireBridge()
}

if (window.qt && window.qt.webChannelTransport) {
  // eslint-disable-next-line no-undef
  new QWebChannel(window.qt.webChannelTransport, (channel) => {
    bridgeObject = channel.objects.bridge
    // Exposed so Python-injected scripts can route a Promise's resolved
    // value back through the bridge: QWebEnginePage.runJavaScript's own
    // callback does NOT await Promises in this Qt build, it returns
    // immediately with an empty result. See getMolblock() in
    // ui/widgets/ketcher_editor_backend.py.
    window.__openchemBridge = bridgeObject
    tryWireBridge()
  })
}

function App() {
  return (
    <Editor
      staticResourcesUrl=""
      structServiceProvider={structServiceProvider}
      errorHandler={(message) => console.error('[ketcher]', message)}
      onInit={handleKetcherInit}
    />
  )
}

createRoot(document.getElementById('root')).render(<App />)
