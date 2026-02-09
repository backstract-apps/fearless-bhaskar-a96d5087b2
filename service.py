from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    from fastapi import HTTPException

    # ISO format with timezone handling
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            pass
    # supported datetime formats
    formats_to_try = [
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d-%m-%YT%H:%M:%S",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y",
    ]
    for fmt in formats_to_try:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue

    raise HTTPException(
        status_code=422,
        detail=f"Improper format in datetime: {date_string}. Expected formats: ISO 8601, YYYY-MM-DD [HH:MM:SS[.ffffff]], or DD-MM-YYYY [HH:MM:SS]",
    )


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_items(request: Request, db: Session):

    query = db.query(models.Items)

    items_all = query.all()
    items_all = (
        [new_data.to_dict() for new_data in items_all] if items_all else items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_all": items_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    username: str = raw_data.username
    email: str = raw_data.email
    password_hash: str = raw_data.password_hash
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "username": username,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "password_hash": password_hash,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    username: str = raw_data.username
    email: str = raw_data.email
    password_hash: str = raw_data.password_hash
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "username": username,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "password_hash": password_hash,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_items_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Items)
    query = query.filter(and_(models.Items.id == id))

    items_one = query.first()

    items_one = (
        (items_one.to_dict() if hasattr(items_one, "to_dict") else vars(items_one))
        if items_one
        else items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_one": items_one},
    }
    return res


async def post_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostItems,
):
    owner_id: Union[int, float] = raw_data.owner_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "owner_id": owner_id,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_items = models.Items(**record_to_be_added)
    db.add(new_items)
    db.commit()
    # db.refresh(new_items)
    items_inserted_record = new_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_inserted_record": items_inserted_record},
    }
    return res


async def put_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutItemsId,
):
    id: Union[int, float] = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Items)
    query = query.filter(and_(models.Items.id == id))
    items_edited_record = query.first()

    if items_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "owner_id": owner_id,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(items_edited_record, key, value)

        db.commit()

        # db.refresh(items_edited_record)

        items_edited_record = (
            items_edited_record.to_dict()
            if hasattr(items_edited_record, "to_dict")
            else vars(items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_edited_record": items_edited_record},
    }
    return res


async def delete_items_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Items)
    query = query.filter(and_(models.Items.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        items_deleted = record_to_delete.to_dict()
    else:
        items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_deleted": items_deleted},
    }
    return res
