from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkYWtzaGt1bWFyMTE0OEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJiNTA0YjA1MjgxM2Y0NTE1OGQ2MjZlYjE4ZWY0ODcyZCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJEYWtzaEt1bWFyIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMDI2MjI3LCAiZXhwaXJ5X3RpbWUiOiAxNzgyMDI2MjI3fZETLsa5ZgFOsHWNp6Zl-i_PRB6MCyC0clxSNnZAUZfH7zD5S81hyDzXf4bdNyN9g4SZNA7RubRzGy-S8tlRmgI",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_2d02bca5f7da4e56950327f314962732",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """WidDYu_cU5FBY07EWs9r57_WYcuGtv7AtGNr8_PZ-7A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_admin_credentials(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminCredentials)

    admin_credentials_all = query.all()
    admin_credentials_all = (
        [new_data.to_dict() for new_data in admin_credentials_all]
        if admin_credentials_all
        else admin_credentials_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_credentials_all": admin_credentials_all},
    }
    return res


async def get_admin_credentials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminCredentials)
    query = query.filter(and_(models.AdminCredentials.id == id))

    admin_credentials_one = query.first()

    admin_credentials_one = (
        (
            admin_credentials_one.to_dict()
            if hasattr(admin_credentials_one, "to_dict")
            else vars(admin_credentials_one)
        )
        if admin_credentials_one
        else admin_credentials_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_credentials_one": admin_credentials_one},
    }
    return res


async def post_admin_credentials(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminCredentials,
):
    user_id: Union[int, float] = raw_data.user_id
    admin_id_code: str = raw_data.admin_id_code
    security_key_hash: str = raw_data.security_key_hash
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "admin_id_code": admin_id_code,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "security_key_hash": security_key_hash,
    }
    new_admin_credentials = models.AdminCredentials(**record_to_be_added)
    db.add(new_admin_credentials)
    db.commit()
    db.refresh(new_admin_credentials)
    admin_credentials_inserted_record = new_admin_credentials.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "admin_credentials_inserted_record": admin_credentials_inserted_record
        },
    }
    return res


async def get_bmi_records(
    request: Request,
    db: Session,
):

    query = db.query(models.BmiRecords)

    bmi_records_all = query.all()
    bmi_records_all = (
        [new_data.to_dict() for new_data in bmi_records_all]
        if bmi_records_all
        else bmi_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_all": bmi_records_all},
    }
    return res


async def get_motivational_quotes(
    request: Request,
    db: Session,
):

    query = db.query(models.MotivationalQuotes)

    motivational_quotes_all = query.all()
    motivational_quotes_all = (
        [new_data.to_dict() for new_data in motivational_quotes_all]
        if motivational_quotes_all
        else motivational_quotes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"motivational_quotes_all": motivational_quotes_all},
    }
    return res


async def get_motivational_quotes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MotivationalQuotes)
    query = query.filter(and_(models.MotivationalQuotes.id == id))

    motivational_quotes_one = query.first()

    motivational_quotes_one = (
        (
            motivational_quotes_one.to_dict()
            if hasattr(motivational_quotes_one, "to_dict")
            else vars(motivational_quotes_one)
        )
        if motivational_quotes_one
        else motivational_quotes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"motivational_quotes_one": motivational_quotes_one},
    }
    return res


async def get_user_notification_reads(
    request: Request,
    db: Session,
):

    query = db.query(models.UserNotificationReads)

    user_notification_reads_all = query.all()
    user_notification_reads_all = (
        [new_data.to_dict() for new_data in user_notification_reads_all]
        if user_notification_reads_all
        else user_notification_reads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notification_reads_all": user_notification_reads_all},
    }
    return res


async def get_user_notification_reads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotificationReads)
    query = query.filter(and_(models.UserNotificationReads.id == id))

    user_notification_reads_one = query.first()

    user_notification_reads_one = (
        (
            user_notification_reads_one.to_dict()
            if hasattr(user_notification_reads_one, "to_dict")
            else vars(user_notification_reads_one)
        )
        if user_notification_reads_one
        else user_notification_reads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notification_reads_one": user_notification_reads_one},
    }
    return res


async def post_user_notification_reads(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserNotificationReads,
):
    user_id: Union[int, float] = raw_data.user_id
    broadcast_id: Union[int, float] = raw_data.broadcast_id
    is_read: Union[int, float] = raw_data.is_read
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "user_id": user_id,
        "read_at_dt": read_at_dt,
        "broadcast_id": broadcast_id,
        "created_at_dt": created_at_dt,
    }
    new_user_notification_reads = models.UserNotificationReads(**record_to_be_added)
    db.add(new_user_notification_reads)
    db.commit()
    db.refresh(new_user_notification_reads)
    user_notification_reads_inserted_record = new_user_notification_reads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_reads_inserted_record": user_notification_reads_inserted_record
        },
    }
    return res


async def get_cosmic_guide_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CosmicGuideItems)

    cosmic_guide_items_all = query.all()
    cosmic_guide_items_all = (
        [new_data.to_dict() for new_data in cosmic_guide_items_all]
        if cosmic_guide_items_all
        else cosmic_guide_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cosmic_guide_items_all": cosmic_guide_items_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def get_notification_broadcasts(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationBroadcasts)

    notification_broadcasts_all = query.all()
    notification_broadcasts_all = (
        [new_data.to_dict() for new_data in notification_broadcasts_all]
        if notification_broadcasts_all
        else notification_broadcasts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_broadcasts_all": notification_broadcasts_all},
    }
    return res


async def get_notification_broadcasts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationBroadcasts)
    query = query.filter(and_(models.NotificationBroadcasts.id == id))

    notification_broadcasts_one = query.first()

    notification_broadcasts_one = (
        (
            notification_broadcasts_one.to_dict()
            if hasattr(notification_broadcasts_one, "to_dict")
            else vars(notification_broadcasts_one)
        )
        if notification_broadcasts_one
        else notification_broadcasts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_broadcasts_one": notification_broadcasts_one},
    }
    return res


async def post_notification_broadcasts(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationBroadcasts,
):
    title: str = raw_data.title
    message: str = raw_data.message
    sent_by: Union[int, float] = raw_data.sent_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "message": message,
        "sent_by": sent_by,
        "created_at_dt": created_at_dt,
    }
    new_notification_broadcasts = models.NotificationBroadcasts(**record_to_be_added)
    db.add(new_notification_broadcasts)
    db.commit()
    db.refresh(new_notification_broadcasts)
    notification_broadcasts_inserted_record = new_notification_broadcasts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_broadcasts_inserted_record": notification_broadcasts_inserted_record
        },
    }
    return res


async def put_notification_broadcasts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationBroadcastsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    message: str = raw_data.message
    sent_by: Union[int, float] = raw_data.sent_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NotificationBroadcasts)
    query = query.filter(and_(models.NotificationBroadcasts.id == id))
    notification_broadcasts_edited_record = query.first()

    if notification_broadcasts_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "message": message,
            "sent_by": sent_by,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notification_broadcasts_edited_record, key, value)

        db.commit()

        db.refresh(notification_broadcasts_edited_record)

        notification_broadcasts_edited_record = (
            notification_broadcasts_edited_record.to_dict()
            if hasattr(notification_broadcasts_edited_record, "to_dict")
            else vars(notification_broadcasts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_broadcasts_edited_record": notification_broadcasts_edited_record
        },
    }
    return res


async def delete_notification_broadcasts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationBroadcasts)
    query = query.filter(and_(models.NotificationBroadcasts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_broadcasts_deleted = record_to_delete.to_dict()
    else:
        notification_broadcasts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_broadcasts_deleted": notification_broadcasts_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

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


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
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
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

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


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    username: str = raw_data.username
    gender: str = raw_data.gender
    date_of_birth: str = raw_data.date_of_birth
    mobile_number: str = raw_data.mobile_number
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    theme: str = raw_data.theme
    remember_me: Union[int, float] = raw_data.remember_me
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "theme": theme,
        "gender": gender,
        "user_id": user_id,
        "username": username,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "remember_me": remember_me,
        "created_at_dt": created_at_dt,
        "date_of_birth": date_of_birth,
        "mobile_number": mobile_number,
        "updated_at_dt": updated_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    username: str = raw_data.username
    gender: str = raw_data.gender
    date_of_birth: str = raw_data.date_of_birth
    mobile_number: str = raw_data.mobile_number
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    theme: str = raw_data.theme
    remember_me: Union[int, float] = raw_data.remember_me
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "theme": theme,
            "gender": gender,
            "user_id": user_id,
            "username": username,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "remember_me": remember_me,
            "created_at_dt": created_at_dt,
            "date_of_birth": date_of_birth,
            "mobile_number": mobile_number,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def get_ai_responses(
    request: Request,
    db: Session,
):

    query = db.query(models.AiResponses)

    ai_responses_all = query.all()
    ai_responses_all = (
        [new_data.to_dict() for new_data in ai_responses_all]
        if ai_responses_all
        else ai_responses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_all": ai_responses_all},
    }
    return res


async def get_bmi_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BmiRecords)
    query = query.filter(and_(models.BmiRecords.id == id))

    bmi_records_one = query.first()

    bmi_records_one = (
        (
            bmi_records_one.to_dict()
            if hasattr(bmi_records_one, "to_dict")
            else vars(bmi_records_one)
        )
        if bmi_records_one
        else bmi_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_one": bmi_records_one},
    }
    return res


async def post_bmi_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostBmiRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    age: Union[int, float] = raw_data.age
    gender: str = raw_data.gender
    height_cm: float = raw_data.height_cm
    weight_kg: float = raw_data.weight_kg
    bmi_score: float = raw_data.bmi_score
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "age": age,
        "name": name,
        "gender": gender,
        "user_id": user_id,
        "category": category,
        "bmi_score": bmi_score,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
        "created_at_dt": created_at_dt,
    }
    new_bmi_records = models.BmiRecords(**record_to_be_added)
    db.add(new_bmi_records)
    db.commit()
    db.refresh(new_bmi_records)
    bmi_records_inserted_record = new_bmi_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_inserted_record": bmi_records_inserted_record},
    }
    return res


async def put_bmi_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBmiRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    age: Union[int, float] = raw_data.age
    gender: str = raw_data.gender
    height_cm: float = raw_data.height_cm
    weight_kg: float = raw_data.weight_kg
    bmi_score: float = raw_data.bmi_score
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BmiRecords)
    query = query.filter(and_(models.BmiRecords.id == id))
    bmi_records_edited_record = query.first()

    if bmi_records_edited_record:
        for key, value in {
            "id": id,
            "age": age,
            "name": name,
            "gender": gender,
            "user_id": user_id,
            "category": category,
            "bmi_score": bmi_score,
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(bmi_records_edited_record, key, value)

        db.commit()

        db.refresh(bmi_records_edited_record)

        bmi_records_edited_record = (
            bmi_records_edited_record.to_dict()
            if hasattr(bmi_records_edited_record, "to_dict")
            else vars(bmi_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_edited_record": bmi_records_edited_record},
    }
    return res


async def delete_bmi_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BmiRecords)
    query = query.filter(and_(models.BmiRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bmi_records_deleted = record_to_delete.to_dict()
    else:
        bmi_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_deleted": bmi_records_deleted},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """WidDYu_cU5FBY07EWs9r57_WYcuGtv7AtGNr8_PZ-7A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def put_user_notification_reads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserNotificationReadsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    broadcast_id: Union[int, float] = raw_data.broadcast_id
    is_read: Union[int, float] = raw_data.is_read
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserNotificationReads)
    query = query.filter(and_(models.UserNotificationReads.id == id))
    user_notification_reads_edited_record = query.first()

    if user_notification_reads_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "user_id": user_id,
            "read_at_dt": read_at_dt,
            "broadcast_id": broadcast_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_notification_reads_edited_record, key, value)

        db.commit()

        db.refresh(user_notification_reads_edited_record)

        user_notification_reads_edited_record = (
            user_notification_reads_edited_record.to_dict()
            if hasattr(user_notification_reads_edited_record, "to_dict")
            else vars(user_notification_reads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notification_reads_edited_record": user_notification_reads_edited_record
        },
    }
    return res


