"""Pin local handwriting data, never import code from an upstream checkout."""

import argparse
import hashlib
import io
import os
import pickle
import zipfile
from pathlib import Path

DIGESTS = {
    "preset_neatest.pkl": "bab6e0b7c9e1a75aa58940cfb458e270743d9f98ffc3a0d1166daf5644bc3ca4",
    "preset_neat_slant.pkl": "2ef2a4041097e6326a52f10433a6cdd4d4d90b0d5266e14123aaf3e0f6101564",
    "sdt_trajectories.zip": "2dab19786696d02654d990931b8410f7ed64d34cc7252f405b2e50f0f30a3b53",
}
CACHE = Path.home() / ".cache" / "handwritten-notes-codex" / "data-v1"


def upstream(name):
    if name.endswith(".zip"):
        return "MTWH_REPO", Path("src/markdown_to_handwrite/assets") / name
    return "HOLOGRAPH_REPO", Path("data/p3") / Path(name).stem / "gen.pkl"


def checked(name):
    variable, rel = upstream(name)
    root = os.environ.get(variable)
    path = Path(root).expanduser() / rel if root else CACHE / name
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing {name}. Set {variable} or see references/fusion.md. For local lettering use --style bicolor."
        )
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(
            f"Unexpected SHA-256 for {name}. Use the pinned data version in references/fusion.md."
        )
    return data


class Reader(pickle.Unpickler):
    def find_class(self, module, name):
        import numpy as np

        if module == "numpy" and name in ("ndarray", "dtype"):
            return getattr(np, name)
        if (
            module in ("numpy._core.multiarray", "numpy.core.multiarray")
            and name == "_reconstruct"
        ):
            return (
                np._core if hasattr(np, "_core") else np.core
            ).multiarray._reconstruct
        raise ValueError(f"Unsupported profile type {module}.{name}")


def profile(name):
    return Reader(io.BytesIO(checked("preset_" + name + ".pkl"))).load()


class Trajectories:
    """Convert SDT's relative pen events to polylines without extracting files."""

    def __init__(self):
        self.archive = zipfile.ZipFile(io.BytesIO(checked("sdt_trajectories.zip")))

    def load(self, char):
        import numpy as np

        key = f"{ord(char):04x}.npy"
        if key not in self.archive.NameToInfo:
            return ()
        a = np.load(io.BytesIO(self.archive.read(key)), allow_pickle=False)
        stop = np.flatnonzero(a[:, 4] == 1)
        if len(stop):
            a = a[: stop[0]]
        coords = a[:, :2].cumsum(axis=0)
        return tuple(
            s for s in np.split(coords, np.flatnonzero(a[:, 3] == 1) + 1) if len(s)
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache",
        action="store_true",
        help="Copy verified data to the local user cache",
    )
    args = parser.parse_args()
    files = {n: checked(n) for n in DIGESTS}
    if args.cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            target = CACHE / name
            if target.exists() and target.read_bytes() == data:
                continue
            with target.open("xb") as f:
                f.write(data)
        print(CACHE)
    print("Verified", len(files), "local handwriting assets.")


if __name__ == "__main__":
    main()
