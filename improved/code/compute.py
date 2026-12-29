"""Log10 training compute per model id, from the switch in settings.py."""
import csv, math, os, re, sys
import settings as S


def tex_figure_x(inputs_dir):
    """x coordinates of the Figure 4 scatter, read from the authors' TeX source, in file order."""
    path = os.path.join(inputs_dir, S.TEX_FILE)
    if not os.path.exists(path):
        sys.exit(f"STOP: missing input {S.TEX_FILE} (arXiv source of 2409.02391v2) in {inputs_dir}")
    text = open(path, encoding="utf-8", errors="replace").read()
    i = text.find(S.TEX_BLOCK_MARK)
    if i < 0:
        sys.exit("STOP: the Figure 4 scatter block was not found in the TeX source")
    j = text.find("coordinates", i)
    k = text.find("};", j)
    pts = re.findall(r"\(\s*([-0-9.eE]+)\s*,\s*([-0-9.eE]+)\s*\)", text[j:k])
    return [float(x) for x, _ in pts]


def epoch_compute(inputs_dir):
    path = os.path.join(inputs_dir, S.EPOCH_FILE)
    if not os.path.exists(path):
        sys.exit(f"STOP: missing input {S.EPOCH_FILE} in {inputs_dir}")
    out = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r.get("Training compute (FLOP)", "")
            if c:
                out[r["Model"]] = math.log10(float(c))
    return out


def model_compute(inputs_dir, model_key_rows):
    """model_key_rows: dicts with model_id, tex_point (1-based position in Figure 4), epoch_name.
    Returns {model_id: log10 compute}. Joined on model_id only."""
    if S.COMPUTE_SOURCE == "tex_figure_x":
        xs = tex_figure_x(inputs_dir)
        return {r["model_id"]: xs[int(r["tex_point"]) - 1] for r in model_key_rows}
    if S.COMPUTE_SOURCE == "epoch":
        ep = epoch_compute(inputs_dir)
        missing = [r["epoch_name"] for r in model_key_rows if r["epoch_name"] not in ep]
        if missing:
            sys.exit(f"STOP: no Epoch AI compute for {missing}")
        return {r["model_id"]: ep[r["epoch_name"]] for r in model_key_rows}
    sys.exit(f"STOP: unknown COMPUTE_SOURCE {S.COMPUTE_SOURCE}")
