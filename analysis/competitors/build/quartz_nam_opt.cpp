// Quartz driver used by the benchmark (Nam gate set {h, x, rz, cx}):
//   quartz_nam_opt <in.qasm> <out.qasm> <ecc.json> <timeout_s> [edges.txt]
// Same flow as Quartz's Graph::optimize(ctx, eqs, ...): rotation merging -> greedy phase (only
// transformations that strictly lower the cost) -> backtracking search (cost = total gate count,
// upper bound 1.05x, returns the best circuit found when the time is up).
// With edges.txt (one "a b" per line, the physical coupling edges): the greedy phase discards rewrites
// that introduce a CX on a non-coupled pair, and the search phase adds 1e6 to the cost of such circuits
// (they exceed the bound and are pruned) -- Quartz itself is not coupling-aware.
//
// This file is original to this repository (it is not part of Quartz); it links against the Quartz
// runtime (https://github.com/quantum-compiler/quartz, Apache-2.0).
#include "quartz/tasograph/substitution.h"
#include "quartz/tasograph/tasograph.h"

#include <chrono>
#include <cstdio>
#include <fstream>
#include <set>
#include <sstream>

using namespace quartz;

static std::set<std::pair<int, int>> g_edges;

static bool respects_coupling(Graph *g) {
  std::istringstream in(g->to_qasm());
  std::string line;
  while (std::getline(in, line)) {
    if (line.rfind("cx ", 0) == 0) {
      int a = -1, b = -1;
      std::sscanf(line.c_str(), "cx q[%d], q[%d]", &a, &b);
      if (!g_edges.count({a, b})) return false;
    }
  }
  return true;
}

int main(int argc, char **argv) {
  if (argc < 5) {
    std::cerr << "usage: quartz_nam_opt in out ecc timeout [edges]" << std::endl;
    return 2;
  }
  std::string in_fn = argv[1], out_fn = argv[2], ecc_fn = argv[3];
  double timeout = std::stod(argv[4]);
  bool use_edges = argc >= 6;
  if (use_edges) {
    std::ifstream fe(argv[5]);
    int a, b;
    while (fe >> a >> b) {
      g_edges.insert({a, b});
      g_edges.insert({b, a});
    }
  }
  auto t0 = std::chrono::steady_clock::now();
  ParamInfo param_info;
  Context ctx({GateType::h, GateType::x, GateType::rz, GateType::add,
               GateType::cx, GateType::input_qubit, GateType::input_param},
              &param_info);
  EquivalenceSet eqs;
  if (!eqs.load_json(&ctx, ecc_fn, /*from_verifier=*/false)) {
    std::cerr << "failed to load ECC set" << std::endl;
    return 3;
  }
  auto graph = Graph::from_qasm_file(&ctx, in_fn);
  if (!graph) {
    std::cerr << "parser failed" << std::endl;
    return 4;
  }
  if (!std::getenv("QUARTZ_NO_RM")) graph->rotation_merging(GateType::rz);

  // ---- greedy phase (coupling-aware version of Graph::greedy_optimize, cost = total gate count) ----
  std::vector<GraphXfer *> greedy_xfers;
  for (const auto &ecc : eqs.get_all_equivalence_sets()) {
    std::vector<Graph> graphs;
    std::vector<float> cost;
    graphs.reserve(ecc.size());
    for (auto &c : ecc) {
      graphs.emplace_back(&ctx, c);
      cost.push_back(graphs.back().total_cost());
    }
    int rep = (int)(std::min_element(cost.begin(), cost.end()) - cost.begin());
    for (int i = 0; i < (int)ecc.size(); i++) {
      if (cost[i] != cost[rep]) {
        auto x = GraphXfer::create_GraphXfer(&ctx, ecc[i], ecc[rep], true);
        if (x != nullptr) greedy_xfers.push_back(x);
      }
    }
  }
  std::shared_ptr<Graph> cur = std::make_shared<Graph>(*graph);
  std::vector<Op> nodes;
  cur->topology_order_ops(nodes);
  bool changed;
  do {
    changed = false;
    for (auto xfer : greedy_xfers) {
      bool again;
      do {
        again = false;
        for (auto const &node : nodes) {
          auto ng = cur->apply_xfer(xfer, node, ctx.has_parameterized_gate());
          if (ng && (!use_edges || respects_coupling(ng.get()))) {
            cur.swap(ng);
            nodes.clear();
            cur->topology_order_ops(nodes);
            again = changed = true;
            break;
          }
        }
      } while (again);
    }
  } while (changed);

  // ---- search phase ----
  std::function<float(Graph *)> cost_fn = nullptr;
  if (use_edges) {
    cost_fn = [](Graph *g) -> float {
      return respects_coupling(g) ? g->total_cost() : g->total_cost() + 1e6f;
    };
  }
  double spent = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  double remain = std::max(1.0, timeout - spent);
  auto xfers = GraphXfer::get_all_xfers_from_eqs(&ctx, eqs);
  auto best = cur->optimize(xfers, graph->total_cost() * 1.05, in_fn, "",
                            /*print_message=*/false, cost_fn, remain);
  std::ofstream fo(out_fn);
  fo << best->to_qasm(false, false);
  std::cout << "gate_count " << best->gate_count() << std::endl;
  return 0;
}