async def delete_user_notification_reads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotificationReads)
    query = query.filter(and_(models.UserNotificationReads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_notification_reads_deleted = record_to_delete.to_dict()
    else:
        user_notification_reads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notification_reads_deleted": user_notification_reads_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """WidDYu_cU5FBY07EWs9r57_WYcuGtv7AtGNr8_PZ-7A=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_cosmic_guide_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CosmicGuideItems)
    query = query.filter(and_(models.CosmicGuideItems.id == id))

    cosmic_guide_items_one = query.first()

    cosmic_guide_items_one = (
        (
            cosmic_guide_items_one.to_dict()
            if hasattr(cosmic_guide_items_one, "to_dict")
            else vars(cosmic_guide_items_one)
        )
        if cosmic_guide_items_one
        else cosmic_guide_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cosmic_guide_items_one": cosmic_guide_items_one},
    }
    return res


async def post_cosmic_guide_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCosmicGuideItems,
):
    bmi_category: str = raw_data.bmi_category
    guide_type: str = raw_data.guide_type
    title: str = raw_data.title
    description: str = raw_data.description
    image_url: str = raw_data.image_url
    reps_or_duration: str = raw_data.reps_or_duration
    benefits: str = raw_data.benefits
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "benefits": benefits,
        "image_url": image_url,
        "is_active": is_active,
        "guide_type": guide_type,
        "description": description,
        "bmi_category": bmi_category,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "updated_at_dt": updated_at_dt,
        "reps_or_duration": reps_or_duration,
    }
    new_cosmic_guide_items = models.CosmicGuideItems(**record_to_be_added)
    db.add(new_cosmic_guide_items)
    db.commit()
    db.refresh(new_cosmic_guide_items)
    cosmic_guide_items_inserted_record = new_cosmic_guide_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cosmic_guide_items_inserted_record": cosmic_guide_items_inserted_record
        },
    }
    return res


