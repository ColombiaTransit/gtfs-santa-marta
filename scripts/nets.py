"""
The two route networks of this repo:

  tpc  the routes that run today -> build/work/ (default), frozen in data/ by make_tables.py
  sm   the planned network SM101-SM122 of the SETP -> planned/

Scripts take the network as first argument: `--net sm`.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NETS = {
    "tpc": {"vias": ROOT / "sources" / "vias", "out": ROOT / "build" / "work", "stop_prefix": "TPC",
            "landmarks": [ROOT / "sources" / "landmarks.csv", ROOT / "sources" / "depots.csv"],
            "extra_stops": ROOT / "sources" / "moovit_stops.csv"},
    "sm": {"vias": ROOT / "planned" / "vias", "out": ROOT / "planned", "stop_prefix": "SM",
           "landmarks": [ROOT / "sources" / "landmarks.csv"], "extra_stops": None},
}


def parse_args(argv: list[str]) -> tuple[str, dict, list[str]]:
    """'--net sm SM101' -> ('sm', cfg, ['SM101'])"""
    args = list(argv)
    net = "tpc"
    if "--net" in args:
        i = args.index("--net")
        net = args[i + 1]
        del args[i:i + 2]
    return net, NETS[net], args
