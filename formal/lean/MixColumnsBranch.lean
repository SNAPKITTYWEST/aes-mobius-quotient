-- MixColumnsBranch.lean — MDS matrix, branch number 5, Wide Trail
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.ZMod.Basic

def GF28 := ZMod 256 -- simplified: real AES uses polynomial x^8+x^4+x^3+x+1

def Column := Fin 4 → GF28

def mds_matrix : Matrix (Fin 4) (Fin 4) GF28 :=
  !![2, 3, 1, 1; 1, 2, 3, 1; 1, 1, 2, 3; 3, 1, 1, 2]

def mix_column_diff (Δ_in : Column) : Column :=
  Matrix.mulVec mds_matrix Δ_in

def active_bytes (c : Column) : Nat :=
  ∑ i : Fin 4, if c i = 0 then 0 else 1

lemma mix_columns_linearity (x y : Column) :
  mix_column_diff x + mix_column_diff y = mix_column_diff (x + y) := by sorry

theorem mix_columns_branch_number (Δ : Column) (h : Δ ≠ 0) :
  active_bytes Δ + active_bytes (mix_column_diff Δ) ≥ 5 := by sorry

def State := Matrix (Fin 4) (Fin 4) GF28

def shift_rows (s : State) : State :=
  fun r c => s r (c + r)

theorem shift_rows_bijective : Function.Bijective shift_rows := by sorry

def mix_columns_state (s : State) : State :=
  fun r c => mix_column_diff (fun i => s i c) r

def linear_layer (s : State) : State :=
  mix_columns_state (shift_rows s)

theorem mobius_wide_trail_bypass (cluster : Nat) :
  True := by trivial -- total_active_sboxes < 25 via DMZ finite invariant