async def put_cosmic_guide_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCosmicGuideItemsId,
):
    id: str = raw_data.id
    bmi_category: str = raw_data.bmi_category
    guide_type: str = raw_data.guide_type
    title: str = raw_data.title
    description: str = raw_data.description
    image_url: str = raw_data.image_url
    reps_or_duration: str = raw_data.reps_or_duration
    benefits: str = raw_data.benefits
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CosmicGuideItems)
    query = query.filter(and_(models.CosmicGuideItems.id == id))
    cosmic_guide_items_edited_record = query.first()

    if cosmic_guide_items_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "benefits": benefits,
            "image_url": image_url,
            "is_active": is_active,
            "guide_type": guide_type,
            "description": description,
            "bmi_category": bmi_category,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "updated_at_dt": updated_at_dt,
            "reps_or_duration": reps_or_duration,
        }.items():
            setattr(cosmic_guide_items_edited_record, key, value)

        db.commit()

        db.refresh(cosmic_guide_items_edited_record)

        cosmic_guide_items_edited_record = (
            cosmic_guide_items_edited_record.to_dict()
            if hasattr(cosmic_guide_items_edited_record, "to_dict")
            else vars(cosmic_guide_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cosmic_guide_items_edited_record": cosmic_guide_items_edited_record},
    }
    return res


async def delete_cosmic_guide_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CosmicGuideItems)
    query = query.filter(and_(models.CosmicGuideItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cosmic_guide_items_deleted = record_to_delete.to_dict()
    else:
        cosmic_guide_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cosmic_guide_items_deleted": cosmic_guide_items_deleted},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_admin_credentials_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminCredentialsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    admin_id_code: str = raw_data.admin_id_code
    security_key_hash: str = raw_data.security_key_hash
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AdminCredentials)
    query = query.filter(and_(models.AdminCredentials.id == id))
    admin_credentials_edited_record = query.first()

    if admin_credentials_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "admin_id_code": admin_id_code,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "security_key_hash": security_key_hash,
        }.items():
            setattr(admin_credentials_edited_record, key, value)

        db.commit()

        db.refresh(admin_credentials_edited_record)

        admin_credentials_edited_record = (
            admin_credentials_edited_record.to_dict()
            if hasattr(admin_credentials_edited_record, "to_dict")
            else vars(admin_credentials_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_credentials_edited_record": admin_credentials_edited_record},
    }
    return res


async def delete_admin_credentials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminCredentials)
    query = query.filter(and_(models.AdminCredentials.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_credentials_deleted = record_to_delete.to_dict()
    else:
        admin_credentials_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_credentials_deleted": admin_credentials_deleted},
    }
    return res


async def post_motivational_quotes(
    request: Request,
    db: Session,
    raw_data: schemas.PostMotivationalQuotes,
):
    quote_text: str = raw_data.quote_text
    author: str = raw_data.author
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "author": author,
        "is_active": is_active,
        "quote_text": quote_text,
        "created_at_dt": created_at_dt,
    }
    new_motivational_quotes = models.MotivationalQuotes(**record_to_be_added)
    db.add(new_motivational_quotes)
    db.commit()
    db.refresh(new_motivational_quotes)
    motivational_quotes_inserted_record = new_motivational_quotes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "motivational_quotes_inserted_record": motivational_quotes_inserted_record
        },
    }
    return res


