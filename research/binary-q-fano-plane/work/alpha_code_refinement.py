"""Exact finite arithmetic accompanying the alpha-point bound of 32.

The q-Fano application combines the code exclusions with the separately proved
bound of 18 on spanning focal sections. No SAT search is performed.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from math import comb
from pathlib import Path


def griesmer(dimension, distance):
    return sum((distance + (1 << i) - 1) // (1 << i)
               for i in range(dimension))


def krawtchouk(length, order, weight):
    return sum((-1) ** j * comb(weight, j) * comb(length - weight, order - j)
               for j in range(max(0, order - (length - weight)),
                              min(order, weight) + 1))


def check():
    hamming = []
    for length, dimension in ((8, 5), (9, 6)):
        used = (1 << dimension) * (1 + length)
        available = 1 << length
        assert used > available
        hamming.append({"length": length, "dimension": dimension,
                        "distance_at_least": 3, "ball_union_lower_bound": used,
                        "ambient_size": available})

    assert griesmer(6, 9) == 21 > 17
    assert griesmer(6, 7) == 16 > 14
    small_obstructions = {
        17: {"residual": [17, 6, 8],
             "reason": "Exact minimum 8; residual [9,5,>=4]; puncture to forbidden [8,5,>=3]."},
        18: {"residual": [16, 6, 7],
             "reason": "Parity extension gives forbidden [17,6,>=8]."},
        20: {"residual": [14, 6, 6],
             "reason": "Exact minimum 6; residual gives forbidden [8,5,>=3]."},
        24: {"residual": [10, 6, 4],
             "reason": "Puncture to forbidden [9,6,>=3]."},
    }
    residuals = []
    for weight in range(17, 32):
        length = 34 - weight
        distance = 16 - weight // 2
        lower_bound = griesmer(6, distance)
        row = {"word_weight": weight, "residual_length": length,
               "residual_dimension": 6, "residual_distance_at_least": distance,
               "griesmer_length_lower_bound": lower_bound}
        if weight in small_obstructions:
            assert small_obstructions[weight]["residual"] == [length, 6, distance]
            row["obstruction"] = small_obstructions[weight]["reason"]
        else:
            assert lower_bound > length
            row["obstruction"] = "Griesmer length contradiction."
        residuals.append(row)

    moments = []
    for nonzero_columns, equal_pairs in ((34, 0), (34, 1), (33, 0)):
        value = (32 * nonzero_columns ** 2 - 3040 * nonzero_columns
                 + 65024 + 64 * equal_pairs)
        assert value < 0
        moments.append({"nonzero_columns": nonzero_columns,
                        "equal_nonzero_column_pairs": equal_pairs,
                        "sum_of_weight_polynomial": value})
    assert [row["sum_of_weight_polynomial"] for row in moments] == [-1344, -1280, -448]
    assert [(w - 16) * (w - 32) for w in (16, 32, 33, 34)] == [0, 0, 17, 36]

    assert griesmer(7, 17) == 38
    for length in range(35, 128):
        assert griesmer(7, length - 18) > length

    formal_spectrum = {0: 1, 16: 97, 18: 16, 24: 14}
    assert sum(formal_spectrum.values()) == 128
    dual = [sum(Fraction(count * krawtchouk(34, order, weight), 128)
                for weight, count in formal_spectrum.items())
            for order in range(35)]
    assert dual[0] == 1 and dual[1] == dual[2] == 0
    assert all(value.denominator == 1 and value >= 0 for value in dual)
    assert sum(dual) == 1 << 27

    boundary_spectrum = {0: 1, 14: 64, 16: 19, 18: 16, 20: 28}
    assert sum(boundary_spectrum.values()) == 128
    boundary_dual = [sum(Fraction(count * krawtchouk(32, order, weight), 128)
                         for weight, count in boundary_spectrum.items())
                     for order in range(33)]
    assert boundary_dual[0] == 1 and boundary_dual[1] == boundary_dual[2] == 0
    assert all(value.denominator == 1 and value >= 0 for value in boundary_dual)
    assert sum(boundary_dual) == 1 << 25
    boundary_residuals = []
    for weight in sorted(set(boundary_spectrum) - {0}):
        length, dimension, distance = 32 - weight, 6, 14 - weight // 2
        sphere_volume = sum(comb(length, j) for j in range((distance - 1) // 2 + 1))
        assert griesmer(dimension, distance) <= length
        assert (1 << dimension) * sphere_volume <= 1 << length
        boundary_residuals.append([length, dimension, distance])
    return {
        "unconditional_code_conclusion": [
            "No projective binary [34,7,d>=16] code.",
            "No projective binary [33,7,d>=15] code.",
        ],
        "q_fano_scope": "Alpha <=32 and non-alpha >=95, using the proved spanning focal bound 18; existence remains unresolved.",
        "spanning_focal_proof": "spanning-refinement.md",
        "hamming_obstruction": hamming,
        "residual_exclusion": residuals,
        "moment_contradiction": moments,
        "formal_macwilliams_feasible_spectrum": {
            "warning": "A formal enumerator only, not an actual code.",
            "primal": formal_spectrum,
            "dual": [int(value) for value in dual],
        },
        "length_32_method_boundary": {
            "warning": "A formal enumerator only; the tested residual and moment bounds do not exclude it.",
            "primal": boundary_spectrum,
            "dual": [int(value) for value in boundary_dual],
            "necessary_residual_parameters": boundary_residuals,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data/alpha-code-refinement-check.json")
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output),
                      "excluded_residual_weights": len(result["residual_exclusion"]),
                      "code_exclusions": result["unconditional_code_conclusion"],
                      "q_fano_scope": result["q_fano_scope"]}, indent=2))


if __name__ == "__main__":
    main()
