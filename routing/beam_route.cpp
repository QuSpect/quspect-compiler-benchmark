// Beam-search qubit router (prototype).
//
// Pure-SWAP routing: input = 2q gate list (in program order) + coupling graph + start layouts;
// output = initial layout + event list (gate executions and physical SWAPs).
//
// State is compact: per-logical-qubit chain pointers (which 2q gate is next on each qubit)
// + layout.  All beam states advance by exactly one SWAP per step, gates are executed
// greedily (free) after every SWAP, and the B best children (by a progress-aware cost)
// survive.  Bidirectional layout refinement routes forward / backward alternately.
//
// stdin format:
//   n_log n_phys
//   E  then E lines "u v"
//   G  then G lines "a b"
//   S  then S lines of n_log ints (start layouts l2p)
// argv: beam cand_cap ext_depth gamma w alpha iters seed
#include <algorithm>
#include <array>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <iostream>
#include <numeric>
#include <random>
#include <unordered_set>
#include <vector>
using namespace std;

struct Problem {
    int nl, np;
    vector<vector<int>> adj;
    vector<vector<int>> dist;
    vector<array<int, 2>> gates;
};

struct Chains {
    vector<vector<int>> chain;          // chain[q] = gate ids on q, in order
    vector<array<int, 2>> pos;          // pos[g] = index of g in chain[a], chain[b]
};

static Chains build_chains(const Problem& P, const vector<array<int, 2>>& gates) {
    Chains C;
    C.chain.assign(P.nl, {});
    C.pos.resize(gates.size());
    for (int g = 0; g < (int)gates.size(); ++g) {
        auto [a, b] = gates[g];
        C.pos[g] = {(int)C.chain[a].size(), (int)C.chain[b].size()};
        C.chain[a].push_back(g);
        C.chain[b].push_back(g);
    }
    return C;
}

struct Node { int parent; short p, q; };

struct State {
    vector<int> l2p, p2l, ptr;
    int executed = 0;
    int node = -1;
    int lp = -1, lq = -1;
    double score = 0;
    uint64_t h = 0;
};

struct Params {
    int beam = 16, cand_cap = 1 << 30, ext_depth = 8;
    double gamma = 0.7, w = 0.5, alpha = 1.0;
    int iters = 2;
    uint64_t seed = 1;
};

struct Router {
    const Problem& P;
    const vector<array<int, 2>>& gates;
    Chains C;
    Params prm;
    vector<double> gpow;
    mt19937_64 rng;

    Router(const Problem& P_, const vector<array<int, 2>>& g, Params p)
        : P(P_), gates(g), C(build_chains(P_, g)), prm(p), rng(p.seed) {
        gpow.resize(prm.ext_depth + 2);
        for (int k = 0; k < (int)gpow.size(); ++k) gpow[k] = pow(prm.gamma, k);
    }

    inline int next_gate(const State& s, int q) const {
        return s.ptr[q] < (int)C.chain[q].size() ? C.chain[q][s.ptr[q]] : -1;
    }
    inline bool is_front(const State& s, int g) const {
        auto [a, b] = gates[g];
        return s.ptr[a] == C.pos[g][0] && s.ptr[b] == C.pos[g][1];
    }

    // greedily execute everything executable; optionally record executed gates
    void execute(State& s, vector<int>* rec, const vector<int>& seeds) const {
        vector<int> work(seeds);
        while (!work.empty()) {
            int q = work.back(); work.pop_back();
            int g = next_gate(s, q);
            if (g < 0 || !is_front(s, g)) continue;
            auto [a, b] = gates[g];
            if (P.dist[s.l2p[a]][s.l2p[b]] != 1) continue;
            s.ptr[a]++; s.ptr[b]++; s.executed++;
            if (rec) rec->push_back(g);
            work.push_back(a); work.push_back(b);
        }
    }

    double cost(const State& s) const {
        double F = 0, X = 0;
        for (int q = 0; q < P.nl; ++q) {
            const auto& ch = C.chain[q];
            int start = s.ptr[q];
            int end = min((int)ch.size(), start + prm.ext_depth + 1);
            for (int k = start; k < end; ++k) {
                int g = ch[k];
                int r = gates[g][0] == q ? gates[g][1] : gates[g][0];
                double d = P.dist[s.l2p[q]][s.l2p[r]] - 1;
                if (k == start && is_front(s, g)) F += d;  // counted from both ends
                else X += gpow[k - start] * d;
            }
        }
        return 0.5 * F + prm.w * 0.5 * X - prm.alpha * s.executed;
    }

