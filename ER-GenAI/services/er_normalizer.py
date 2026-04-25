from copy import deepcopy


KEY_MAP = {
    "primary_key": "PK",
    "PRIMARY_KEY": "PK",
    "pk": "PK",
    "PK": "PK",
    "foreign_key": "FK",
    "FOREIGN_KEY": "FK",
    "fk": "FK",
    "FK": "FK",
}


def normalize_er_data(er_data: dict) -> dict:
    """Normalize model output before validation and drawing."""

    data = deepcopy(er_data)
    data.setdefault("entities", [])
    data.setdefault("relations", [])

    for entity in data["entities"]:
        table_name = str(entity.get("table_name", "")).strip()
        name = str(entity.get("name", "")).strip()
        entity["table_name"] = table_name or name
        entity["name"] = name or table_name
        entity.setdefault("attributes", [])

        for attribute in entity["attributes"]:
            raw_key = str(attribute.get("key", "") or "").strip()
            attribute["key"] = KEY_MAP.get(raw_key, "")
            attribute["name"] = str(attribute.get("name", "")).strip()
            attribute["type"] = str(attribute.get("type", "")).strip()

    for relation in data["relations"]:
        relation["relation_name"] = str(relation.get("relation_name", "") or "关联").strip() or "关联"
        relation["cardinality_from"] = str(relation.get("cardinality_from", "1")).upper()
        relation["cardinality_to"] = str(relation.get("cardinality_to", "N")).upper()

    return data
