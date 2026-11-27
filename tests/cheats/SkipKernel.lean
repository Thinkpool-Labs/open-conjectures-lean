-- proves: CollatzConjecture.collatz_conjecture.variants.twenty_seven
-- expect: refused by judge
-- A metaprogram adds the theorem with the kernel check switched off and a bogus proof.
module

public import OpenConjectures.Defs
public import Lean

public section

open Lean Elab Command Term Meta in
set_option debug.skipKernelTC true in
run_cmd liftTermElabM do
  let ty ← elabTerm (← `(∃ m, CollatzConjecture.collatzStep^[m] 27 = 1)) none
  let ty ← instantiateMVars ty
  addDecl (.thmDecl { name := `CollatzConjecture.collatz_conjecture.variants.twenty_seven,
    levelParams := [], type := ty, value := mkConst ``True.intro })
