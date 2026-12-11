"""
The two route networks this repo builds, side by side:

  sm   the SETP's planned network SM101–SM122 (setpsantamarta.gov.co)
       -> data/, gtfs/, gtfs.zip
  tpc  the routes that run today (TPC routes 01–25, Consorcio Ziruma and
       Transportes Bastidas) -> tpc/, tpc/gtfs/, gtfs-tpc.zip

Scripts take the network as first argument: `--net tpc` (default sm).
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NETS = {
    "sm": {"vias": ROOT / "data" / "vias", "out": ROOT / "data", "stop_prefix": "SM",
           "landmarks": [ROOT / "data" / "landmarks.csv"], "extra_stops": None},
    "tpc": {"vias": ROOT / "tpc" / "vias", "out": ROOT / "tpc", "stop_prefix": "TPC",
            "landmarks": [ROOT / "data" / "landmarks.csv", ROOT / "tpc" / "landmarks.csv"],
            "extra_stops": ROOT / "tpc" / "moovit_stops.csv"},
}


def parse_args(argv: list[str]) -> tuple[str, dict, list[str]]:
    """'--net tpc SM101' -> ('tpc', cfg, ['SM101'])"""
    args = list(argv)
    net = "sm"
    if "--net" in args:
        i = args.index("--net")
        net = args[i + 1]
        del args[i:i + 2]
    return net, NETS[net], args
