"""Load the turbine records and see what each way of reading them costs.

  python labs/cosmos/turbines.py <COSMOS_ENDPOINT>

It uses your sign-in (azd auth login) and the REST API, so you can see every header.
Cosmos DB has one currency for all work: the request unit (RU).
"""

import json
import sys
from datetime import UTC, datetime
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

import httpx

DATA = Path(__file__).resolve().parents[2] / "data" / "fleet" / "turbines.json"
DOCS = "/dbs/fleet/colls/turbines/docs"


class Container:
    def __init__(self, endpoint: str, token: str, http: httpx.Client | None = None) -> None:
        self._url = endpoint.rstrip("/")
        self._sign_in = quote(f"type=aad&ver=1.0&sig={token}", safe="")
        self._http = http or httpx.Client(timeout=30)

    def _send(self, method: str, path: str, body=None, headers=None) -> tuple[dict, float]:
        base = {
            "Content-Type": "application/json",
            "Authorization": self._sign_in,
            "x-ms-date": format_datetime(datetime.now(UTC), usegmt=True),
            "x-ms-version": "2020-07-15",
        }
        content = json.dumps(body) if body is not None else None
        url = self._url + path
        reply = self._http.request(method, url, content=content, headers=base | (headers or {}))
        reply.raise_for_status()
        return reply.json(), float(reply.headers.get("x-ms-request-charge", 0))

    def save(self, item: dict) -> float:
        partition = json.dumps([item["site"]])
        headers = {"x-ms-documentdb-partitionkey": partition, "x-ms-documentdb-is-upsert": "true"}
        return self._send("POST", DOCS, item, headers)[1]

    def read(self, site: str, turbine_id: str) -> tuple[dict, float]:
        headers = {"x-ms-documentdb-partitionkey": json.dumps([site])}
        return self._send("GET", f"{DOCS}/{turbine_id}", headers=headers)

    def query(self, text: str, site: str | None = None) -> tuple[list[dict], float]:
        headers = {"x-ms-documentdb-isquery": "true", "Content-Type": "application/query+json"}
        if site:
            headers["x-ms-documentdb-partitionkey"] = json.dumps([site])
        else:
            headers["x-ms-documentdb-query-enablecrosspartition"] = "true"
        body, charge = self._send("POST", DOCS, {"query": text, "parameters": []}, headers)
        return body["Documents"], charge


def main(container: Container) -> None:
    turbines = json.loads(DATA.read_text(encoding="utf-8"))
    total = sum(container.save(turbine) for turbine in turbines)
    print(f"wrote {len(turbines)} records                     {total:6.2f} RU")
    first = turbines[0]
    item, charge = container.read(first["site"], first["id"])
    print(f"read {item['id']} by site and id               {charge:6.2f} RU")
    same = f"SELECT * FROM c WHERE c.id = '{first['id']}'"  # noqa: S608 (value from our own file)
    _, charge = container.query(same, first["site"])
    print(f"find {item['id']} with a query in its site     {charge:6.2f} RU")
    found, charge = container.query("SELECT * FROM c WHERE c.status = 'stopped'")
    print(f"find {len(found)} stopped turbines in all sites  {charge:6.2f} RU")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    from azure.identity import AzureDeveloperCliCredential

    address = sys.argv[1].rstrip("/")
    main(Container(address, AzureDeveloperCliCredential().get_token(f"{address}/.default").token))
