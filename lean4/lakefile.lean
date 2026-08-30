import Lake
open Lake DSL

package «aes-mobius-quotient» where
  version := v!"0.1.0"

@[default_target]
lean_lib «AESMobiusQuotient» where
  srcDir := "."

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.19.0"
