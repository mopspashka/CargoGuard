# -*- coding: utf-8 -*-
"""Ссылки между коллекциями. Ответ странице по-прежнему плоский."""
from datetime import datetime

from app.services.journal import next_id


def find_user_by_role(db, role: str) -> dict | None:
    return db.users.find_one({"role": role})


def weight_group_doc(db, code: str) -> dict:
    doc = db.weight_groups.find_one({"code": code})
    if doc is None:
        raise RuntimeError(f"Нет справочника группы {code}")
    return doc


def upsert_buyer(db, name: str, phone: str = "", account: str = "") -> dict:
    name = name.strip()
    phone = (phone or "").strip()
    account = (account or "").strip()
    query = {"name": name}
    if phone:
        query["phone"] = phone
    existing = db.buyers.find_one(query)
    if existing:
        patch = {}
        if phone and existing.get("phone") != phone:
            patch["phone"] = phone
        if account and existing.get("account") != account:
            patch["account"] = account
        if patch:
            db.buyers.update_one({"id": existing["id"]}, {"$set": patch})
            existing.update(patch)
        return existing
    doc = {
        "id": next_id(db, "buyers", "BUY-"),
        "name": name,
        "phone": phone,
        "account": account,
        "createdAt": datetime.now().isoformat(timespec="seconds"),
    }
    db.buyers.insert_one(doc)
    return doc


def upsert_seller(db, name: str, account: str = "") -> dict:
    name = name.strip()
    account = (account or "").strip()
    existing = db.sellers.find_one({"name": name})
    if existing:
        if account and existing.get("account") != account:
            db.sellers.update_one({"id": existing["id"]}, {"$set": {"account": account}})
            existing["account"] = account
        return existing
    doc = {
        "id": next_id(db, "sellers", "SEL-"),
        "name": name,
        "account": account,
        "createdAt": datetime.now().isoformat(timespec="seconds"),
    }
    db.sellers.insert_one(doc)
    return doc


def default_order_point_id(db, role: str | None = None) -> str:
    if role == "accounting":
        point = db.points.find_one({"code": "HQ-ESCROW"})
        if point:
            return point["id"]
    point = db.points.find_one({"code": "PVZ-5042"})
    if point:
        return point["id"]
    first = db.points.find_one(sort=[("id", 1)])
    return first["id"] if first else ""


def record_status(db, order: dict, from_stage: str, to_stage: str, role: str, actor_name: str) -> dict:
    user = db.users.find_one({"role": role}) if role else None
    doc = {
        "id": next_id(db, "order_status_history", "HST-"),
        "orderId": order["id"],
        "fromStage": from_stage,
        "toStage": to_stage,
        "role": role,
        "userId": user["id"] if user else "",
        "actorName": actor_name,
        "createdAt": datetime.now().isoformat(timespec="seconds"),
    }
    db.order_status_history.insert_one(doc)
    return doc


def record_inspection(
    db,
    order: dict,
    direction: str,
    approved: bool,
    steps: list,
    role: str,
    actor_name: str,
    note: str = "",
) -> dict:
    user = db.users.find_one({"role": role}) if role else None
    doc = {
        "id": next_id(db, "inspections", "INSP-"),
        "orderId": order["id"],
        "direction": direction,
        "approved": approved,
        "note": note,
        "steps": steps,
        "role": role,
        "userId": user["id"] if user else "",
        "actorName": actor_name,
        "createdAt": datetime.now().isoformat(timespec="seconds"),
    }
    db.inspections.insert_one(doc)
    return doc


def record_photo(db, order: dict, file_name: str, role: str, actor_name: str, source: str) -> dict:
    user = db.users.find_one({"role": role}) if role else None
    existing = db.photos.find_one({"orderId": order["id"]})
    if existing:
        db.photos.update_one(
            {"id": existing["id"]},
            {
                "$set": {
                    "fileName": file_name,
                    "role": role,
                    "userId": user["id"] if user else "",
                    "actorName": actor_name,
                    "source": source,
                    "updatedAt": datetime.now().isoformat(timespec="seconds"),
                }
            },
        )
        existing.update(
            {
                "fileName": file_name,
                "role": role,
                "userId": user["id"] if user else "",
                "actorName": actor_name,
                "source": source,
            }
        )
        return existing
    doc = {
        "id": next_id(db, "photos", "PHT-"),
        "orderId": order["id"],
        "fileName": file_name,
        "role": role,
        "userId": user["id"] if user else "",
        "actorName": actor_name,
        "source": source,
        "createdAt": datetime.now().isoformat(timespec="seconds"),
    }
    db.photos.insert_one(doc)
    return doc
