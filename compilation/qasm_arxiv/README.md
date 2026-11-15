# arXiv evaluation set (not copied here)

The arXiv evaluation set of the paper (55 circuits from 41 arXiv quant-ph papers, with manifest, review log
and extraction tools) is published separately:

- repository: <https://github.com/QuSpect/arxiv-circuits>
- commit used by the paper and by this benchmark: `af9ce51818c31e827a8ee02e230607d9296eebea`
- licence: CC BY 4.0

Fetch it into this directory (the files are verified against `checksums.sha256`):

```bash
python -m compilation.qasm_arxiv.fetch                # downloads the pinned commit from GitHub
python -m compilation.qasm_arxiv.fetch <local clone>  # or use a clone you already have
python -m compilation.qasm_arxiv.fetch --check        # verify again later
```

After fetching, the directory holds `arxiv<id>_<name>_<qubits>.qasm` (55 files), `manifest.csv`,
`manifest.jsonl`, `review_log.jsonl` and the upstream `LICENSE`. They are needed to re-run the `arxiv`
suite (`python -m compilation.run --suite arxiv`), to rebuild the dataset statistics
(`data_package/make_all.py`; without the files the stored `arxiv_dataset_stats.json` is kept), and to re-verify
the stored compiled outputs of these circuits (`analysis/verification/`). All stored results of the arXiv suite
(`compilation/results/*arxiv*`) and the tables and figures derived from them are in this repository and do not
need the circuits.
