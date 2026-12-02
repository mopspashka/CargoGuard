# -*- coding: utf-8 -*-
import json
import secrets
from datetime import datetime
from pathlib import Path

from app.db import ensure_indexes, public
from app.security import PERMISSIONS, ROLE_LABEL, STUDY_PASSWORDS, hash_password
from app.services.photos import save_stand_card
from app.services.refs import upsert_buyer, upsert_seller
from app.services.weight import group_for_weight

DATA = Path(__file__).resolve().parent / "demo_data.json"

ALL_COLLECTIONS = [
    "points",
    "roles",
    "permissions",
    "weight_groups",
    "tariffs",
    "checklist_steps",
    "buyers",
    "sellers",
    "users",
    "orders",
    "photos",
    "inspections",
    "order_status_history",
    "logs",
    "settings",
]

POINTS = [
    {"id": "PNT-01", "code": "PVZ-5042", "name": "ПВЗ #5042", "kind": "pvz"},
    {"id": "PNT-02", "code": "HQ-ESCROW", "name": "ЦО 5Post (Эскроу)", "kind": "office"},
    {"id": "PNT-03", "code": "NET-ALL", "name": "Все точки 5Post", "kind": "network"},
    {"id": "PNT-04", "code": "SB-DASH", "name": "Дашборд споров", "kind": "security"},
]

ROLES = [
    {"id": "ROLE-01", "code": "controller", "label": "Контролер"},
    {"id": "ROLE-02", "code": "accounting", "label": "Бухгалтерия"},
    {"id": "ROLE-03", "code": "admin", "label": "Администратор"},
    {"id": "ROLE-04", "code": "security", "label": "Служба безопасности"},
]

# Подписи групп. Пороги 3 кг и 20 кг остаются в коде weight.py.
WEIGHT_GROUPS = [
    {"id": "WG-01", "code": "0-3", "label": "0-3 кг", "sort": 1},
    {"id": "WG-02", "code": "3-20", "label": "3-20 кг", "sort": 2},
    {"id": "WG-03", "code": "20+", "label": "20-100+ кг", "sort": 3},
]

TARIFFS = [
    {"id": "TRF-01", "weightGroupId": "WG-01", "groupCode": "0-3", "amount": 600, "sort": 1},
    {"id": "TRF-02", "weightGroupId": "WG-02", "groupCode": "3-20", "amount": 1100, "sort": 2},
    {"id": "TRF-03", "weightGroupId": "WG-03", "groupCode": "20+", "amount": 1750, "sort": 3},
]

CHECKLIST_STEPS = [
    {
        "id": "STP-01",
        "direction": "send",
        "position": 1,
        "text": "Коробка вскрыта под камерой, товар соответствует описанию",
    },
    {
        "id": "STP-02",
        "direction": "send",
        "position": 2,
        "text": "Серийный номер и пломбы совпадают",
    },
    {
        "id": "STP-03",
        "direction": "send",
        "position": 3,
        "text": "Брак и повреждения отсутствуют",
    },
    {
        "id": "STP-04",
        "direction": "return",
        "position": 1,
        "text": "Возврат вскрыт под камерой: подмены нет",
    },
    {
        "id": "STP-05",
        "direction": "return",
        "position": 2,
        "text": "Серийный номер и пломбы совпадают с отправкой",
    },
    {
        "id": "STP-06",
        "direction": "return",
        "position": 3,
        "text": "Товар в порядке, новых дефектов нет",
    },
]

USERS = [
    {
        "id": "USR-01",
        "login": "controller",
        "name": "Мамбетов Р. Р.",
        "role": "controller",
        "roleId": "ROLE-01",
        "pointId": "PNT-01",
        "point": "ПВЗ #5042",
    },
    {
        "id": "USR-02",
        "login": "accounting",
        "name": "Соколова Е. М.",
        "role": "accounting",
        "roleId": "ROLE-02",
        "pointId": "PNT-02",
        "point": "ЦО 5Post (Эскроу)",
    },
    {
        "id": "USR-03",
        "login": "admin",
        "name": "Черакаев А. А.",
        "role": "admin",
        "roleId": "ROLE-03",
        "pointId": "PNT-03",
        "point": "Все точки 5Post",
    },
    {
        "id": "USR-04",
        "login": "security",
        "name": "Служба безопасности",
        "role": "security",
        "roleId": "ROLE-04",
        "pointId": "PNT-04",
        "point": "Дашборд споров",
    },
]


def _steps_map() -> dict:
    result = {"send": [], "return": []}
    for step in CHECKLIST_STEPS:
        result[step["direction"]].append(step["text"])
    return result


def _tariffs_map() -> dict:
    return {item["groupCode"]: item["amount"] for item in TARIFFS}


