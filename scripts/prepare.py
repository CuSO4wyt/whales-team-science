"""Read the CC0 Harvard Dataverse article records. Build a portable sample plus optional full arrays."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd

DOI = "10.7910/DVN/JPWNNK"
FILE_ID = 10296408
FILENAME = "year_PubMedID_teamsize_impact_disrup_title.txt"
MD5 = "1bbd7dbe12487d0fa40901e1b0ad51e0"
COLUMNS = ["year", "team", "citations", "D"]


def selected(index):
    """SplitMix64 finalizer on zero-based original row position. Fixed archive determines positions."""
    key = index.astype(np.uint64) + np.uint64(0x9e3779b97f4a7c15)
    key = (key ^ (key >> 30)) * np.uint64(0xbf58476d1ce4e5b9)
    key = (key ^ (key >> 27)) * np.uint64(0x94d049bb133111eb)
    return ((key ^ (key >> 31)) & np.uint64(127)) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--full", type=Path, help="optional compressed full arrays for recomputing population summaries")
    args = parser.parse_args()
    with args.archive.open("rb") as f:
        if hashlib.file_digest(f, "md5").hexdigest() != MD5:
            raise ValueError("File does not match the published Dataverse MD5.")
    args.data.mkdir(parents=True, exist_ok=True)
    counts = dict(read=0, invalid_numeric=0, outside_period=0, invalid_team=0, uncited=0, invalid_disruption=0, eligible=0)
    samples = {key: [] for key in COLUMNS}
    full = {key: [] for key in COLUMNS}
    with zipfile.ZipFile(args.archive) as z, z.open(FILENAME) as f:
        # Ignore the unneeded title, including any tabs or quotation marks inside it.
        for frame in pd.read_csv(f, sep="\t", header=None, usecols=[0, 2, 3, 4], chunksize=250000,
                                 quoting=csv.QUOTE_NONE, encoding_errors="replace", dtype=str,
                                 na_filter=False, skip_blank_lines=False):
            frame.columns = COLUMNS
            a = frame.apply(pd.to_numeric, errors="coerce")
            row = counts["read"] + np.arange(len(a), dtype=np.uint64)
            counts["read"] += len(a)
            keep = np.ones(len(a), dtype=bool)
            for name, condition in [
                ("invalid_numeric", np.isfinite(a).all(axis=1)),
                ("outside_period", a.year.between(1954, 2014)),
                ("invalid_team", (a.team >= 1) & (a.team == np.floor(a.team))),
                ("uncited", (a.citations >= 1) & (a.citations == np.floor(a.citations))),
                ("invalid_disruption", a.D.between(-1, 1)),
            ]:
                ok = np.asarray(condition)
                counts[name] += int((keep & ~ok).sum())
                keep &= ok
            sample = keep & selected(row)
            counts["eligible"] += int(keep.sum())
            for key, dtype in zip(COLUMNS, ("int16", "int32", "int32", "float64")):
                arr = a[key].to_numpy()
                samples[key].append(arr[sample].astype(dtype))
                if args.full:
                    full[key].append(arr[keep].astype(dtype))
    snapshot = {k:np.concatenate(v) for k,v in samples.items()}
    np.savez_compressed(args.data / "articles-sample.npz", **snapshot)
    if args.full:
        args.full.parent.mkdir(parents=True, exist_ok=True)
        np.savez(args.full, **{k:np.concatenate(v) for k,v in full.items()})
    metadata = dict(doi=DOI, version="4.0", file_id=FILE_ID, archive_md5=MD5, license="CC0 1.0",
                    member=FILENAME, url=f"https://dataverse.harvard.edu/api/access/datafile/{FILE_ID}",
                    counts=counts, years=[1954,2014], observed_years=[int(snapshot["year"].min()), int(snapshot["year"].max())],
                    sample_n=len(snapshot["D"]), sampling="SplitMix64 over zero-based source row IDs, lowest 7 bits zero; one chance in 128",
                    unit="one source row per article; no deduplication by title or mapped PubMed ID",
                    retrieved="2026-12-07")
    (args.data / "manifest.json").write_text(json.dumps(metadata, indent=2)+"\n")
    print(json.dumps(counts), "sample", metadata["sample_n"])


if __name__ == "__main__":
    main()
