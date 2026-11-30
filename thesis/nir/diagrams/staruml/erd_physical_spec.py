"""Физическая модель данных (подраздел 3.3)."""
import json, sys
def N(id, name, x, y, cols): return {"id": id, "name": name, "x": x, "y": y, "cols": cols}
def E(a, b, c1, c2): return {"from": a, "to": b, "c1": c1, "c2": c2}
nodes = [
    N("reg", "regions", 10, 30, [["PK", "id", "bigint"], ["", "name", "text"]]),
    N("pt", "property_types", 600, 30, [["PK", "id", "bigint"], ["", "name", "text"]]),
    N("prop", "properties", 270, 110, [
        ["PK", "id", "bigint"], ["FK", "region_id", "bigint"], ["FK", "property_type_id", "bigint"],
        ["", "address", "text"], ["", "latitude", "numeric(10,7)"], ["", "longitude", "numeric(10,7)"],
        ["", "area_m2", "numeric(12,2)"], ["", "rooms", "smallint"], ["", "floor", "smallint"],
        ["", "floors_total", "smallint"], ["", "land_area_m2", "numeric(14,2)"]]),
    N("ad", "ads", 270, 420, [
        ["PK", "id", "bigint"], ["FK", "property_id", "bigint"], ["FK", "source_code", "text"],
        ["", "external_id", "text"], ["", "url", "text"], ["", "deal_type", "text"],
        ["", "market_segment", "text"], ["", "description", "text"], ["", "is_active", "boolean"],
        ["", "observed_at", "timestamptz"], ["", "photos", "jsonb"], ["", "photos_observed_at", "timestamptz"]]),
    N("src", "sources", 10, 480, [["PK", "code", "text"], ["", "enabled", "boolean"]]),
    N("ph", "price_history", 640, 480, [
        ["PK", "id", "bigint"], ["FK", "ad_id", "bigint"], ["", "observed_at", "timestamptz"],
        ["", "price_rub", "numeric(16,2)"], ["", "price_kind", "text"]]),
]
edges = [E("reg", "prop", "1", "0..*"), E("pt", "prop", "1", "0..*"), E("prop", "ad", "1", "1..*"),
         E("src", "ad", "1", "0..*"), E("ad", "ph", "1", "0..*")]
d = {"name": "umlE12_physical_model", "type": "erd", "nodes": nodes, "edges": edges}
json.dump({"out": sys.argv[1], "diagrams": [d]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