def _seed_references(db) -> None:
    if db.points.count_documents({}) == 0:
        db.points.insert_many(POINTS)
    if db.roles.count_documents({}) == 0:
        db.roles.insert_many(ROLES)
    if db.weight_groups.count_documents({}) == 0:
        db.weight_groups.insert_many(WEIGHT_GROUPS)
    if db.tariffs.count_documents({}) == 0:
        db.tariffs.insert_many(TARIFFS)
    if db.checklist_steps.count_documents({}) == 0:
        db.checklist_steps.insert_many(CHECKLIST_STEPS)
    if db.permissions.count_documents({}) == 0:
        rows = []
        index = 1
        role_ids = {item["code"]: item["id"] for item in ROLES}
        for action, roles in PERMISSIONS.items():
            for role in sorted(roles):
                rows.append(
                    {
                        "id": f"PERM-{index:02d}",
                        "roleId": role_ids[role],
                        "role": role,
                        "action": action,
                    }
                )
                index += 1
        db.permissions.insert_many(rows)


def _seed_users(db) -> None:
    if db.users.count_documents({}) > 0:
        return
    for user in USERS:
        db.users.insert_one(
            {
                **user,
                "roleLabel": ROLE_LABEL[user["role"]],
                "status": "Активен",
                "passwordHash": hash_password(STUDY_PASSWORDS[user["login"]]),
            }
        )


def _seed_settings(db) -> None:
    if db.settings.count_documents({"_id": "app"}) > 0:
        return
    db.settings.insert_one(
        {
            "_id": "app",
            "commissionRate": 0.03,
            "tariffs": _tariffs_map(),
            "steps": _steps_map(),
        }
    )


def _point_for_order(stage: str) -> str:
    if stage in {"in_pvz", "warehouse_return", "deal_closed", "return_completed", "dispute_closed"}:
        return "PNT-01"
    return "PNT-02"


def _seed_orders(db) -> None:
    if db.orders.count_documents({}) > 0:
        return
    demo = json.loads(DATA.read_text(encoding="utf-8"))
    groups = {item["code"]: item["id"] for item in db.weight_groups.find()}
    for order in demo["orders"]:
        group = group_for_weight(float(order["weightKg"]))
        buyer = upsert_buyer(db, order["buyer"], order.get("buyerPhone", ""), order.get("buyerAccount", ""))
        seller = upsert_seller(db, order["seller"], order.get("sellerAccount", ""))
        order["group"] = group
        order["weightGroupId"] = groups[group]
        order["buyerId"] = buyer["id"]
        order["sellerId"] = seller["id"]
        order["pointId"] = _point_for_order(order["stage"])
        order["photoId"] = ""
        order["createdAt"] = datetime.now().isoformat(timespec="seconds")
        order.setdefault("photoPath", "")
        db.orders.insert_one(order)
        if order["stage"] == "deal_closed" and order["group"] == "0-3":
            name = save_stand_card(order)
            photo_id = f"PHT-{order['id']}"
            db.photos.insert_one(
                {
                    "id": photo_id,
                    "orderId": order["id"],
                    "fileName": name,
                    "role": "controller",
                    "userId": "USR-01",
                    "actorName": "Мамбетов Р. Р.",
                    "source": "stand-card",
                    "createdAt": datetime.now().isoformat(timespec="seconds"),
                }
            )
            db.orders.update_one(
                {"id": order["id"]},
                {"$set": {"photoPath": name, "photoId": photo_id}},
            )
    for log in demo["logs"]:
        log["createdAt"] = datetime.now().isoformat(timespec="seconds")
        log["orderId"] = log.get("boxId", "")
        log.setdefault("userId", "")
        db.logs.insert_one(log)


