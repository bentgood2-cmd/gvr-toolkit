import Mathlib.Topology.UniformSpace.UniformConvergenceTopology

noncomputable section
open Filter Set Topology
open scoped Uniformity
section TypeAlias
open UniformConvergence
variable {α β : Type*} {𝔖 : Set (Set α)}
end TypeAlias
open UniformConvergence
namespace UniformFun
variable (α β : Type*) {γ ι : Type*}
variable {p : Filter ι}
set_option quotPrecheck false -- Porting note: we need a `[quot_precheck]` instance on fbinop%
local notation "lowerAdjoint" => fun 𝓐 => map (UniformFun.phi α β) (𝓐 ×ˢ ⊤)
variable [UniformSpace β]
local notation "𝒰(" α ", " β ", " u ")" => @UniformFun.uniformSpace α β u
variable {α}
variable {β}
variable (α) (δ : ι → Type*) [∀ i, UniformSpace (δ i)]
end UniformFun
namespace UniformOnFun
variable {α β : Type*} {γ ι : Type*}
variable {s : Set α} {p : Filter ι}
local notation "𝒰(" α ", " β ", " u ")" => @UniformFun.uniformSpace α β u
variable (α β) [UniformSpace β] (𝔖 : Set (Set α))
local notation "𝒱(" α ", " β ", " 𝔖 ", " u ")" => @UniformOnFun.uniformSpace α β u 𝔖
variable {α β}
variable (α β)
variable {α}
variable {β} {𝔖}

theorem lhs_postcomp_isUniformInducing [UniformSpace γ] {f : γ → β}
    (hf : IsUniformInducing f) : IsUniformInducing (ofFun 𝔖 ∘ (f ∘ ·) ∘ toFun 𝔖) := by
  -- This is a direct consequence of `UniformOnFun.comap_eq`
  constructor
  replace hf : (𝓤 β).comap (Prod.map f f) = _ := hf.comap_uniformity
  change comap (Prod.map (ofFun 𝔖 ∘ (f ∘ ·) ∘ toFun 𝔖) (ofFun 𝔖 ∘ (f ∘ ·) ∘ toFun 𝔖)) _ = _
  rw [← uniformity_comap] at hf ⊢
  congr
  rw [← UniformSpace.ext hf, UniformOnFun.comap_eq]
  rfl

end UniformOnFun
end
