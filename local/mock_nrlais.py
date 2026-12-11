"""MOCK of the NRLAIS parcel API for the local stack. Every parcel here is invented.

Answers GET /pub-api/v1/parcel-data the way spec V1.2 does, for the land ids of the
local registry's demo farmers. Areas equal what the registry already holds, so a
test run does not distort the demo data.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlparse


def square(x, y, dx, dy):
    ring = [(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy), (x, y)]
    return "POLYGON((%s))" % ", ".join(f"{a} {b}" for a, b in ring)


def parcel(upid, area, use, wkt):
    return {"upid": upid, "parcelArea": area, "landUse": use, "geometryWkt": wkt,
            "rights": [{"rightType": "Ownership", "party": {"name": "MOCK", "isorphan": "No"}}],
            "restrictions": []}


BY_UPID = {  # geometry in WGS84 degrees
    "DEMO-LAND-1": parcel("DEMO-LAND-1", 25000, "Annual Crop", square(37.75, 6.2, 0.00143, 0.00143)),
    # geometry in Adindan UTM 37N meters
    "HHD-LAND-1": parcel("HHD-LAND-1", 12500, "Grazing", square(361700, 685500, 111.8, 111.8)),
}
BY_ADJUDICATION = {  # 404 as a UPID, found on the second request
    "DEMO-LAND-2": parcel("MOCK-UPID-2", 7500, "Perennial Crop", square(37.752, 6.2, 0.00078, 0.00078)),
}
IDENTIFIERS = {"upid": BY_UPID, "adjudication-id": BY_ADJUDICATION,
               "title-deed-no": {}, "national-id": {}}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        query = dict(parse_qsl(url.query))
        used = [name for name in IDENTIFIERS if name in query]
        if url.path != "/pub-api/v1/parcel-data":
            return self.answer(404, {"error": "no such endpoint"})
        if self.headers.get("api-key") != os.environ["MOCK_API_KEY"]:
            return self.answer(401, {"error": "Unauthorized"})
        if len(used) != 1 or set(query) - {used[0], "data-depth"}:
            return self.answer(400, {"error": "exactly one identifier must be supplied"})
        found = IDENTIFIERS[used[0]].get(query[used[0]])
        if found is None:
            return self.answer(404, {"error": f"MOCK: no parcel for {used[0]}"})
        self.answer(200, {"parcel": found})

    def answer(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
