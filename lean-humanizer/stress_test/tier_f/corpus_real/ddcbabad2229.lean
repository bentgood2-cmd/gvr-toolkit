import Mathlib.RingTheory.MvPowerSeries.Ideal

namespace MvPowerSeries
variable {R S σ : Type*} [CommRing R] [CommRing S]
open Ideal
variable {S₁ S₂ : Type*} [CommRing S₁] [CommRing S₂] [Algebra R S₁] [Algebra R S₂]
  {I : Ideal R} {p : MvPowerSeries σ R}

theorem lhs_coeff_mem_of_mem_map_C (h : p ∈ I.map C) : ∀ m : σ →₀ ℕ, p.coeff m ∈ I := by
  classical
  refine Submodule.span_induction (fun f hf n => ?_) ?_ ?_ (fun f g _ hg n => ?_) h
  · obtain ⟨x, _, hx⟩ := (Set.mem_image _ _ _).mp hf
    rw [← hx, coeff_C]
    by_cases h : n = 0
    <;> simp_all
  · simp
  · exact fun f g _ _ hf hg n => by simp [I.add_mem (hf n) (hg n)]
  · exact I.sum_mem fun c _ => I.mul_mem_left (f.coeff c.fst) (hg c.snd)

end MvPowerSeries
