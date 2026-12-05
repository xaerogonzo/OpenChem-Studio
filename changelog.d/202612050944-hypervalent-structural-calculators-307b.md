### Structural calculators now run on hypervalent molecules like ClF3 and IF7

- Ten structural calculators (stereocentres, stereo descriptors, stereoisomers, ring systems, structural frameworks, functional groups, rotatable bonds, tautomers, resonance forms and polar surface area) no longer refuse ClF3, BrF3, ClF5, BrF5 and IF7. Each was checked against an answer worked out by hand: no ring, no rotatable bond, no stereogenic centre, one constitution, zero polar surface.
- The Stereo Descriptors report now says "not assessed" for every atom with more than four neighbours. It used to say so only when RDKit happened to perceive a stereo element there, so IF7 read "no stereo elements" for a centre the model does not describe.
