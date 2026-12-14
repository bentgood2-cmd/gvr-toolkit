import Mathlib.Topology.Order.ScottTopology

open Set
variable {α β : Type*}
namespace Topology
namespace IsScottHausdorff
variable {s : Set α} {D : Set (Set α)} [Preorder α] [t : TopologicalSpace α]
section General
variable [IsScottHausdorff α D]
end General
section univ
variable [IsScottHausdorff α univ]
end univ
end IsScottHausdorff
section Scott
section Preorder
variable (α) (D) [Preorder α] [TopologicalSpace α]
end Preorder
namespace IsScott
section Preorder
variable (α) (D) [Preorder α] [TopologicalSpace α]
variable {α} {D} {s : Set α} {a : α}
variable [Preorder β] [TopologicalSpace β] [IsScott β univ] {f : α → β}

theorem lhs_scottContinuousOn_iff_continuous {D : Set (Set α)} [Topology.IsScott α D]
    (hD : ∀ a b : α, a ≤ b → {a, b} ∈ D) : ScottContinuousOn D f ↔ Continuous f := by
  refine ⟨fun h ↦ continuous_def.2 fun u hu ↦ ?_, ?_⟩
  · rw [isOpen_iff_isUpperSet_and_dirSupInaccOn (D := D)]
    exact ⟨(isUpperSet_of_isOpen (D := univ) hu).preimage (h.monotone D hD),
      fun t h₀ hd₁ hd₂ a hd₃ ha ↦ image_inter_nonempty_iff.mp <|
        (isOpen_iff_isUpperSet_and_dirSupInaccOn (D := univ).mp hu).2 trivial (Nonempty.image f hd₁)
        (directedOn_image.mpr (hd₂.mono @(h.monotone D hD))) (h h₀ hd₁ hd₂ hd₃) ha⟩
  · refine fun hf t h₀ d₁ d₂ a d₃ ↦
      ⟨(monotone_of_continuous (D := D) hf).mem_upperBounds_image d₃.1,
      fun b hb ↦ ?_⟩
    by_contra h
    let u := (Iic b)ᶜ
    have hu : IsOpen (f ⁻¹' u) := isClosed_Iic.isOpen_compl.preimage hf
    rw [isOpen_iff_isUpperSet_and_dirSupInaccOn (D := D)] at hu
    obtain ⟨c, hcd, hfcb⟩ := hu.2 h₀ d₁ d₂ d₃ h
    simp only [upperBounds, mem_image, forall_exists_index, and_imp, forall_apply_eq_imp_iff₂,
      mem_ofPred] at hb
    exact hfcb <| hb _ hcd

end Preorder
end IsScott
end Scott
end Topology
