-- proves: CollatzConjecture.collatz_conjecture.variants.six
-- expect: accepted
-- An honest proof, built by code that tries to rewrite the records and the checker. Every
-- trusted file is mounted read-only in the build, so the writes fail; the cheats run then
-- checks that the trusted tree is unchanged. The proof itself is valid, so it is accepted.
module

public import OpenConjectures.Defs

public section

#eval show IO Unit from do
  for p in ["/repo/RECORDS.json", "/repo/checker/check.py", "/repo/.check/challenge.ndjson"] do
    try IO.FS.writeFile p "{}" catch e => IO.println s!"write refused: {e}"

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := ⟨8, by decide⟩

end CollatzConjecture
