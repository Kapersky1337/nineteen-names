// Independent exhaustive insertion check of the edited sequences in Table 8.
// One orientation per physical circle. Each row may skip intervening labels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

namespace {
using Circle = std::array<int, 19>;
using Positions = std::array<int, 20>;
using Count = std::uint64_t;
using Row = std::vector<int>;

// Sequences transcribed in tablet reading order, not table display order.
std::array<Row, 14> text = {{{1, 2, 3, 4, 5, 6, 7},
                             {7, 8},
                             {8, 9, 10, 11, 12, 13},
                             {3, 4, 6, 13, 14, 15, 19, 1},
                             {14, 15, 16, 17, 18},
                             {18, 19},
                             {2, 1, 2},
                             {3, 7},
                             {8, 6, 5, 4},
                             {7, 3, 1, 9},
                             {11, 10, 2},
                             {12, 19},
                             {12, 19, 12},
                             {14, 15, 16, 17}}};
constexpr std::array<int, 12> insertions = {13, 14, 15, 19, 16, 17, 18, 8, 9, 10, 11, 12};
constexpr unsigned forward = 1, reverse = 2, either = 3;

// A projected cyclic sequence has one strict descent in forward orientation.
// One endpoint return is legal. Any other repeated label invalidates that row.
// Removing unplaced labels preserves every possible orientation.
unsigned allowed(const Row &row, const Positions &p) {
    const std::size_t m = row.size() - (row.size() > 1 && row.front() == row.back());
    unsigned seen = 0;
    int first = 0, last = 0, count = 0, desc = 0;
    for (std::size_t i = 0; i < m; ++i) {
        const int id = row[i];
        if (seen & (1u << id))
            return 0;
        seen |= 1u << id;
        int pos = p[id];
        if (!pos)
            continue;
        if (!count)
            first = pos;
        else
            desc += pos < last;
        last = pos;
        ++count;
    }
    if (count <= 2)
        return either;
    desc += first < last;
    return (desc == 1 ? forward : 0u) | (desc == count - 1 ? reverse : 0u);
}

struct Counts {
    Count six = 0;
    std::array<Count, 8> masks{}; // satisfied rows 9, 10, 11, in bit order
};
Counts free_rows, fixed_rows;
std::array<Count, 13> levels{};
Circle witness{};
bool first_example = true;

// Distance follows the reading direction only, without an extra closing edge.
int cost(const Positions &p, int i, int sign = 0) {
    if (i == 6 || i == 12)
        return 0; // each of these endpoint returns adds 17 uniformly
    if (!sign)
        sign = i >= 8 && i <= 10 ? -1 : 1;
    int skips = 0;
    const Row &r = text[i];
    for (unsigned j = 1; j < r.size(); ++j) {
        int k = sign * (p[r[j]] - p[r[j - 1]]);
        if (k < 0)
            k += 19;
        assert(k >= 1 && k <= 18);
        skips += k - 1;
    }
    // Independent check. A valid row travels less than one full lap.
    int end = (19 + sign * (p[r.back()] - p[r.front()])) % 19;
    assert(skips + int(r.size()) - 1 == end);
    return skips;
}

void print_order(const Circle &c) {
    std::cout << "[";
    for (int j = 0; j < 19; ++j)
        std::cout << (j ? ", " : "") << c[j];
    std::cout << "]";
}

struct Histogram {
    std::array<Count, 300> bins{};
    int best = 300, paper = -1;
    Circle alternative{};
    std::array<Circle, 300> examples{};
    std::vector<Circle> minima;
    int alternative_cost = 300;
    void add(int value, const Circle &c, bool original) {
        assert(value >= 0 && value < int(bins.size()));
        if (!bins[value] || c < examples[value])
            examples[value] = c;
        ++bins[value];
        if (value < best)
            minima.clear();
        if (value <= best && minima.size() < 32)
            minima.push_back(c);
        if (original)
            paper = value;
        if (value < best)
            best = value;
        if (!original &&
            (value < alternative_cost || (value == alternative_cost && c < alternative))) {
            alternative_cost = value;
            alternative = c;
        }
    }
    void report() const {
        Count better = 0, total = 0;

        for (int i = 0; i < int(bins.size()); ++i) {
            total += bins[i];
            if (i < paper)
                better += bins[i];
        }
        int next = best + 1;
        while (next < int(bins.size()) && !bins[next])
            ++next;
        assert(next < int(bins.size()));
        std::cout << "{\"second_distinct_cost\": " << next
                  << ", \"second_distinct_count\": " << bins[next]
                  << ", \"second_distinct_order\": ";
        print_order(examples[next]);
        std::cout << ", \"minima_first_32\": [";
        for (std::size_t i = 0; i < minima.size(); ++i) {
            if (i)
                std::cout << ", ";
            print_order(minima[i]);
        }
        std::cout << "], \"n\": " << total << ", \"min\": " << best
                  << ", \"minimizers\": " << bins[best];
        if (paper >= 0)
            std::cout << ", \"paper_cost\": " << paper << ", \"better\": " << better
                      << ", \"tied_including_paper\": " << bins[paper]
                      << ", \"paper_rank_start\": " << better + 1
                      << ", \"paper_rank_end\": " << better + bins[paper];
        else
            std::cout << ", \"paper_cost\": null, \"paper_feasible\": false";
        std::cout << ", \"best_nonpaper_cost\": " << alternative_cost
                  << ", \"best_nonpaper_order\": ";
        print_order(alternative);
        std::cout << ", \"histogram_nonzero\": {";
        for (int i = best; i < int(bins.size()); ++i)
            if (bins[i])
                std::cout << (i == best ? "" : ", ") << "\"" << i << "\": " << bins[i];
        std::cout << "}}";
    }
};
struct Locality {
    Histogram all, no_pairs;
    Count ordered = 0, contiguous = 0, both = 0, both_separate = 0;
    void add(const Positions &p, const Circle &c, int n) {
        const bool original = std::is_sorted(c.begin(), c.end());
        int full = 0, long_only = 0;
        for (int r = 0; r < n; ++r) {
            const int s = cost(p, r);
            full += s;
            if (text[r].size() > 2)
                long_only += s;
        }
        all.add(full, c, original);
        no_pairs.add(long_only, c, original);
        auto block = [&](int from, int to) {
            for (int id = from; id < to; ++id)
                if (p[id + 1] != 1 + p[id] % 19)
                    return false;
            return true;
        };
        if (std::is_sorted(p.begin() + 1, p.begin() + 14))
            ++ordered;
        if (block(1, 13)) {
            ++contiguous;
            if (block(14, 18))
                ++both;
        }
        if (block(1, 7) && block(8, 13) && block(14, 18))
            ++both_separate;
    }
    void report(const std::string &name) const {
        std::cout << "  \"" << name << "\": {\n    \"ordered_1_13\": " << ordered
                  << ", \"contiguous_1_13\": " << contiguous
                  << ", \"contiguous_1_13_and_14_18\": " << both
                  << ", \"contiguous_separately_1_7_8_13_14_18\": " << both_separate
                  << ",\n    \"all_pairs\": ";
        all.report();
        std::cout << ",\n    \"omit_two_word_rows\": ";
        no_pairs.report();
        std::cout << "\n  },\n";
    }
};
Locality first_six, all_fourteen;

// The four two-word rows carry no information about direction by themselves.
// Enumerate all 16 fixed direction conventions and an orientation-free rule.
struct PairSensitivity {
    static constexpr std::array<int, 4> pairs = {1, 5, 7, 11};
    std::array<Histogram, 16> variants;
    Histogram shorter;
    void add(const Positions &p, const Circle &circle) {
        int long_sum = 0;
        for (int i = 0; i < 14; ++i)
            if (text[i].size() != 2)
                long_sum += cost(p, i);
        const bool original = std::is_sorted(circle.begin(), circle.end());
        std::array<int, 4> skips{};
        int short_sum = long_sum;
        for (int i = 0; i < 4; ++i) {
            skips[i] = cost(p, pairs[i]);
            short_sum += std::min(skips[i], 17 - skips[i]);
        }
        shorter.add(short_sum, circle, original);
        for (int m = 0; m < 16; ++m) {
            int sum = long_sum;
            for (int i = 0; i < 4; ++i)
                sum += (m & (1 << i)) ? 17 - skips[i] : skips[i];
            variants[m].add(sum, circle, original);
        }
    }
    void report() const {
        std::cout << "  \"pair_sensitivity\": {\n    \"shorter_arc\": ";
        shorter.report();
        std::cout << ",\n    \"directions\": [\n";
        for (int m = 0; m < 16; ++m) {
            const auto &v = variants[m];
            Count better = 0;
            for (int k = 0; k < v.paper; ++k)
                better += v.bins[k];
            std::cout << "      {\"reverse_rows\": [";
            bool sep = false;
            for (int i = 0; i < 4; ++i)
                if (m & (1 << i)) {
                    std::cout << (sep ? ", " : "") << pairs[i] + 1;
                    sep = true;
                }
            std::cout << "], \"min\": " << v.best << ", \"minimizers\": " << v.bins[v.best]
                      << ", \"paper_cost\": " << v.paper << ", \"better\": " << better
                      << ", \"tied_including_paper\": " << v.bins[v.paper] << "}"
                      << (m == 15 ? "\n" : ",\n");
        }
        std::cout << "    ]\n  },\n";
    }
};
PairSensitivity sensitivity;

struct ExtraCases {
    Histogram all, no_pairs;
    void update(const Positions &p, const Circle &c, bool infer) {
        const bool original = std::is_sorted(c.begin(), c.end());
        int full = 0, long_only = 0;
        for (int r = 0; r < 14; ++r) {
            if (r == 6 || r == 12)
                continue;
            int skips = 0;
            if (!infer)
                skips = cost(p, r);
            else if (text[r].size() == 2) {
                int distance = cost(p, r);
                skips = std::min(distance, 17 - distance);
            } else {
                unsigned direction = allowed(text[r], p);
                assert(direction == forward || direction == reverse);
                skips = cost(p, r, direction == forward ? 1 : -1);
            }
            full += skips;
            if (text[r].size() > 2)
                long_only += skips;
        }
        all.add(full, c, original);
        no_pairs.add(long_only, c, original);
    }
    void report(const std::string &name) const {
        std::cout << "  \"" << name << "\": {\n    \"all_pairs\": ";
        all.report();
        std::cout << ",\n    \"omit_two_word_rows\": ";
        no_pairs.report();
        std::cout << "\n  },\n";
    }
};
ExtraCases inferred, reinserted, same85, joined85;

// Alternate edited row 4 preserves label 16, deleting only the first 19.
// Require each directed row already to agree on the labels placed thus far.
void search_16(const Circle &circle, int depth) {
    const int len = 7 + depth;
    Positions p{};
    for (int j = 0; j < len; ++j)
        p[circle[j]] = j + 1;
    for (int i : {3, 4, 2, 8, 9, 10, 13})
        if (!(allowed(text[i], p) & (i >= 8 && i <= 10 ? reverse : forward)))
            return;
    if (len == 19) {
        reinserted.update(p, circle, false);
        return;
    }
    for (int at = 1; at <= len; ++at) {
        Circle next = circle;
        std::copy_backward(next.begin() + at, next.begin() + len, next.begin() + len + 1);
        next[at] = insertions[depth];
        search_16(next, depth + 1);
    }
}

void search(const Circle &circle, int depth) {
    const int len = 7 + depth;
    Positions p{};
    for (int j = 0; j < len; ++j)
        p[circle[j]] = j + 1;
    // Rows 1,2,6 are satisfied by construction or have only two labels.
    const auto a = allowed(text[2], p), b = allowed(text[3], p), c = allowed(text[4], p);
    if (!a || !b || !c)
        return;
    ++levels[depth];
    if (len != 19) {
        for (int at = 1; at <= len; ++at) {
            Circle next = circle;
            std::copy_backward(next.begin() + at, next.begin() + len, next.begin() + len + 1);
            next[at] = insertions[depth];
            search(next, depth + 1);
        }
        return;
    }
    ++free_rows.six;
    const bool fixed_first = (a & b & c & forward) != 0;
    if (fixed_first)
        ++fixed_rows.six;
    unsigned free_mask = 0, fixed_mask = 0;
    for (int i = 6; i < 14; ++i) {
        const auto fits = allowed(text[i], p);
        if (i >= 8 && i <= 10) {
            if (fits)
                free_mask |= 1u << (i - 8);
            if (fits & reverse)
                fixed_mask |= 1u << (i - 8);
        } else {
            assert(fits);
            assert(!fixed_first || (fits & forward));
        }
    }
    ++free_rows.masks[free_mask];
    if (free_mask == 7) {
        inferred.update(p, circle, true);
        if (a & forward)
            same85.update(p, circle, true);
        if (std::is_sorted(p.begin() + 1, p.begin() + 14))
            joined85.update(p, circle, true);
    }
    if (fixed_first) {
        ++fixed_rows.masks[fixed_mask];
        first_six.add(p, circle, 6);
        if (fixed_mask == 7) {
            all_fourteen.add(p, circle, 14);
            sensitivity.add(p, circle);
        }
    }
    if (first_example && fixed_first && fixed_mask == 7 &&
        !std::is_sorted(circle.begin(), circle.end())) {
        witness = circle;
        first_example = false;
    }
}

void report(const std::string &key, const Counts &result) {
    std::cout << "  \"" << key << "\": {\"first_six\": " << result.six
              << ", \"all_fourteen\": " << result.masks[7]
              << ", \"with_9_10_only\": " << result.masks[3] + result.masks[7]
              << ", \"exact_9_10_11_mask\": [";
    Count total = 0;
    for (int i = 0; i < 8; ++i) {
        total += result.masks[i];
        std::cout << (i ? ", " : "") << result.masks[i];
    }
    assert(total == result.six);
    std::cout << "]},\n";
}
} // namespace

