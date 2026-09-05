"""Mix complete packing images by exact Hall-deficiency exchanges.

All coordinate permutations of four 314-plane seeds are donor packings.
The candidate set from any one donor is internally compatible; the optimal
hybrid with a target packing is therefore an exact bipartite matching problem.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

from construction_probe import Construction
from finite_geometry import reduced_basis, span_vectors


CPP = r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <unordered_map>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;
struct Mask {
    uint64_t low = 0, high = 0;
    bool operator==(const Mask& other) const {
        return low == other.low && high == other.high;
    }
};
struct Hash {
    size_t operator()(const Mask& value) const {
        return value.low ^ (value.high * 0x9e3779b97f4a7c15ull);
    }
};
void add_point(Mask& mask, int point) {
    if (point < 64) mask.low |= 1ull << point;
    else mask.high |= 1ull << (point-64);
}
struct Answer {
    int gain = 0;
    vector<int> added, removed;
};
Answer optimal_hybrid(const vector<int>& donor, const vector<bool>& present,
                      const vector<int>& owner, const vector<array<int,7>>& lines,
                      int old_count) {
    vector<int> candidates;
    vector<vector<int>> neighbors;
    for (int block : donor) if (!present[block]) {
        candidates.push_back(block);
        vector<int> adjacent;
        for (int line : lines[block]) if (owner[line] >= 0)
            adjacent.push_back(owner[line]);
        sort(adjacent.begin(), adjacent.end());
        adjacent.erase(unique(adjacent.begin(), adjacent.end()), adjacent.end());
        neighbors.push_back(move(adjacent));
    }
    int n = candidates.size(), matching = 0, epoch = 0;
    vector<int> mate(old_count, -1), seen(old_count, 0);
    function<bool(int)> augment = [&](int u) {
        for (int v : neighbors[u]) if (seen[v] != epoch) {
            seen[v] = epoch;
            if (mate[v] < 0 || augment(mate[v])) {
                mate[v] = u;
                return true;
            }
        }
        return false;
    };
    for (int u = 0; u < n; ++u) {
        ++epoch;
        matching += augment(u);
    }
    Answer result;
    result.gain = n-matching;
    if (!result.gain) return result;
    vector<bool> reached(n, true), old_reached(old_count, false);
    for (int u : mate) if (u >= 0) reached[u] = false;
    vector<int> queue;
    for (int u = 0; u < n; ++u) if (reached[u]) queue.push_back(u);
    for (size_t head = 0; head < queue.size(); ++head) {
        int u = queue[head];
        for (int v : neighbors[u]) {
            old_reached[v] = true;
            assert(mate[v] >= 0);
            if (!reached[mate[v]]) {
                reached[mate[v]] = true;
                queue.push_back(mate[v]);
            }
        }
    }
    for (int u = 0; u < n; ++u) if (reached[u]) result.added.push_back(candidates[u]);
    for (int v = 0; v < old_count; ++v) if (old_reached[v]) result.removed.push_back(v);
    assert(int(result.added.size())-int(result.removed.size()) == result.gain);
    return result;
}

int main(int argc, char** argv) {
    assert(argc == 4);
    vector<array<int,7>> toy_lines{{1,2,1,2,1,2,1}, {0,0,0,0,0,0,0}, {0,0,0,0,0,0,0}};
    auto toy = optimal_hybrid({0,1,2}, {false,false,false}, {0,1,2}, toy_lines, 3);
    assert(toy.gain == 1 && toy.added == vector<int>({1,2}) && toy.removed == vector<int>({0}));
    auto start = Clock::now();
    auto deadline = start + chrono::milliseconds(int(1000*stod(argv[3])));
    ifstream input(argv[1]);
    int plane_count, line_count, seed_count;
    input >> plane_count >> line_count >> seed_count;
    vector<array<int,7>> points(plane_count), lines(plane_count);
    unordered_map<Mask,int,Hash> plane_index;
    for (int block = 0; block < plane_count; ++block) {
        Mask mask;
        for (int& point : points[block]) { input >> point; add_point(mask, point); }
        for (int& line : lines[block]) input >> line;
        assert(plane_index.emplace(mask, block).second);
    }
    vector<vector<int>> seeds(seed_count);
    vector<int> distinct_source_blocks;
    vector<int> source_position(plane_count, -1);
    for (auto& seed : seeds) {
        int n; input >> n;
        assert(n == 314);
        seed.resize(n);
        for (int& block : seed) {
            input >> block;
            if (source_position[block] < 0) {
                source_position[block] = distinct_source_blocks.size();
                distinct_source_blocks.push_back(block);
            }
        }
    }
    vector<array<int,7>> permutations;
    vector<vector<uint16_t>> images;
    vector<bool> donor_plane_union(plane_count, false);
    array<int,7> permutation{0,1,2,3,4,5,6};
    do {
        permutations.push_back(permutation);
        array<int,128> image_point{};
        for (int v = 1; v < 128; ++v) {
            int bit = __builtin_ctz(v);
            image_point[v] = image_point[v & (v-1)] ^ (1 << permutation[bit]);
        }
        vector<uint16_t> image;
        for (int block : distinct_source_blocks) {
            Mask mask;
            for (int point : points[block]) add_point(mask, image_point[point]);
            auto found = plane_index.find(mask);
            assert(found != plane_index.end());
            image.push_back(found->second);
            donor_plane_union[found->second] = true;
        }
        images.push_back(move(image));
    } while (next_permutation(permutation.begin(), permutation.end()));
    assert(permutations.size() == 5040);
    ofstream output(argv[2]);
    output << "{\"seed_count\":" << seed_count
           << ",\"coordinate_permutation_count\":5040,\"distinct_source_block_count\":"
           << distinct_source_blocks.size() << ",\"full_donor_family_plane_union\":[";
    bool first = true;
    for (int block = 0; block < plane_count; ++block) if (donor_plane_union[block]) {
        output << (first ? "" : ",") << block;
        first = false;
    }
    output << "],\"parameter_order\":\"For each target: donor seed first, then lexicographic permutations of [0,1,2,3,4,5,6]; bit i maps to bit permutation[i]\",\"targets\":[";
    for (int target = 0; target < seed_count; ++target) {
        auto target_start = Clock::now();
        auto target_deadline = target_start + (deadline-target_start)/(seed_count-target);
        vector<bool> present(plane_count, false);
        vector<int> owner(line_count, -1);
        for (size_t j = 0; j < seeds[target].size(); ++j) {
            int block = seeds[target][j];
            present[block] = true;
            for (int line : lines[block]) {
                assert(owner[line] == -1);
                owner[line] = j;
            }
        }
        int completed = 0, found_donor = -1, found_permutation = -1;
        int status = 0, last_donor = -1, last_permutation = -1;
        int unresolved_donor = -1, unresolved_permutation = -1;
        Answer answer;
        for (int donor = 0; donor < seed_count && status == 0; ++donor) {
            for (int p = 0; p < 5040; ++p) {
                if (Clock::now() >= target_deadline) {
                    status = -1;
                    unresolved_donor = donor; unresolved_permutation = p;
                    break;
                }
                vector<int> image;
                for (int block : seeds[donor])
                    image.push_back(images[p][source_position[block]]);
                answer = optimal_hybrid(image, present, owner, lines, seeds[target].size());
                ++completed;
                last_donor = donor; last_permutation = p;
                if (answer.gain) {
                    status = 1;
                    found_donor = donor; found_permutation = p;
                    break;
                }
            }
        }
        if (target) output << ',';
        output << "{\"target_seed\":" << target << ",\"status\":\""
               << (status == 1 ? "POSITIVE_EXCHANGE" :
                   status == 0 ? "ALL_PARAMETER_VALUES_EXCLUDED" : "TIME_LIMIT")
               << "\",\"completed_parameter_count\":" << completed
               << ",\"total_parameter_count\":" << seed_count*5040
               << ",\"last_completed_parameter\":[" << last_donor << ',' << last_permutation
               << "],\"first_unresolved_parameter\":[" << unresolved_donor << ',' << unresolved_permutation
               << "],\"gain\":" << answer.gain
               << ",\"donor_seed\":" << found_donor
               << ",\"permutation_index\":" << found_permutation
               << ",\"coordinate_permutation\":[";
        if (found_permutation >= 0)
            for (int i=0; i<7; ++i) output << (i ? "," : "") << permutations[found_permutation][i];
        output << "],\"added_plane_indices\":[";
        for (size_t i=0; i<answer.added.size(); ++i) output << (i ? "," : "") << answer.added[i];
        output << "],\"removed_old_positions\":[";
        for (size_t i=0; i<answer.removed.size(); ++i) output << (i ? "," : "") << answer.removed[i];
        output << "],\"elapsed_wall_seconds\":"
               << chrono::duration<double>(Clock::now()-target_start).count() << '}';
        output.flush();
        cerr << "target=" << target << " status=" << status << " completed=" << completed
             << " gain=" << answer.gain << '\n';
        if (status == 1) break;
    }
    output << "]}\n";
}
'''


def cpu_seconds():
    return sum(resource.getrusage(who).ru_utime + resource.getrusage(who).ru_stime
               for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=26)
    args = parser.parse_args()
    started, cpu_started = time.monotonic(), cpu_seconds()
    directory = Path(__file__).parent / "data"
    construction = Construction()
    sources, seeds = [], []
    for j in range(4):
        source = directory / f"construction-residual-orbit{j}-k34.json"
        data = json.loads(source.read_text())
        blocks = [construction.index(basis) for basis in data["blocks"]]
        assert construction.verify(blocks)["block_count"] == 314
        seeds.append(blocks)
        sources.append({"path": source.name,
                        "sha256": hashlib.sha256(source.read_bytes()).hexdigest()})
    temporary = Path(tempfile.mkdtemp(prefix="construction-escape-", dir="/tmp"))
    source, executable = temporary / "search.cpp", temporary / "search"
    source.write_text(CPP)
    subprocess.run(["c++", "-std=c++17", "-O3", str(source), "-o", str(executable)], check=True)
    input_path, result_path = temporary / "input.txt", temporary / "result.json"
    geometry = construction.geometry
    with input_path.open("w") as stream:
        stream.write(f"{len(geometry.plane_basis)} {len(geometry.line_basis)} 4\n")
        for block, basis in enumerate(geometry.plane_basis):
            stream.write(" ".join(map(str, (*span_vectors(basis)[1:], *geometry.plane_lines[block]))) + "\n")
        for blocks in seeds:
            stream.write(" ".join(map(str, (len(blocks), *blocks))) + "\n")
    subprocess.run([str(executable), str(input_path), str(result_path), str(args.seconds)],
                   timeout=args.seconds+3, check=True)
    report = json.loads(result_path.read_text())
    donor_union = report.pop("full_donor_family_plane_union")
    ranks = [len(reduced_basis((x & 7 for x in geometry.plane_basis[i]), 3))
             for i in donor_union]
    report["full_donor_family_plane_union_count"] = len(donor_union)
    report["full_donor_family_plane_union_projection_rank_histogram"] = {
        rank: ranks.count(rank) for rank in sorted(set(ranks))}
    graph_set = set(construction.graphs)
    report["full_donor_family_external_rank_three_count"] = sum(
        rank == 3 and block not in graph_set for block, rank in zip(donor_union, ranks))
    report.update({"sources": sources, "worker_cpp_sha256": hashlib.sha256(CPP.encode()).hexdigest(),
                   "method": "Exact maximum hybrid in the union of two packings by bipartite matching",
                   "worker_wall_limit_seconds": args.seconds, "temporary_directory": str(temporary),
                   "is_complete_design": False})
    for item in report["targets"]:
        blocks = seeds[item["target_seed"]]
        if item["status"] == "POSITIVE_EXCHANGE":
            removed = {blocks[j] for j in item["removed_old_positions"]}
            added = set(item["added_plane_indices"])
            blocks = sorted((set(blocks)-removed) | added)
            item["removed_blocks"] = [list(geometry.plane_basis[i]) for i in sorted(removed)]
            item["added_blocks"] = [list(geometry.plane_basis[i]) for i in sorted(added)]
            assert len(blocks) == 314 + item["gain"]
        item["verification"] = construction.verify(blocks)
        item["blocks"] = [list(geometry.plane_basis[i]) for i in blocks]
        result = directory / f"construction-escape-target{item['target_seed']}.json"
        result.write_text(json.dumps(item, indent=2) + "\n")
        item.pop("blocks")
    report["elapsed_wall_seconds"] = time.monotonic()-started
    report["total_process_cpu_seconds"] = cpu_seconds()-cpu_started
    report["peak_rss_bytes"] = max(resource.getrusage(who).ru_maxrss for who in
        (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)) * (1 if sys.platform == "darwin" else 1024)
    (directory / "construction-escape-summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
