// Exact two-stage total-collapse scanner for Question 005:
//   f(x) = x^3 + x^2 + x + 1 = (x + 1)(x^2 + 1) mod p
//
// Stage 1 (certified rejection):
//   - Unbounded Brent cycle detection from deterministic residues x0 = 0..24.
//   - Any prime p where a trajectory enters a cycle of length >= 2, or two trajectories
//     enter distinct fixed points, satisfies |Per(f, F_p)| >= 2 and is rejected with an
//     explicit witness.
//   - Optional (--use-stickelberger, default on): for p != 2, 31, Phi_1(x) = f(x) - x = x^3 + x^2 + 1
//     has discriminant -31; by Stickelberger's parity theorem, (-31 / p) = +1 implies 0 or 3 roots
//     in F_p, both forcing |Per(f, F_p)| >= 2.
//
// Stage 2 (certified acceptance):
//   - Complete 3-color functional-graph traversal of all p elements of F_p, followed by exact
//     preperiodic tree-depth and leaf-count computation.
//
// Usage:
//   g++ -O3 -std=c++17 collapse_scan.cpp -o collapse_scan -pthread
//   ./collapse_scan --max-p 100000000
//   ./collapse_scan --max-p 1000000 --verify

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

inline uint32_t eval_f(uint32_t x, uint32_t p) {
    uint64_t ux = x, up = p;
    uint64_t r = (ux + 1) % up;
    r = (r * ux + 1) % up;
    r = (r * ux + 1) % up;
    return static_cast<uint32_t>(r);
}

inline std::pair<uint32_t, uint32_t> brent_cycle(uint32_t x0, uint32_t p) {
    uint32_t power = 1, lam = 1;
    uint32_t tortoise = x0;
    uint32_t hare = eval_f(x0, p);
    while (tortoise != hare) {
        if (power == lam) {
            tortoise = hare;
            power <<= 1;
            lam = 0;
        }
        hare = eval_f(hare, p);
        ++lam;
    }
    return {hare, lam};
}

// Legendre symbol (-31 / p) for odd prime p != 31.
// Since -31 ≡ 1 (mod 4), quadratic reciprocity gives (-31 / p) = (p / 31).
inline int legendre_m31(uint32_t p) {
    uint32_t r = p % 31;
    if (r == 0) return 0;
    constexpr uint32_t qr_mask =
        (1u << 1) | (1u << 2) | (1u << 4) | (1u << 5) | (1u << 7) |
        (1u << 8) | (1u << 9) | (1u << 10) | (1u << 14) | (1u << 16) |
        (1u << 18) | (1u << 19) | (1u << 20) | (1u << 25) | (1u << 28);
    return (qr_mask & (1u << r)) ? 1 : -1;
}

struct CollapsePrime {
    uint32_t p;
    uint32_t fixed_point;
    uint32_t max_depth;
    uint32_t leaves;
};

bool certify_full_field(uint32_t p, CollapsePrime& out) {
    auto [c0, len0] = brent_cycle(0, p);
    if (len0 != 1) return false;

    std::vector<uint8_t> state(p, 0);
    std::vector<uint8_t> has_preimage(p, 0);
    state[c0] = 2;
    has_preimage[c0] = 1;

    std::vector<uint32_t> path;
    path.reserve(2048);
    for (uint32_t s = 0; s < p; ++s) {
        uint32_t fs = eval_f(s, p);
        has_preimage[fs] = 1;
        if (state[s] == 2) continue;
        path.clear();
        uint32_t u = s;
        while (state[u] == 0) {
            state[u] = 1;
            path.push_back(u);
            u = eval_f(u, p);
        }
        if (state[u] == 1) return false;
        for (uint32_t v : path) state[v] = 2;
    }

    uint32_t leaf_count = 0;
    for (uint32_t x = 0; x < p; ++x) {
        if (!has_preimage[x]) ++leaf_count;
    }

    std::vector<uint32_t> depth(p, UINT32_MAX);
    depth[c0] = 0;
    uint32_t max_d = 0;
    for (uint32_t s = 0; s < p; ++s) {
        if (depth[s] != UINT32_MAX) continue;
        path.clear();
        uint32_t u = s;
        while (depth[u] == UINT32_MAX) {
            path.push_back(u);
            u = eval_f(u, p);
        }
        uint32_t d = depth[u];
        for (int i = static_cast<int>(path.size()) - 1; i >= 0; --i) {
            depth[path[i]] = ++d;
            if (d > max_d) max_d = d;
        }
    }

    out = {p, c0, max_d, leaf_count};
    return true;
}