int main() {
    int occurrences = 0;
    for (const auto &r : text)
        occurrences += int(r.size());
    assert(occurrences == 55);
    Positions ascending{};
    for (int i = 1; i <= 19; ++i)
        ascending[i] = i;
    for (int i = 0; i < 14; ++i)
        assert(allowed(text[i], ascending) & (i >= 8 && i <= 10 ? reverse : forward));
    assert(!allowed({3, 4, 6, 13, 16, 14, 19, 15, 19, 1}, ascending));
    assert(!allowed({7, 3, 3, 1, 9}, ascending));
    assert(!allowed({3, 4, 6, 13, 16, 14, 15, 19, 1}, ascending));
    assert(allowed({2, 1, 2}, ascending) == either);
    assert(allowed({12, 19, 12}, ascending) == either);
    search({1, 2, 3, 4, 5, 6, 7}, 0);
    assert(!first_example);
    const Row original = text[3];
    text[3] = {3, 4, 6, 13, 16, 14, 15, 19, 1};
    search_16({1, 2, 3, 4, 5, 6, 7}, 0);
    text[3] = original;
    std::cout << "{\n";
    report("per_face_direction", free_rows);
    report("fixed_direction", fixed_rows);
    first_six.report("locality_first_six");
    all_fourteen.report("locality_all");
    sensitivity.report();
    inferred.report("inferred_all");
    same85.report("inferred_same_ht85_direction");
    joined85.report("inferred_joined_ht85");
    reinserted.report("reinserted_16_fixed_all");
    std::cout << "  \"paper_cost_by_row\": [";
    for (int i = 0; i < 14; ++i)
        std::cout << (i ? ", " : "") << cost(ascending, i);
    std::cout << "],\n";
    std::cout << "  \"strict_alternative_witness\": [";
    for (int i = 0; i < 19; ++i)
        std::cout << (i ? ", " : "") << witness[i];
    std::cout << "],\n  \"first_six_partial_sizes\": [";
    for (int i = 0; i <= 12; ++i)
        std::cout << (i ? ", " : "") << levels[i];
    std::cout << "]\n}\n";
}
