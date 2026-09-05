"""Bounded exact search for profitable partial trades from two or three bundles.

The C++ worker uses Hall deficiency as an optimistic bound, then branches on
conflicting new planes. It never treats a relaxed solution as a packing.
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
#include <random>
#include <unordered_set>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;
struct Search {
    vector<vector<int>> neighbors;
    vector<uint64_t> conflicts;
    int old_count;
    uint64_t answer = 0;
    long long nodes = 0;
    Clock::time_point deadline;
    unordered_set<uint64_t> rejected;

    pair<int,uint64_t> relaxation(uint64_t active) {
        vector<int> mate(old_count, -1), seen(old_count, 0);
        int epoch = 0, matching = 0;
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
        for (uint64_t todo = active; todo; todo &= todo-1) {
            ++epoch;
            matching += augment(__builtin_ctzll(todo));
        }
        int bound = __builtin_popcountll(active) - matching;
        if (!bound) return {0, 0};
        uint64_t matched = 0;
        for (int u : mate) if (u >= 0) matched |= uint64_t(1) << u;
        uint64_t reached = active & ~matched, todo = reached;
        vector<bool> old_reached(old_count, false);
        while (todo) {
            int u = __builtin_ctzll(todo);
            todo &= todo-1;
            for (int v : neighbors[u]) {
                old_reached[v] = true;
                assert(mate[v] >= 0);
                uint64_t bit = uint64_t(1) << mate[v];
                if (!(reached & bit)) reached |= bit, todo |= bit;
            }
        }
        assert(__builtin_popcountll(reached)
               - count(old_reached.begin(), old_reached.end(), true) == bound);
        return {bound, reached};
    }

    // 1: a positive valid exchange; 0: exact exclusion; -1: timeout.
    int solve(uint64_t active) {
        if ((++nodes & 127) == 0 && Clock::now() >= deadline) return -1;
        if (rejected.count(active)) return 0;
        auto [bound, chosen] = relaxation(active);
        if (!bound) return 0;
        int best = -1, degree = 0;
        for (uint64_t todo = chosen; todo; todo &= todo-1) {
            int u = __builtin_ctzll(todo);
            int d = __builtin_popcountll(conflicts[u] & chosen);
            if (d > degree) degree = d, best = u;
        }
        if (best < 0) {
            answer = chosen;
            return 1;
        }
        int other = __builtin_ctzll(conflicts[best] & chosen);
        int first = solve(active & ~(uint64_t(1) << best));
        if (first != 0) return first;
        int second = solve(active & ~(uint64_t(1) << other));
        if (second == 0) rejected.insert(active);
        return second;
    }
};

void self_test() {
    mt19937 rng(314);
    for (int trial = 0; trial < 200; ++trial) {
        Search s;
        s.old_count = 8;
        s.neighbors.resize(8);
        s.conflicts.resize(8);
        s.deadline = Clock::now() + chrono::seconds(3);
        for (int u = 0; u < 8; ++u)
            for (int v = 0; v < 8; ++v)
                if (rng()%5 == 0) s.neighbors[u].push_back(v);
        for (int u = 0; u < 4; ++u)
            for (int v = 4; v < 8; ++v) if (rng()%3 == 0) {
                s.conflicts[u] |= 1ull << v;
                s.conflicts[v] |= 1ull << u;
            }
        bool expected = false;
        for (uint64_t mask = 1; mask < 256; ++mask) {
            uint64_t old = 0;
            bool valid = true;
            for (int u = 0; u < 8; ++u) if (mask & (1ull << u)) {
                valid &= !(s.conflicts[u] & mask);
                for (int v : s.neighbors[u]) old |= 1ull << v;
            }
            expected |= valid && __builtin_popcountll(mask) > __builtin_popcountll(old);
        }
        int actual = s.solve(255);
        assert(actual >= 0 && (actual == 1) == expected);
    }
    Search wide;
    wide.old_count = 1;
    wide.neighbors.resize(42);
    wide.conflicts.resize(42);
    wide.neighbors[40] = {0};
    wide.neighbors[41] = {0};
    wide.conflicts[40] = 1ull << 41;
    wide.conflicts[41] = 1ull << 40;
    wide.deadline = Clock::now() + chrono::seconds(1);
    assert(wide.solve((1ull << 40) | (1ull << 41)) == 0);
    wide.neighbors[41].clear();
    wide.rejected.clear();
    assert(wide.solve(1ull << 41) == 1 && wide.answer == (1ull << 41));
}

int main(int argc, char** argv) {
    assert(argc == 6);
    self_test();
    int arity = stoi(argv[4]);
    assert(arity == 2 || arity == 3);
    uint64_t seed = stoull(argv[5]);
    ifstream input(argv[1]);
    int bundle_count, count_candidates, orbit_count, line_count;
    input >> bundle_count >> count_candidates >> orbit_count >> line_count;
    assert(count_candidates == 14 * bundle_count);
    vector<int> plane_id(count_candidates);
    vector<vector<int>> line_candidates(line_count);
    for (int i = 0; i < count_candidates; ++i) {
        input >> plane_id[i];
        for (int j = 0; j < 7; ++j) {
            int line; input >> line;
            line_candidates[line].push_back(i);
        }
    }
    vector<vector<uint16_t>> cross(count_candidates, vector<uint16_t>(bundle_count));
    for (const auto& through : line_candidates)
        for (int i : through) for (int j : through)
            if (i != j) cross[i][j/14] |= uint16_t(1) << (j%14);
    vector<int64_t> base_a{0};
    vector<vector<int64_t>> base_b(bundle_count);
    for (int a = 0; a < bundle_count-arity+1; ++a) {
        int64_t next = arity == 2 ? bundle_count-a-1 :
                      (bundle_count-a-1)*(bundle_count-a-2)/2;
        base_a.push_back(base_a.back() + next);
        if (arity == 3) {
            base_b[a].push_back(0);
            for (int b = a+1; b < bundle_count-1; ++b)
                base_b[a].push_back(base_b[a].back() + bundle_count-b-1);
        }
    }
    int64_t total = base_a.back(), step = 1, offset = 0;
    if (arity == 3) {
        mt19937 rng(seed);
        do { step = rng() % total; } while (gcd(step, total) != 1);
        offset = rng() % total;
    }
    auto unrank = [&](int64_t rank) {
        int a = upper_bound(base_a.begin(), base_a.end(), rank)-base_a.begin()-1;
        int64_t remainder = rank-base_a[a];
        if (arity == 2) return vector<int>{a, int(a+1+remainder)};
        int position = upper_bound(base_b[a].begin(), base_b[a].end(), remainder)
                     - base_b[a].begin()-1;
        int b = a+1+position;
        int c = b+1+remainder-base_b[a][position];
        assert(0 <= a && a < b && b < c && c < bundle_count);
        return vector<int>{a, b, c};
    };
    double seconds = stod(argv[3]) / orbit_count;
    ofstream output(argv[2]);
    output << "{\"self_test_bruteforce_count\":200,\"tuple_arity\":" << arity
           << ",\"tuple_order\":{\"seed\":" << seed << ",\"offset\":" << offset
           << ",\"step\":" << step << ",\"modulus\":" << total
           << ",\"definition\":\"Lexicographic combination unrank of (offset + step * visit) mod modulus; visit starts at zero\"},\"orbits\":[";
    for (int orbit = 0; orbit < orbit_count; ++orbit) {
        int old_count;
        input >> old_count;
        vector<vector<int>> all_neighbors(count_candidates);
        vector<bool> present(count_candidates);
        vector<uint16_t> allowed(bundle_count, 0);
        for (int i = 0; i < count_candidates; ++i) {
            int is_present, degree;
            input >> is_present >> degree;
            present[i] = is_present;
            if (!present[i]) allowed[i/14] |= uint16_t(1) << (i%14);
            for (int j = 0; j < degree; ++j) {
                int owner; input >> owner;
                all_neighbors[i].push_back(owner);
            }
        }
        auto start = Clock::now();
        auto deadline = start + chrono::milliseconds(int(1000*seconds));
        long long checked = 0, relaxed_positive = 0, nodes = 0;
        int status = 0;
        vector<int> found_bundles, last_completed, unresolved;
        vector<int> added, removed;
        int largest_relaxed_bound = 0;
        for (int64_t visit = 0; visit < total; ++visit) {
                auto bundles = unrank((offset + step*visit) % total);
                if (Clock::now() >= deadline) {
                    status = -1; unresolved = bundles; break;
                }
                Search s;
                s.old_count = old_count;
                s.deadline = deadline;
                s.neighbors.resize(14*arity);
                s.conflicts.resize(14*arity);
                uint64_t active = 0;
                for (int side = 0; side < arity; ++side) {
                    int a = bundles[side];
                    active |= uint64_t(allowed[a]) << (14*side);
                    for (int j = 0; j < 14; ++j) {
                        s.neighbors[14*side+j] = all_neighbors[14*a+j];
                        for (int other = 0; other < arity; ++other) if (side != other)
                            s.conflicts[14*side+j] |=
                                uint64_t(cross[14*a+j][bundles[other]]) << (14*other);
                    }
                }
                auto [bound, unused] = s.relaxation(active);
                largest_relaxed_bound = max(largest_relaxed_bound, bound);
                if (bound) {
                    ++relaxed_positive;
                    status = s.solve(active);
                    nodes += s.nodes;
                }
                if (status >= 0) { ++checked; last_completed = bundles; }
                else unresolved = bundles;
                if (status == 1) {
                    found_bundles = bundles;
                    vector<bool> old_selected(old_count, false);
                    for (int j = 0; j < 14*arity; ++j) if (s.answer & (1ull << j)) {
                        int k = 14*bundles[j/14]+j%14;
                        added.push_back(plane_id[k]);
                        for (int owner : s.neighbors[j]) old_selected[owner] = true;
                    }
                    for (int j = 0; j < old_count; ++j)
                        if (old_selected[j]) removed.push_back(j);
                }
                if (status != 0) break;
        }
        double elapsed = chrono::duration<double>(Clock::now()-start).count();
        if (orbit) output << ',';
        output << "{\"orbit\":" << orbit << ",\"status\":\""
               << (status == 1 ? "POSITIVE_EXCHANGE" :
                   status == 0 ? "ALL_TUPLES_EXCLUDED" : "TIME_LIMIT")
               << "\",\"completed_tuple_count\":" << checked
               << ",\"total_tuple_count\":" << total
               << ",\"relaxed_positive_tuple_count\":" << relaxed_positive
               << ",\"largest_relaxed_bound\":" << largest_relaxed_bound
               << ",\"exact_branch_node_count\":" << nodes
               << ",\"elapsed_wall_seconds\":" << elapsed
               << ",\"bundle_indices\":[";
        for (size_t i=0; i<found_bundles.size(); ++i)
            output << (i ? "," : "") << found_bundles[i];
        output << "],\"last_completed_tuple\":[";
        for (size_t i=0; i<last_completed.size(); ++i)
            output << (i ? "," : "") << last_completed[i];
        output << "],\"first_unresolved_tuple\":[";
        for (size_t i=0; i<unresolved.size(); ++i)
            output << (i ? "," : "") << unresolved[i];
        output << "],\"added_plane_indices\":[";
        for (size_t i=0; i<added.size(); ++i) output << (i ? "," : "") << added[i];
        output << "],\"removed_old_positions\":[";
        for (size_t i=0; i<removed.size(); ++i) output << (i ? "," : "") << removed[i];
        output << "]}";
        output.flush();
        cerr << "orbit=" << orbit << " status=" << status << " pairs=" << checked
             << " relaxed_positive=" << relaxed_positive << " nodes=" << nodes
             << " added=" << added.size() << " removed=" << removed.size()
             << " seconds=" << elapsed << '\n';
    }
    output << "]}\n";
}
'''


def cpu_seconds():
    total = 0.0
    for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN):
        usage = resource.getrusage(who)
        total += usage.ru_utime + usage.ru_stime
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=48)
    parser.add_argument("--bundles", type=int, choices=(2, 3), default=2)
    parser.add_argument("--seed", type=int, default=3142026)
    args = parser.parse_args()
    started, cpu_started = time.monotonic(), cpu_seconds()
    output = Path(__file__).parent / "data"
    construction = Construction()
    trades = tuple(t for c in range(1, 16)
                   for t in construction.fixed_scalar_trades(c))
    candidates = [block for trade in trades for block in trade.added]
    assert len(candidates) == len(set(candidates)) == 6720
    seeds, source_paths = [], []
    for orbit in range(4):
        source = output / f"construction-residual-orbit{orbit}-k34.json"
        data = json.loads(source.read_text())
        blocks = [construction.index(basis) for basis in data["blocks"]]
        assert construction.verify(blocks)["block_count"] == 314
        source_paths.append(source)
        seeds.append(blocks)
    temporary = Path(tempfile.mkdtemp(prefix="partial-pair-trade-", dir="/tmp"))
    cpp, executable = temporary / "search.cpp", temporary / "search"
    cpp.write_text(CPP)
    subprocess.run(["c++", "-std=c++17", "-O3", str(cpp), "-o", str(executable)], check=True)
    input_path, result_path = temporary / "input.txt", temporary / "result.json"
    with input_path.open("w") as stream:
        stream.write(f"480 6720 4 {len(construction.geometry.line_basis)}\n")
        for block in candidates:
            stream.write(" ".join(map(str, (block, *construction.geometry.plane_lines[block]))) + "\n")
        for blocks in seeds:
            selected = set(blocks)
            owner = {line: j for j, block in enumerate(blocks)
                     for line in construction.geometry.plane_lines[block]}
            stream.write(f"{len(blocks)}\n")
            for block in candidates:
                neighbors = sorted({owner[line] for line in construction.geometry.plane_lines[block]
                                    if line in owner})
                stream.write(" ".join(map(str, (int(block in selected), len(neighbors), *neighbors))) + "\n")
    subprocess.run([str(executable), str(input_path), str(result_path), str(args.seconds),
                    str(args.bundles), str(args.seed)],
                   timeout=args.seconds + 3, check=True)
    report = json.loads(result_path.read_text())
    report.update({
        "method": "Hall-deficiency relaxation and exhaustive conflict branching",
        "candidate_family": f"Arbitrary partial subsets of any {args.bundles} distinct complete 14-plane bundles",
        "bundle_count": 480,
        "distinct_candidate_count": 6720,
        "per_orbit_wall_limit_seconds": args.seconds / 4,
        "temporary_directory": str(temporary),
        "is_complete_design": False,
    })
    for orbit, item in enumerate(report["orbits"]):
        blocks = seeds[orbit]
        item["seed"] = source_paths[orbit].name
        item["seed_sha256"] = hashlib.sha256(source_paths[orbit].read_bytes()).hexdigest()
        if item["status"] == "POSITIVE_EXCHANGE":
            removed = {blocks[j] for j in item["removed_old_positions"]}
            added = set(item["added_plane_indices"])
            blocks = sorted((set(blocks) - removed) | added)
            item["gain"] = len(blocks) - 314
            assert item["gain"] > 0
            item["bundles"] = [[trades[i].scalar, trades[i].representative]
                               for i in item["bundle_indices"]]
            item["removed_blocks"] = [list(construction.geometry.plane_basis[i]) for i in sorted(removed)]
            item["added_blocks"] = [list(construction.geometry.plane_basis[i]) for i in sorted(added)]
        item["verification"] = construction.verify(blocks)
        item["blocks"] = [list(construction.geometry.plane_basis[i]) for i in blocks]
        prefix = "partial-pair" if args.bundles == 2 else "partial-pair-three"
        result = output / f"{prefix}-orbit{orbit}.json"
        result.write_text(json.dumps(item, indent=2) + "\n")
        item.pop("blocks")
    report["elapsed_wall_seconds"] = time.monotonic() - started
    report["total_process_cpu_seconds"] = cpu_seconds() - cpu_started
    report["peak_rss_bytes"] = max(
        resource.getrusage(who).ru_maxrss for who in
        (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)
    ) * (1 if sys.platform == "darwin" else 1024)
    (output / f"{prefix}-summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
