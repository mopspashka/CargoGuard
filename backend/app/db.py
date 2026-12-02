from pymongo import ASCENDING, MongoClient

from app.config import settings

_client: MongoClient | None = None


def mongo_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(settings.mongo_url, serverSelectionTimeoutMS=3000)
    return _client


def get_db():
    return mongo_client()[settings.mongo_db]


def ensure_indexes(db) -> None:
    # Справочники
    db.points.create_index("id", unique=True)
    db.points.create_index("code", unique=True)
    db.roles.create_index("id", unique=True)
    db.roles.create_index("code", unique=True)
    db.permissions.create_index("id", unique=True)
    db.permissions.create_index([("role", ASCENDING), ("action", ASCENDING)], unique=True)
    db.weight_groups.create_index("id", unique=True)
    db.weight_groups.create_index("code", unique=True)
    db.tariffs.create_index("id", unique=True)
    db.tariffs.create_index("groupCode", unique=True)
    db.checklist_steps.create_index("id", unique=True)
    db.checklist_steps.create_index([("direction", ASCENDING), ("position", ASCENDING)], unique=True)

    # Участники и персонал
    db.buyers.create_index("id", unique=True)
    db.sellers.create_index("id", unique=True)
    db.users.create_index("login", unique=True)
    db.users.create_index("id", unique=True)
    db.users.create_index([("pointId", ASCENDING)])
    db.users.create_index([("roleId", ASCENDING)])

    # Операции
    db.orders.create_index("id", unique=True)
    db.orders.create_index("qr", unique=True)
    db.orders.create_index([("stage", ASCENDING)])
    db.orders.create_index([("pointId", ASCENDING)])
    db.orders.create_index([("buyerId", ASCENDING)])
    db.orders.create_index([("sellerId", ASCENDING)])
    db.orders.create_index([("weightGroupId", ASCENDING)])
    db.photos.create_index("id", unique=True)
    db.photos.create_index([("orderId", ASCENDING)])
    db.inspections.create_index("id", unique=True)
    db.inspections.create_index([("orderId", ASCENDING)])
    db.order_status_history.create_index("id", unique=True)
    db.order_status_history.create_index([("orderId", ASCENDING)])
    db.logs.create_index("id", unique=True)
    db.logs.create_index([("boxId", ASCENDING)])
    db.logs.create_index([("orderId", ASCENDING)])
    db.logs.create_index([("userId", ASCENDING)])


def public(doc: dict | None) -> dict | None:
    if doc is None:
        return None
    clean = dict(doc)
    clean.pop("_id", None)
    clean.pop("passwordHash", None)
    return clean
