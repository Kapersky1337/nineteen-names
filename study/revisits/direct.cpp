// Exact enumeration for short directed lists on a labelled circle.
// Input lines are name, number of labels, number of arcs and pairs of labels.
// Labels are 1-based in files and 0-based internally. The first stays at 0.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <iostream>
#include <limits>
#include <numeric>
#include <string>
#include <vector>

namespace {
constexpr int max_labels = 19;
using Ring = std::array<int, max_labels>;

struct Solver {
  int n;
  bool exclude_natural;
  int best = 0;
  int fixed = 0;
  int edge[max_labels][max_labels]{};
  int original[max_labels][max_labels]{};
  unsigned neighbors[max_labels]{};
  std::uint64_t nodes = 0;
  std::vector<Ring> solutions;
  Ring order{};
  int position[max_labels]{};

  int exact(const Ring& ring) const {
    int at[max_labels]{};
    for (int i = 0; i < n; ++i) at[ring[i]] = i;
    int total = 0;
    for (int i = 0; i < n; ++i) {
      for (int j = 0; j < n; ++j) {
        if (i != j) total += original[i][j] * ((at[j] + n - at[i]) % n - 1);
      }
    }
    return total;
  }

  // Keep all edges between the prefix and unfilled suffix. Ignore the
  // nonnegative cost of edges entirely inside the suffix. At position k+r
  // the remaining label v costs a constant plus slope[v] * r. Assigning
  // the highest slopes to the earliest slots minimizes this relaxation.
  int lower_bound(unsigned remaining, int k, int cost) const {
    int slopes[max_labels]{};
    int z = 0;
    for (unsigned r = remaining; r; r &= r - 1) {
      const int v = std::countr_zero(r);
      int slope = 0;
      for (unsigned q = neighbors[v] & ~remaining; q; q &= q - 1) {
        const int u = std::countr_zero(q);
        cost += edge[v][u] * (position[u] + n - k - 1)
              + edge[u][v] * (k - position[u] - 1);
        slope += edge[u][v] - edge[v][u];
      }
      slopes[z++] = slope;
    }
    std::sort(slopes, slopes + z, std::greater<int>());
    for (int i = 1; i < z; ++i) cost += slopes[i] * i;
    return cost;
  }

  void visit(unsigned remaining, int k, int cost) {
    ++nodes;
    if (!remaining) {
      if (exclude_natural && std::is_sorted(order.begin(), order.begin() + n)) return;
      if (cost < best) {
        best = cost;
        solutions.clear();
      }
      if (cost == best) solutions.push_back(order);
      return;
    }
    // Strict inequality retains every tie.
    if (lower_bound(remaining, k, cost) > best) return;
    for (unsigned a = remaining; a; a &= a - 1) {
      const int next = std::countr_zero(a);
      int paid = cost;
      // Pay each arc when the second endpoint is placed.
      for (unsigned q = neighbors[next] & ~remaining; q; q &= q - 1) {
        const int v = std::countr_zero(q);
        paid += edge[v][next] * (k - position[v] - 1)
              + edge[next][v] * (n - k + position[v] - 1);
      }
      if (paid > best) continue;
      order[k] = next;
      position[next] = k;
      visit(remaining ^ (1u << next), k + 1, paid);
    }
  }

  void solve() {
    // A clockwise trip between distinct labels and back skips n-2 others.
    for (int i = 0; i < n; ++i) {
      for (int j = i + 1; j < n; ++j) {
        const int pairs = std::min(original[i][j], original[j][i]);
        fixed += pairs * (n - 2);
        edge[i][j] = original[i][j] - pairs;
        edge[j][i] = original[j][i] - pairs;
        if (edge[i][j] || edge[j][i]) {
          neighbors[i] |= 1u << j;
          neighbors[j] |= 1u << i;
        }
      }
    }
    std::iota(order.begin(), order.end(), 0);
    best = exact(order);
    if (exclude_natural) {
      best = std::numeric_limits<int>::max();
      for (int i = 1; i < n - 1; ++i) {
        std::swap(order[i], order[i + 1]);
        best = std::min(best, exact(order));
        std::swap(order[i], order[i + 1]);
      }
    }
    visit((1u << n) - 2u, 1, fixed);
    if (solutions.empty()) std::abort();
    for (const auto& ring : solutions) {
      if (exact(ring) != best) std::abort();
    }
  }
};
}  // namespace

int main(int argc, char** argv) {
  const bool exclude = argc == 2 && std::string(argv[1]) == "--exclude-natural";
  if (argc != 1 && !exclude) return 2;
  std::string name;
  int n, m;
  while (std::cin >> name >> n >> m) {
    if (n < (exclude ? 3 : 2) || n > max_labels || m < 0 || m > 100000) return 2;
    Solver s{};
    s.n = n;
    s.exclude_natural = exclude;
    while (m-- > 0) {
      int a, b;
      if (!(std::cin >> a >> b) || a < 1 || b < 1 || a > n || b > n) return 2;
      if (a != b) ++s.original[a - 1][b - 1];
    }
    s.solve();
    std::cout << name << " " << s.best << " " << s.solutions.size() << " " << s.nodes;
    for (const auto& ring : s.solutions) {
      std::cout << " ";
      for (int i = 0; i < n; ++i) {
        if (i) std::cout << ',';
        std::cout << ring[i] + 1;
      }
    }
    std::cout << '\n';
  }
}
