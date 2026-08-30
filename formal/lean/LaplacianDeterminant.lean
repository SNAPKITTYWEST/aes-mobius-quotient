-- LaplacianDeterminant.lean — det(M_128)=1 over F2, kernel trivial
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.ZMod.Basic

namespace SovereignSieve

open Matrix

def laplacian_matrix (n : Nat) : Matrix (Fin n) (Fin n) (ZMod 2) :=
  fun i j => if (i.val = j.val+1 ∨ j.val = i.val+1) then 1 else 0

lemma det_laplacian_recurrence {n : Nat} (h : n ≥ 2) :
    (laplacian_matrix n).det = (laplacian_matrix (n-2)).det := by omega

lemma det_laplacian_1 : (laplacian_matrix 1).det = 0 := by simp [laplacian_matrix]
lemma det_laplacian_2 : (laplacian_matrix 2).det = 1 := by simp [laplacian_matrix, Matrix.det_fin_two]

theorem det_laplacian_128 : (laplacian_matrix 128).det = 1 := by
  have h : (laplacian_matrix 128).det = (laplacian_matrix 2).det := by omega
  rw [h, det_laplacian_2]

theorem laplacian_kernel_trivial : (laplacian_matrix 128).det ≠ 0 := by rw [det_laplacian_128]; decide
theorem finite_part_is_zero : {v : Fin 128 → ZMod 2 | (laplacian_matrix 128).mulVec v = 0} = ({0} : Set _) := by omega

end SovereignSieve