def _backfill_links(db) -> None:
    """Старая база с 4 коллекциями получает ключи связей без удаления заказов."""
    point_by_name = {item["name"]: item["id"] for item in db.points.find()}
    role_by_code = {item["code"]: item["id"] for item in db.roles.find()}
    groups = {item["code"]: item["id"] for item in db.weight_groups.find()}
    for user in db.users.find():
        patch = {}
        if not user.get("roleId") and user.get("role") in role_by_code:
            patch["roleId"] = role_by_code[user["role"]]
        if not user.get("pointId") and user.get("point") in point_by_name:
            patch["pointId"] = point_by_name[user["point"]]
        if patch:
            db.users.update_one({"id": user["id"]}, {"$set": patch})
    for order in db.orders.find():
        patch = {}
        if not order.get("buyerId") and order.get("buyer"):
            buyer = upsert_buyer(
                db,
                order["buyer"],
                order.get("buyerPhone", ""),
                order.get("buyerAccount", ""),
            )
            patch["buyerId"] = buyer["id"]
        if not order.get("sellerId") and order.get("seller"):
            seller = upsert_seller(db, order["seller"], order.get("sellerAccount", ""))
            patch["sellerId"] = seller["id"]
        group = order.get("group") or group_for_weight(float(order.get("weightKg") or 1))
        if not order.get("weightGroupId") and group in groups:
            patch["weightGroupId"] = groups[group]
            patch["group"] = group
        if not order.get("pointId"):
            patch["pointId"] = _point_for_order(order.get("stage") or "warehouse_send")
        if "photoId" not in order:
            patch["photoId"] = order.get("photoId") or ""
        if order.get("photoPath") and not order.get("photoId"):
            existing = db.photos.find_one({"orderId": order["id"]})
            if existing is None:
                photo_id = f"PHT-{order['id']}"
                db.photos.insert_one(
                    {
                        "id": photo_id,
                        "orderId": order["id"],
                        "fileName": order["photoPath"],
                        "role": "controller",
                        "userId": "USR-01",
                        "actorName": "Мамбетов Р. Р.",
                        "source": "backfill",
                        "createdAt": datetime.now().isoformat(timespec="seconds"),
                    }
                )
                patch["photoId"] = photo_id
            else:
                patch["photoId"] = existing["id"]
        if patch:
            db.orders.update_one({"id": order["id"]}, {"$set": patch})
    for log in db.logs.find({"orderId": {"$exists": False}}):
        db.logs.update_one({"id": log["id"]}, {"$set": {"orderId": log.get("boxId", ""), "userId": log.get("userId", "")}})


def seed_if_empty(db) -> None:
    ensure_indexes(db)
    _seed_references(db)
    _seed_users(db)
    _seed_settings(db)
    _seed_orders(db)
    _backfill_links(db)


def reset_demo(db) -> dict:
    """Полный учебный набор заново. Только для администратора."""
    ensure_indexes(db)
    for name in ALL_COLLECTIONS:
        db[name].drop()
    seed_if_empty(db)
    return {
        "ok": True,
        "collections": {name: db[name].count_documents({}) for name in ALL_COLLECTIONS},
    }


def load_settings(db) -> dict:
    doc = db.settings.find_one({"_id": "app"})
    if doc is None:
        seed_if_empty(db)
        doc = db.settings.find_one({"_id": "app"})
    tariffs = {
        item["groupCode"]: int(item["amount"])
        for item in db.tariffs.find().sort("sort", 1)
    }
    steps = {"send": [], "return": []}
    for step in db.checklist_steps.find().sort([("direction", 1), ("position", 1)]):
        steps.setdefault(step["direction"], []).append(step["text"])
    if not tariffs:
        tariffs = dict(doc.get("tariffs") or _tariffs_map())
    if not steps["send"]:
        steps = dict(doc.get("steps") or _steps_map())
    merged = dict(doc)
    merged["tariffs"] = tariffs
    merged["steps"] = steps
    return merged


def sync_settings_view(db, rate: float, tariffs: dict) -> None:
    db.settings.update_one(
        {"_id": "app"},
        {"$set": {"commissionRate": rate, "tariffs": tariffs, "steps": _steps_map()}},
        upsert=True,
    )
    for code, amount in tariffs.items():
        db.tariffs.update_one({"groupCode": code}, {"$set": {"amount": int(amount)}})


def new_qr(db) -> str:
    for _ in range(8):
        qr = f"5POST-QR-{secrets.randbelow(90000) + 10000}"
        if db.orders.count_documents({"qr": qr}) == 0:
            return qr
    raise RuntimeError("Не удалось выдать уникальный QR")


def _public_users(db) -> list:
    points = {item["id"]: item for item in db.points.find()}
    users = []
    for user in db.users.find({}, {"passwordHash": 0}).sort("id", 1):
        item = public(user)
        point = points.get(item.get("pointId") or "")
        if point:
            item["point"] = point["name"]
        users.append(item)
    return users


def state_payload(db) -> dict:
    settings_doc = load_settings(db)
    orders = [public(order) for order in db.orders.find().sort("createdAt", -1)]
    logs = [public(log) for log in db.logs.find().sort("createdAt", -1)]
    return {
        "commissionRate": settings_doc["commissionRate"],
        "tariffs": settings_doc["tariffs"],
        "steps": settings_doc.get("steps", {}),
        "users": _public_users(db),
        "orders": orders,
        "logs": logs,
        "schema": {
            "collections": ALL_COLLECTIONS,
            "points": db.points.count_documents({}),
            "roles": db.roles.count_documents({}),
            "permissions": db.permissions.count_documents({}),
            "weight_groups": db.weight_groups.count_documents({}),
            "tariffs": db.tariffs.count_documents({}),
            "checklist_steps": db.checklist_steps.count_documents({}),
            "buyers": db.buyers.count_documents({}),
            "sellers": db.sellers.count_documents({}),
            "photos": db.photos.count_documents({}),
            "inspections": db.inspections.count_documents({}),
            "order_status_history": db.order_status_history.count_documents({}),
        },
    }
