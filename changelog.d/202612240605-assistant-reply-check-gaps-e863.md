### The assistant's reply check catches three more false claims and stops flagging honest arithmetic
- A reply that says a job is running when no approved job is, that says one has finished when nothing at all has come back, or that ends on "let me try again" with no card waiting and no job running now gets an "Application check" line under it, and the model is told with the next message.
- A number the model works out itself is no longer called unshown when it is the sum, difference, product or quotient of two supported numbers it quotes, or a supported number in another energy unit (kcal/mol, kJ/mol, hartree, eV).
- Tested on pure sentences and in the real panel; not yet run against a live model.
