import AlphaPointBound

open BinaryFano

example : Code.bound 7 17 = 38 := by decide
example : Code.bound 7 19 = 41 := by decide

#print Submodule.IsSubspaceDesign
#print Projectivization.IsPartialSpread
#print Projectivization.IsSpread
#print pt
#print derived
#print Geometric
#print IsAlpha
#print alphas
#print nonAlphas
#check @Design.derived_spread
#print axioms Design.derived_spread
#check @Design.alpha_iff_joins
#print axioms Design.alpha_iff_joins
#check @Design.alpha_iff_all_focal
#print axioms Design.alpha_iff_all_focal
#check @alpha_partition
#print axioms alpha_partition
#check @alpha_le_39
#print axioms alpha_le_39
#check @binary_q_fano_35
#print axioms binary_q_fano_35
#check @alpha_le_32_via_code
#print axioms alpha_le_32_via_code
#check @binary_q_fano_32
#print axioms binary_q_fano_32
#check @alpha_le_28_via_code
#print axioms alpha_le_28_via_code
#check @binary_q_fano_28
#print axioms binary_q_fano_28
#check @binary_q_fano_27
#print axioms binary_q_fano_27
#check @binary_q_fano_26
#print axioms binary_q_fano_26
#check @binary_q_fano_22
#print axioms binary_q_fano_22
#check @binary_q_fano_21
#print axioms binary_q_fano_21
#check @binary_q_fano_21_explicit
#print axioms binary_q_fano_21_explicit
