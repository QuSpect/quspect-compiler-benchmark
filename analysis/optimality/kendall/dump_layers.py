"""Write the block layers of every instance to JSON (read by run_2qan.py in the 2QAN environment)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instances import HERE, instances  # noqa: E402
from qv_gen import blocks_from_qasm  # noqa: E402

out = {f"{n}_{s}": blocks_from_qasm(p.read_text()) for n, s, p in instances()}
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / "layers.json").write_text(json.dumps(out))