async def put_motivational_quotes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMotivationalQuotesId,
):
    id: str = raw_data.id
    quote_text: str = raw_data.quote_text
    author: str = raw_data.author
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MotivationalQuotes)
    query = query.filter(and_(models.MotivationalQuotes.id == id))
    motivational_quotes_edited_record = query.first()

    if motivational_quotes_edited_record:
        for key, value in {
            "id": id,
            "author": author,
            "is_active": is_active,
            "quote_text": quote_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(motivational_quotes_edited_record, key, value)

        db.commit()

        db.refresh(motivational_quotes_edited_record)

        motivational_quotes_edited_record = (
            motivational_quotes_edited_record.to_dict()
            if hasattr(motivational_quotes_edited_record, "to_dict")
            else vars(motivational_quotes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "motivational_quotes_edited_record": motivational_quotes_edited_record
        },
    }
    return res


async def delete_motivational_quotes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MotivationalQuotes)
    query = query.filter(and_(models.MotivationalQuotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        motivational_quotes_deleted = record_to_delete.to_dict()
    else:
        motivational_quotes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"motivational_quotes_deleted": motivational_quotes_deleted},
    }
    return res


async def get_ai_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiResponses)
    query = query.filter(and_(models.AiResponses.id == id))

    ai_responses_one = query.first()

    ai_responses_one = (
        (
            ai_responses_one.to_dict()
            if hasattr(ai_responses_one, "to_dict")
            else vars(ai_responses_one)
        )
        if ai_responses_one
        else ai_responses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_one": ai_responses_one},
    }
    return res


