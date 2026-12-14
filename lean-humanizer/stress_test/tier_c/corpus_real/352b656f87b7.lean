import Mathlib.Order.LiminfLimsup

set_option doc.verso true
set_option doc.verso.suggestions false
open Filter Set Function
variable {α β γ ι ι' : Type*}
namespace Filter
section ConditionallyCompleteLattice
variable [ConditionallyCompleteLattice α] {s : Set α} {u : β → α}
section
variable {f : Filter β} {u : β → α} {p : β → Prop}
end
variable {f : Filter ι} {u : ι → α} {a : α}
end ConditionallyCompleteLattice
section CompleteLattice
variable [CompleteLattice α]

theorem HasBasis.lhs_blimsup_eq_iInf_iSup {p : ι → Prop} {s : ι → Set β} {f : Filter β} {u : β → α}
    (hf : f.HasBasis p s) {q : β → Prop} :
    blimsup u f q = ⨅ (i) (_ : p i), ⨆ a ∈ s i, ⨆ (_ : q a), u a := by
  simp only [blimsup_eq_limsup, (hf.inf_principal _).limsup_eq_iInf_iSup, mem_inter_iff, iSup_and,
    mem_ofPred_eq]

end CompleteLattice
end Filter
