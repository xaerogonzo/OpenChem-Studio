### Attach a one-dummy fragment at the selected atom

- Ketcher `addFragment` of `*C` still leaves the dummy. Insert of a fragment fuses it onto the selected molfile atom (`fuse_fragment`) as one undo step. User fragments are stored in `fragments.json` beside the complete-molecule library, not in `library.json`.