    uint64_t hash(const State& s) const {
        uint64_t h = 1469598103934665603ULL;
        for (int x : s.l2p) { h ^= (uint64_t)x + 0x9e37; h *= 1099511628211ULL; }
        for (int x : s.ptr) { h ^= (uint64_t)x + 0x7f4a; h *= 1099511628211ULL; }
        return h;
    }

    // returns swaps; fills events (>=0 gate id, <0 encodes swap as -(p*np+q)-1) and final layout
    int route(const vector<int>& start, vector<long long>& events, vector<int>& final_l2p) {
        int G = gates.size();
        vector<Node> arena;
        arena.reserve(1 << 16);
        State s0;
        s0.l2p = start;
        s0.p2l.assign(P.np, -1);
        for (int q = 0; q < P.nl; ++q) s0.p2l[start[q]] = q;
        s0.ptr.assign(P.nl, 0);
        vector<int> allq(P.nl);
        iota(allq.begin(), allq.end(), 0);
        execute(s0, nullptr, allq);
        vector<State> beam{s0};
        int done_idx = -1;
        int stall = 0, best_exec = s0.executed;
        while (true) {
            for (int i = 0; i < (int)beam.size(); ++i)
                if (beam[i].executed == G) { done_idx = i; break; }
            if (done_idx >= 0) break;
            vector<State> kids;
            kids.reserve(beam.size() * 32);
            for (auto& s : beam) {
                // candidate swaps: edges at physical qubits of front-gate qubits
                vector<pair<int, int>> cands;
                vector<char> seen(P.np, 0);
                for (int q = 0; q < P.nl; ++q) {
                    int g = next_gate(s, q);
                    if (g < 0 || !is_front(s, g)) continue;
                    int p = s.l2p[q];
                    if (seen[p]) continue;
                    seen[p] = 1;
                    for (int nb : P.adj[p]) {
                        int a = min(p, nb), b = max(p, nb);
                        if (a == s.lp && b == s.lq) continue;  // no immediate undo
                        cands.push_back({a, b});
                    }
                }
                sort(cands.begin(), cands.end());
                cands.erase(unique(cands.begin(), cands.end()), cands.end());
                for (auto [a, b] : cands) {
                    State c = s;
                    int la = c.p2l[a], lb = c.p2l[b];
                    c.p2l[a] = lb; c.p2l[b] = la;
                    vector<int> touched;
                    if (la >= 0) { c.l2p[la] = b; touched.push_back(la); }
                    if (lb >= 0) { c.l2p[lb] = a; touched.push_back(lb); }
                    c.lp = a; c.lq = b;
                    execute(c, nullptr, touched);
                    c.score = cost(c) + 1e-9 * (double)(rng() % 1000);
                    c.h = hash(c);
                    c.node = (int)arena.size();
                    arena.push_back({s.node, (short)a, (short)b});
                    kids.push_back(std::move(c));
                }
            }
            if (kids.empty()) return -1;
            sort(kids.begin(), kids.end(), [](const State& x, const State& y) { return x.score < y.score; });
            vector<State> nb;
            unordered_set<uint64_t> hs;
            for (auto& k : kids) {
                if ((int)nb.size() >= prm.beam) break;
                if (!hs.insert(k.h).second) continue;
                nb.push_back(std::move(k));
            }
            beam.swap(nb);
            int mx = 0;
            for (auto& s : beam) mx = max(mx, s.executed);
            if (mx > best_exec) { best_exec = mx; stall = 0; }
            else if (++stall > 4 * P.np) {
                // release valve: walk the best state's closest front gate along a shortest path
                State s = beam[0];
                int bg = -1, bd = INT_MAX;
                for (int q = 0; q < P.nl; ++q) {
                    int g = next_gate(s, q);
                    if (g < 0 || !is_front(s, g)) continue;
                    int d = P.dist[s.l2p[gates[g][0]]][s.l2p[gates[g][1]]];
                    if (d < bd) { bd = d; bg = g; }
                }
                int qa = gates[bg][0], qb = gates[bg][1];
                while (P.dist[s.l2p[qa]][s.l2p[qb]] > 1) {
                    int pa = s.l2p[qa], pb = s.l2p[qb], nxt = -1;
                    for (int nb2 : P.adj[pa]) if (P.dist[nb2][pb] == P.dist[pa][pb] - 1) { nxt = nb2; break; }
                    int la = s.p2l[pa], lb = s.p2l[nxt];
                    s.p2l[pa] = lb; s.p2l[nxt] = la;
                    if (la >= 0) s.l2p[la] = nxt;
                    if (lb >= 0) s.l2p[lb] = pa;
                    int node = (int)arena.size();
                    arena.push_back({s.node, (short)min(pa, nxt), (short)max(pa, nxt)});
                    s.node = node;
                }
                execute(s, nullptr, {qa, qb});
                beam = {s};
                stall = 0;
                best_exec = s.executed;
            }
        }
        // reconstruct: collect swaps, replay
        vector<pair<int, int>> sw;
        for (int n = beam[done_idx].node; n >= 0; n = arena[n].parent) sw.push_back({arena[n].p, arena[n].q});
        reverse(sw.begin(), sw.end());
        State s = s0;
        s.l2p = start;
        s.p2l.assign(P.np, -1);
        for (int q = 0; q < P.nl; ++q) s.p2l[start[q]] = q;
        s.ptr.assign(P.nl, 0);
        s.executed = 0;
        events.clear();
        vector<int> rec;
        execute(s, &rec, allq);
        for (int g : rec) events.push_back(g);
        for (auto [a, b] : sw) {
            rec.clear();
            int la = s.p2l[a], lb = s.p2l[b];
            s.p2l[a] = lb; s.p2l[b] = la;
            vector<int> touched;
            if (la >= 0) { s.l2p[la] = b; touched.push_back(la); }
            if (lb >= 0) { s.l2p[lb] = a; touched.push_back(lb); }
            events.push_back(-(long long)(a * P.np + b) - 1);
            execute(s, &rec, touched);
            for (int g : rec) events.push_back(g);
        }
        if (s.executed != G) return -2;
        final_l2p = s.l2p;
        return (int)sw.size();
    }
};

