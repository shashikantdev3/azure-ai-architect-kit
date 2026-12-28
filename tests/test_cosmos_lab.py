"""The client of labs/cosmos sends what the Cosmos DB REST API asks for (checked with a fake)."""

import importlib.util
import json
from pathlib import Path

import httpx

LAB = Path(__file__).resolve().parents[1] / "labs" / "cosmos" / "turbines.py"


def test_the_requests_and_the_printed_cost(capsys):
    spec = importlib.util.spec_from_file_location("turbines", LAB)
    lab = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lab)
    store, seen = {}, []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "type%3Daad%26ver%3D1.0%26sig%3Dtok.en"
        assert request.headers["x-ms-date"].endswith("GMT")
        partition = json.loads(request.headers.get("x-ms-documentdb-partitionkey", "null"))
        charge = {"x-ms-request-charge": "1.0"}
        if request.method == "GET":
            seen.append("read")
            item = store[(partition[0], request.url.path.rsplit("/", 1)[1])]
            return httpx.Response(200, json=item, headers=charge)
        body = json.loads(request.content)
        if request.headers.get("x-ms-documentdb-isquery"):
            seen.append("query one site" if partition else "query all sites")
            stopped = [t for t in store.values() if t["status"] == "stopped"]
            return httpx.Response(200, json={"Documents": stopped}, headers=charge)
        store[(partition[0], body["id"])] = body
        assert partition == [body["site"]]
        return httpx.Response(201, json=body, headers=charge)

    http = httpx.Client(transport=httpx.MockTransport(handler))
    lab.main(lab.Container("https://fake.documents.azure.com/", "tok.en", http))
    assert seen == ["read", "query one site", "query all sites"]
    assert f"wrote {len(store)} records" in capsys.readouterr().out
