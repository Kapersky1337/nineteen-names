#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

// Exact directed cyclic arrangement. Fix the first vertex to remove rotations.
int main() {
  int n, m;
  while (std::cin >> n >> m) {
    assert(2 <= n && n <= 19);
    std::array<int, 19> balance{};
    std::array<std::vector<int>, 19> out;
    int shift = 0;
    for (int i = 0; i < m; ++i) {
      int a, b;
      std::cin >> a >> b;
      assert(a > 0 && b > 0 && a <= n && b <= n && a != b);
      --a;
      --b;
      ++balance[b];
      --balance[a];
      out[a].push_back(b);
      shift += (b < a);
    }
    const int last = (1 << n) - 1;
    std::vector<int> best(1 << n, 100000);
    std::vector<uint64_t> ways(1 << n, 0);
    std::vector<int> take(1 << n, -1);
    best[last] = -m;
    ways[last] = 1;
    for (int mask = last-2; mask > 0; mask -= 2) {
      const int pos = __builtin_popcount(mask);
      for (int rest = last ^ mask; rest; rest &= rest-1) {
        int v = __builtin_ctz(rest);
        int next = mask | (1 << v);
        int score = pos * balance[v] + best[next];
        for (int w : out[v])
          if (mask & (1 << w)) score += n;
        if (score < best[mask]) {
          best[mask] = score;
          ways[mask] = 0;
          take[mask] = v;
        }
        if (score == best[mask]) ways[mask] += ways[next];
      }
    }
    int reference = n * shift - m;
    for (int v = 0; v < n; ++v) reference += v * balance[v];
    std::cout << reference << ' ' << best[1] << ' ' << ways[1] << " 1";
    for (int mask = 1; mask != last;) {
      const int v = take[mask];
      std::cout << ' ' << v + 1;
      mask |= 1 << v;
    }
    std::cout << '\n';
  }
}
