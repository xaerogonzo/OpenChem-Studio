### Polymer S-group templates keep STY on Insert

- Template Library ships two propane SRU/SUP drawings. Insert combines the canvas in RDKit and loads it with `setMolecule`, because Ketcher `addFragment` still drops every `M  STY` line.