int main(int argc, char** argv) {
    uint32_t max_p = 10000000;
    bool verify_mode = false;
    bool use_stickelberger = true;

    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--max-p") == 0 && i + 1 < argc) {
            max_p = static_cast<uint32_t>(std::stoul(argv[++i]));
        } else if (std::strcmp(argv[i], "--verify") == 0) {
            verify_mode = true;
        } else if (std::strcmp(argv[i], "--no-filter") == 0) {
            use_stickelberger = false;
        }
    }

    auto t0 = std::chrono::steady_clock::now();
    std::vector<uint8_t> is_prime(max_p + 1, 1);
    is_prime[0] = is_prime[1] = 0;
    for (uint32_t i = 2; static_cast<uint64_t>(i) * i <= max_p; ++i) {
        if (is_prime[i]) {
            for (uint32_t j = i * i; j <= max_p; j += i) is_prime[j] = 0;
        }
    }
    std::vector<uint32_t> primes;
    double mertens = 0.0;
    for (uint32_t p = 3; p <= max_p; ++p) {
        if (is_prime[p]) {
            primes.push_back(p);
            mertens += 1.0 / static_cast<double>(p);
        }
    }
    is_prime.clear();
    is_prime.shrink_to_fit();

    unsigned int nthreads = std::max(1u, std::thread::hardware_concurrency());
    std::vector<CollapsePrime> hits;
    std::mutex mtx;

    auto worker = [&](unsigned int tid) {
        for (size_t idx = tid; idx < primes.size(); idx += nthreads) {
            uint32_t p = primes[idx];
            if (use_stickelberger && p != 31 && legendre_m31(p) != -1) continue;

            auto [c0, len0] = brent_cycle(0, p);
            if (len0 != 1) continue;

            bool rejected = false;
            uint32_t max_seed = std::min<uint32_t>(p - 1, 24);
            for (uint32_t s = 1; s <= max_seed; ++s) {
                auto [cs, lens] = brent_cycle(s, p);
                if (lens != 1 || cs != c0) {
                    rejected = true;
                    break;
                }
            }
            if (rejected) continue;

            CollapsePrime cert{};
            if (certify_full_field(p, cert)) {
                std::lock_guard<std::mutex> lk(mtx);
                hits.push_back(cert);
            }
        }
    };

    std::vector<std::thread> pool;
    for (unsigned int t = 0; t < nthreads; ++t) pool.emplace_back(worker, t);
    for (auto& th : pool) th.join();

    std::sort(hits.begin(), hits.end(),
              [](const CollapsePrime& a, const CollapsePrime& b) { return a.p < b.p; });

    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::cout << "Scanned " << primes.size() << " odd primes <= " << max_p
              << " in " << std::fixed << std::setprecision(2) << secs << "s"
              << " | Mertens sum = " << std::setprecision(5) << mertens << "\n";
    for (const auto& h : hits) {
        std::cout << "  p = " << h.p
                  << " | fixed_point = " << h.fixed_point
                  << " | max_depth = " << h.max_depth
                  << " | leaves = " << h.leaves << "\n";
    }

    if (verify_mode) {
        std::vector<uint32_t> expected;
        if (max_p >= 3) expected.push_back(3);
        if (max_p >= 61) expected.push_back(61);
        if (max_p >= 1301) expected.push_back(1301);
        if (max_p >= 5910607) expected.push_back(5910607);
        if (hits.size() != expected.size()) {
            std::cerr << "Verification failed: expected " << expected.size()
                      << " collapse primes, got " << hits.size() << "\n";
            return 1;
        }
        for (size_t i = 0; i < expected.size(); ++i) {
            if (hits[i].p != expected[i]) {
                std::cerr << "Verification failed at index " << i << ": expected "
                          << expected[i] << ", got " << hits[i].p << "\n";
                return 1;
            }
        }
        std::cout << "C++ collapse verification passed.\n";
    }
    return 0;
}
