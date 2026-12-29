"""One command: python3 code/run_all.py <inputs folder> [--data DIR] [--out DIR]
Without --data the run uses made-up files (code/make_fake.py) and says so in every output."""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S
from compute import tex_figure_x
import make_fake, pipeline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--data", help="folder with tasks.csv and model_key.csv (the authors' data, if ever obtained)")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    label = "AUTHORS' DATA"
    data = a.data
    if not data:
        label = "MADE-UP FILES (not the authors' data)"
        data = os.path.join(a.out, "fake_data")
        make_fake.main(data, mode="realistic", xs=tex_figure_x(a.inputs))
    res, rows = pipeline.run(a.inputs, data)
    res["data"] = label
    res["compute_source"] = S.COMPUTE_SOURCE
    with open(os.path.join(a.out, "result.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    lines = [f"Data: {label}",
             f"Compute source: {S.COMPUTE_SOURCE}",
             f"Participants: {res['participants_recruited']} with a baseline, {res['participants_kept']} kept",
             f"Rows in the regression (treated, genuine tasks): {res['N']}",
             f"Table 5 col (1): slope {res['b1']:.4f} (s.e. {res['se1']:.4f}), constant {res['const1']:.4f}",
             f"Table 5 col (2): slope {res['b2']:.4f} (s.e. {res['se2']:.4f})",
             f"Mean earnings per minute: {res['mean_epm']:.4f}",
             f"Main number: {res['pct_per_10x']:.2f} percent more earnings per minute per tenfold compute"]
    open(os.path.join(a.out, "result.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
