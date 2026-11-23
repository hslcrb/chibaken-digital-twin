#!/usr/bin/env python3
"""Clip MLIT N02 public passenger railway lines to the N03 Chiba boundaries."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

URL = "https://nlftp.mlit.go.jp/ksj/gml/data/N02/N02-25/N02-25_GML.zip"
SHA = "aaf76af133b2e771e538fabc4646d2e443dc1d5a67b221382a28d744e706cc9f"

def convert(input_zip, land_json):
    assert sha256(input_zip.read_bytes()).hexdigest() == SHA, "Wrong MLIT N02 archive"
    municipalities = json.loads(land_json.read_text())["municipalities"]
    assert len(municipalities) == 54, "Chiba boundary missing municipality"
    with TemporaryDirectory() as tempdir, ZipFile(input_zip) as archive:
        root = Path(tempdir)
        def run(*args):
            subprocess.run(["ogr2ogr", *map(str,args)], check=True, cwd=root)
        def write(path,data):
            (root / path).write_text(json.dumps(data, ensure_ascii=False))
        write("land.geojson", {"type":"FeatureCollection","features":[
            {"type":"Feature","properties":{"code":m["code"]},"geometry":m["geometry"]} for m in municipalities]})
        run("-f","GeoJSON","union.geojson","land.geojson","-dialect","SQLite",
            "-sql","SELECT ST_Union(ST_MakeValid(geometry)) AS geometry FROM land")
        result = {}
        for kind in ["RailroadSection","Station"]:
            name = f"N02-25_GML/UTF-8/N02-25_{kind}.geojson"
            (root / "input.geojson").write_bytes(archive.read(name))
            run("-f","GeoJSON","clipped.geojson","input.geojson","-clipsrc","union.geojson",
                "-nlt","MULTILINESTRING","-lco","COORDINATE_PRECISION=7")
            output = json.loads((root/"clipped.geojson").read_text())
            (root/"clipped.geojson").unlink()
            records = []
            for feature in output["features"]:
                p = feature["properties"]
                g = feature["geometry"]
                if not g or not g["coordinates"]:
                    continue
                entry={"line":p["N02_003"],"operator":p["N02_004"],"mode":p["N02_001"],
                       "parts":g["coordinates"]}
                if kind == "Station":
                    entry.update(name=p["N02_005"], group=p.get("N02_005g"))
                records.append(entry)
            result["routes" if kind=="RailroadSection" else "stations"] = records
        result["source"] = {"publisher":"国土交通省","dataset":"国土数値情報（鉄道データ）",
            "edition":"2025-12-31","url":URL,"sha256":SHA,"license":"CC-BY-4.0",
            "changes":"Clipped to union of Chiba N03 municipalities; lines are map geometry, not operations.",
            "official":"https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html"}
        return result

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n02",type=Path)
    parser.add_argument("chiba",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    out=convert(args.n02,args.chiba)
    args.out.write_text(json.dumps(out, ensure_ascii=False,separators=(',',':')) + '\n')
    print({k:len(out[k]) for k in ["routes","stations"]},args.out)