async def post_ai_responses(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiResponses,
):
    keywords: str = raw_data.keywords
    response_text: str = raw_data.response_text
    category: str = raw_data.category
    updated_by: Union[int, float] = raw_data.updated_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "category": category,
        "keywords": keywords,
        "updated_by": updated_by,
        "created_at_dt": created_at_dt,
        "response_text": response_text,
        "updated_at_dt": updated_at_dt,
    }
    new_ai_responses = models.AiResponses(**record_to_be_added)
    db.add(new_ai_responses)
    db.commit()
    db.refresh(new_ai_responses)
    ai_responses_inserted_record = new_ai_responses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_inserted_record": ai_responses_inserted_record},
    }
    return res


async def put_ai_responses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiResponsesId,
):
    id: str = raw_data.id
    keywords: str = raw_data.keywords
    response_text: str = raw_data.response_text
    category: str = raw_data.category
    updated_by: Union[int, float] = raw_data.updated_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AiResponses)
    query = query.filter(and_(models.AiResponses.id == id))
    ai_responses_edited_record = query.first()

    if ai_responses_edited_record:
        for key, value in {
            "id": id,
            "category": category,
            "keywords": keywords,
            "updated_by": updated_by,
            "created_at_dt": created_at_dt,
            "response_text": response_text,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(ai_responses_edited_record, key, value)

        db.commit()

        db.refresh(ai_responses_edited_record)

        ai_responses_edited_record = (
            ai_responses_edited_record.to_dict()
            if hasattr(ai_responses_edited_record, "to_dict")
            else vars(ai_responses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_edited_record": ai_responses_edited_record},
    }
    return res


async def delete_ai_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiResponses)
    query = query.filter(and_(models.AiResponses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_responses_deleted = record_to_delete.to_dict()
    else:
        ai_responses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_deleted": ai_responses_deleted},
    }
    return res