int main(int argc, char** argv) {
    Params prm;
    if (argc > 1) prm.beam = atoi(argv[1]);
    if (argc > 2) prm.cand_cap = atoi(argv[2]);
    if (argc > 3) prm.ext_depth = atoi(argv[3]);
    if (argc > 4) prm.gamma = atof(argv[4]);
    if (argc > 5) prm.w = atof(argv[5]);
    if (argc > 6) prm.alpha = atof(argv[6]);
    if (argc > 7) prm.iters = atoi(argv[7]);
    if (argc > 8) prm.seed = strtoull(argv[8], nullptr, 10);
    Problem P;
    int E;
    cin >> P.nl >> P.np >> E;
    P.adj.assign(P.np, {});
    for (int i = 0; i < E; ++i) {
        int u, v; cin >> u >> v;
        P.adj[u].push_back(v); P.adj[v].push_back(u);
    }
    for (auto& a : P.adj) { sort(a.begin(), a.end()); a.erase(unique(a.begin(), a.end()), a.end()); }
    P.dist.assign(P.np, vector<int>(P.np, 1 << 20));
    for (int s = 0; s < P.np; ++s) {
        deque<int> dq{s}; P.dist[s][s] = 0;
        while (!dq.empty()) { int u = dq.front(); dq.pop_front();
            for (int v : P.adj[u]) if (P.dist[s][v] > P.dist[s][u] + 1) { P.dist[s][v] = P.dist[s][u] + 1; dq.push_back(v); } }
    }
    int G; cin >> G;
    P.gates.resize(G);
    for (auto& g : P.gates) cin >> g[0] >> g[1];
    int S; cin >> S;
    vector<vector<int>> starts(S, vector<int>(P.nl));
    for (auto& st : starts) for (auto& x : st) cin >> x;
    vector<array<int, 2>> rev(P.gates.rbegin(), P.gates.rend());

    int best = INT_MAX; vector<long long> best_ev; vector<int> best_start;
    for (int si = 0; si < S; ++si) {
        Params p = prm; p.seed = prm.seed + si * 7919;
        Router fwd(P, P.gates, p), bwd(P, rev, p);
        vector<int> cur = starts[si];
        for (int it = 0; it <= prm.iters; ++it) {
            vector<long long> ev; vector<int> fin;
            int sw = fwd.route(cur, ev, fin);
            if (sw >= 0 && sw < best) { best = sw; best_ev = ev; best_start = cur; }
            if (it == prm.iters || sw < 0) break;
            // backward pass from the final layout gives a new start layout
            vector<long long> ev2; vector<int> fin2;
            int sw2 = bwd.route(fin, ev2, fin2);
            if (sw2 < 0) break;
            cur = fin2;
        }
        fprintf(stderr, "start %d best %d\n", si, best);
    }
    printf("%d\n", best);
    for (int x : best_start) printf("%d ", x);
    printf("\n%zu\n", best_ev.size());
    for (auto e : best_ev) printf("%lld ", e);
    printf("\n");
}
