from fastapi import APIRouter, HTTPException, Depends, status, Query
from fastapi.responses import JSONResponse
from typing import Optional, List
from datetime import datetime, timedelta, timezone
import uuid
import math

from app.api.schema.user_schema import (
    ActivateAccountRequest,
    CreateOwnerRequest,
    CreateUserRequest,
    ResendInviteRequest,
    ResendInviteTokenRequest,
    UpdateMemberRequest,
    UserResponse,
    UserStatus,
    Response,
    MessageResponse,
    UserSafeResponse,
)
from utils.user_store import (
    read_json_file,
    find_user_by_email,
    find_user_by_id,
    create_user,
    update_user,
    write_json_file,
)
from utils.organization_registry import get_org_registry
import os
from utils.auth import require_admin, require_owner, get_current_user, hash_password
from utils.rate_limiter import rate_limit
import secrets
from services.email_service.email_service import send_account_credentials_email

router = APIRouter(prefix="/accounts", tags=["accounts"])


def _get_org_brief_by_id(org_id: Optional[str]) -> Optional[dict]:
    if not org_id:
        return None
    org = get_org_registry().get_organization(org_id)
    if not org:
        return None
    return {
        "id": org.get("id"),
        "name": org.get("name"),
    }


def _get_org_brief_map() -> dict:
    orgs = get_org_registry().list_organizations(skip=0, limit=None)["items"]
    return {o.get("id"): {"id": o.get("id"), "name": o.get("name")} for o in orgs}


def _serialize_user(user: dict, organization: Optional[dict] = None) -> UserSafeResponse:
    safe = {
        k: v for k, v in user.items()
        if k not in {"password", "inviteToken", "inviteExpiresAt", "resetToken", "resetExpiresAt"}
    }
    if organization is None:
        organization = _get_org_brief_by_id(user.get("organizationId"))
    safe["organization"] = organization
    return UserSafeResponse(**safe)


def _generate_invite() -> tuple[str, datetime, str]:
    invite_token = secrets.token_urlsafe(32)
    invite_expires = datetime.now(timezone.utc) + timedelta(hours=48)
    temp_password = str(uuid.uuid4())
    return invite_token, invite_expires, temp_password


def _get_active_org(org_id: str) -> dict:
    org = get_org_registry().get_organization(org_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    if org.get("status") == "INACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization is inactive"
        )
    return org


def _delete_user(user_id: str) -> None:
    users = read_json_file("users.json")
    users = [u for u in users if u.get("id") != user_id]
    write_json_file("users.json", users)


def _find_user_by_invite_token(token: str) -> Optional[dict]:
    users = read_json_file("users.json")
    for user in users:
        if user.get("inviteToken") == token:
            return user
    return None


def _send_invite_email(
    *,
    to_email: str,
    recipient_name: str,
    invite_token: str,
    role: str,
    organization_name: Optional[str],
) -> None:
    try:
        send_account_credentials_email(
            to_email=to_email,
            recipient_name=recipient_name,
            invite_token=invite_token,
            role=role,
            organization_name=organization_name,
        )
    except Exception as exc:
        debug = str(os.getenv("SMTP_DEBUG", "false")).lower() == "true"
        if debug:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to send invite email: {exc}"
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send invite email"
        ) from exc


def _apply_updates_with_email_reset(
    *,
    user: dict,
    updates: dict,
    role_label: str,
    organization_name: Optional[str],
) -> dict:
    email_changed = "email" in updates and updates["email"] != user.get("email")
    if not email_changed:
        updated_user = update_user(user["id"], updates)
        return updated_user

    invite_token, invite_expires, temp_password = _generate_invite()
    updates["password"] = hash_password(temp_password)
    updates["inviteToken"] = invite_token
    updates["inviteExpiresAt"] = invite_expires.isoformat()
    updates["status"] = "PENDING"

    updated_user = update_user(user["id"], updates)
    try:
        _send_invite_email(
            to_email=updates["email"],
            recipient_name=updates.get("name") or user.get("name", ""),
            invite_token=invite_token,
            role=role_label,
            organization_name=organization_name,
        )
    except HTTPException:
        update_user(user["id"], {
            "email": user.get("email"),
            "password": user.get("password"),
            "inviteToken": user.get("inviteToken"),
            "inviteExpiresAt": user.get("inviteExpiresAt"),
            "status": user.get("status"),
        })
        raise
    return updated_user


# -----------------------
# Public -> Activate flow
# -----------------------

@router.post(
    "/activate",
    response_model=Response[MessageResponse],
    summary="Activate account with token",
    dependencies=[Depends(rate_limit("activate", 10, 60))],
)
async def activate_account(payload: ActivateAccountRequest):
    user = _find_user_by_invite_token(payload.token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invite token not found"
        )

    if user.get("status") != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is not pending"
        )

    expires_raw = user.get("inviteExpiresAt")
    if not expires_raw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite token is invalid"
        )

    try:
        expires_at = datetime.fromisoformat(expires_raw)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite token is invalid"
        )

    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite token has expired"
        )

    update_user(user["id"], {
        "password": hash_password(payload.newPassword),
        "status": "ACTIVE",
        "inviteToken": None,
        "inviteExpiresAt": None,
    })

    return Response(
        success=True,
        data=MessageResponse(message="Password updated successfully")
    )


@router.post(
    "/resend-invite",
    response_model=Response[MessageResponse],
    summary="Resend invite email",
    dependencies=[Depends(rate_limit("resend_invite", 5, 300))],
)
async def resend_invite(
    payload: ResendInviteRequest,
    current_user: dict = Depends(get_current_user),
):
    user = find_user_by_email(payload.email)
    if not user:
        return Response(success=True, data=MessageResponse(message="If the account exists, a new invite was sent."))

    if user.get("status") != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is not pending"
        )

    if current_user["role"] == "ADMIN":
        if user.get("role") != "OWNER":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admins can only resend invites to OWNER accounts"
            )
    elif current_user["role"] == "OWNER":
        if user.get("role") != "MEMBER":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Owners can only resend invites to MEMBER accounts"
            )
        if user.get("organizationId") != current_user.get("organizationId"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot resend invite for different organization"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )

    invite_token = str(uuid.uuid4())
    invite_expires = datetime.now(timezone.utc) + timedelta(hours=48)
    update_user(user["id"], {
        "inviteToken": invite_token,
        "inviteExpiresAt": invite_expires.isoformat(),
    })

    org_name = None
    if user.get("organizationId"):
        try:
            org_name = _get_active_org(user["organizationId"]).get("name")
        except HTTPException:
            org_name = None

    _send_invite_email(
        to_email=user["email"],
        recipient_name=user.get("name", ""),
        invite_token=invite_token,
        role=user.get("role", "MEMBER"),
        organization_name=org_name,
    )

    return Response(success=True, data=MessageResponse(message="If the account exists, a new invite was sent."))


@router.post(
    "/resend-invite-link",
    response_model=Response[MessageResponse],
    summary="Resend invite email (public link)",
    dependencies=[Depends(rate_limit("resend_invite_link", 5, 300))],
)
async def resend_invite_link(payload: ResendInviteTokenRequest):
    user = _find_user_by_invite_token(payload.token)
    if not user:
        return Response(success=True, data=MessageResponse(message="If the invite exists, a new invite was sent."))

    if user.get("status") != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is not pending"
        )

    expires_raw = user.get("inviteExpiresAt")
    if not expires_raw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite token is invalid"
        )

    try:
        expires_at = datetime.fromisoformat(expires_raw)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite token is invalid"
        )

    if expires_at >= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite link is still valid. Check your email."
        )

    invite_token = str(uuid.uuid4())
    invite_expires = datetime.now(timezone.utc) + timedelta(hours=48)
    update_user(user["id"], {
        "inviteToken": invite_token,
        "inviteExpiresAt": invite_expires.isoformat(),
    })

    org_name = None
    if user.get("organizationId"):
        try:
            org_name = _get_active_org(user["organizationId"]).get("name")
        except HTTPException:
            org_name = None

    _send_invite_email(
        to_email=user.get("email", ""),
        recipient_name=user.get("name", ""),
        invite_token=invite_token,
        role=user.get("role", "MEMBER"),
        organization_name=org_name,
    )

    return Response(success=True, data=MessageResponse(message="A new invite was sent to your email."))


# -------------------
# Admin -> Owners CRUD
# -------------------

@router.get(
    "/owners",
    response_model=None,
    summary="List owners (admin only)",
    description="Admin only. Returns OWNER users, optionally filtered by organization."
)
async def list_owners(
    page: int = 1,
    limit: int = 10,
    current_user: dict = Depends(require_admin),
):
    if page < 1:
        page = 1
    if limit < 1:
        limit = 1
    users = read_json_file("users.json")
    owners = [u for u in users if u.get("role") == "OWNER"]
    org_map = _get_org_brief_map()

    total_items = len(owners)
    total_pages = math.ceil(total_items / limit) if limit > 0 else 1
    skip = (page - 1) * limit
    paged = owners[skip:skip + limit]
    items = [_serialize_user(u, org_map.get(u.get("organizationId"))).model_dump() for u in paged]

    return JSONResponse(content={
        "total_items": total_items,
        "total_pages": total_pages,
        "page": page,
        "limit": limit,
        "items": items,
    })


@router.post(
    "/owners",
    response_model=Response[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create owner (admin only)",
    description="Admin creates an OWNER and assigns them to an organization."
)
async def create_owner(
    owner_data: CreateOwnerRequest,
    current_user: dict = Depends(require_admin),
):
    if find_user_by_email(owner_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )

    org = _get_active_org(owner_data.organizationId)
    invite_token, invite_expires, temp_password = _generate_invite()

    new_user = {
        "id": str(uuid.uuid4()),
        "name": owner_data.name,
        "email": owner_data.email,
        "password": hash_password(temp_password),
        "role": "OWNER",
        "organizationId": owner_data.organizationId,
        "status": "PENDING",
        "inviteToken": invite_token,
        "inviteExpiresAt": invite_expires.isoformat(),
    }

    created_user = create_user(new_user)
    try:
        _send_invite_email(
            to_email=owner_data.email,
            recipient_name=owner_data.name,
            invite_token=invite_token,
            role="OWNER",
            organization_name=org.get("name"),
        )
    except HTTPException:
        _delete_user(created_user["id"])
        raise

    org_brief = {"id": org.get("id"), "name": org.get("name")}
    return Response(success=True, data=_serialize_user(created_user, org_brief))


@router.get(
    "/owners/{owner_id}",
    response_model=Response[UserSafeResponse],
    summary="Get owner by ID (admin only)"
)
async def get_owner(
    owner_id: str,
    current_user: dict = Depends(require_admin),
):
    user = find_user_by_id(owner_id)
    if not user or user.get("role") != "OWNER":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found"
        )
    org_brief = _get_org_brief_by_id(user.get("organizationId"))
    return Response(success=True, data=_serialize_user(user, org_brief))


@router.put(
    "/owners/{owner_id}",
    response_model=Response[UserSafeResponse],
    summary="Update owner (admin only)"
)
async def update_owner(
    owner_id: str,
    owner_data: UpdateMemberRequest,
    current_user: dict = Depends(require_admin),
):
    user = find_user_by_id(owner_id)
    if not user or user.get("role") != "OWNER":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found"
        )

    updates: dict = {}

    if owner_data.name is not None:
        updates["name"] = owner_data.name

    if owner_data.email is not None:
        existing = find_user_by_email(owner_data.email)
        if existing and existing["id"] != owner_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
        updates["email"] = owner_data.email

    if owner_data.status is not None:
        updates["status"] = owner_data.status.value

    org = None
    if user.get("organizationId"):
        org = _get_active_org(user["organizationId"])

    updated_user = _apply_updates_with_email_reset(
        user=user,
        updates=updates,
        role_label="OWNER",
        organization_name=(org or {}).get("name"),
    )
    org_brief = _get_org_brief_by_id(updated_user.get("organizationId"))
    return Response(success=True, data=_serialize_user(updated_user, org_brief))


@router.delete(
    "/owners/{owner_id}",
    response_model=Response[MessageResponse],
    summary="Delete owner (admin only)"
)
async def delete_owner(
    owner_id: str,
    current_user: dict = Depends(require_admin),
):
    user = find_user_by_id(owner_id)
    if not user or user.get("role") != "OWNER":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found"
        )

    _delete_user(owner_id)
    return Response(
        success=True,
        data=MessageResponse(message="Owner deleted successfully"),
    )


# --------------------
# Owner -> Members CRUD
# --------------------

@router.get(
    "/members",
    response_model=None,
    summary="List members (owner only)",
    description="Owner only. Returns MEMBER users in the owner's organization."
)
async def list_members(
    page: int = 1,
    limit: int = 10,
    current_user: dict = Depends(require_owner),
):
    if page < 1:
        page = 1
    if limit < 1:
        limit = 1
    users = read_json_file("users.json")
    members = [
        u for u in users
        if u.get("role") == "MEMBER"
        and u.get("organizationId") == current_user.get("organizationId")
    ]
    org_map = _get_org_brief_map()

    total_items = len(members)
    total_pages = math.ceil(total_items / limit) if limit > 0 else 1
    skip = (page - 1) * limit
    paged = members[skip:skip + limit]
    items = [_serialize_user(u, org_map.get(u.get("organizationId"))).model_dump() for u in paged]

    return JSONResponse(content={
        "total_items": total_items,
        "total_pages": total_pages,
        "page": page,
        "limit": limit,
        "items": items,
    })


@router.post(
    "/members",
    response_model=Response[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create member (owner only)",
    description="Owner creates a MEMBER inside their organization."
)
async def create_member(
    member_data: CreateUserRequest,
    current_user: dict = Depends(require_owner),
):
    if find_user_by_email(member_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )

    org = _get_active_org(current_user.get("organizationId"))
    invite_token, invite_expires, temp_password = _generate_invite()

    new_user = {
        "id": str(uuid.uuid4()),
        "name": member_data.name,
        "email": member_data.email,
        "password": hash_password(temp_password),
        "role": "MEMBER",
        "organizationId": current_user.get("organizationId"),
        "status": "PENDING",
        "inviteToken": invite_token,
        "inviteExpiresAt": invite_expires.isoformat(),
    }

    created_user = create_user(new_user)
    try:
        _send_invite_email(
            to_email=member_data.email,
            recipient_name=member_data.name,
            invite_token=invite_token,
            role="MEMBER",
            organization_name=org.get("name"),
        )
    except HTTPException:
        _delete_user(created_user["id"])
        raise

    org_brief = {"id": org.get("id"), "name": org.get("name")}
    return Response(success=True, data=_serialize_user(created_user, org_brief))


@router.get(
    "/members/{member_id}",
    response_model=Response[UserSafeResponse],
    summary="Get member by ID (owner only)",
)
async def get_member(
    member_id: str,
    current_user: dict = Depends(require_owner),
):
    user = find_user_by_id(member_id)
    if (
        not user
        or user.get("role") != "MEMBER"
        or user.get("organizationId") != current_user.get("organizationId")
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    org_brief = _get_org_brief_by_id(user.get("organizationId"))
    return Response(success=True, data=_serialize_user(user, org_brief))


@router.put(
    "/members/{member_id}",
    response_model=Response[UserSafeResponse],
    summary="Update member (owner only)",
)
async def update_member(
    member_id: str,
    member_data: UpdateMemberRequest,
    current_user: dict = Depends(require_owner),
):
    user = find_user_by_id(member_id)
    if (
        not user
        or user.get("role") != "MEMBER"
        or user.get("organizationId") != current_user.get("organizationId")
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    updates: dict = {}

    if member_data.name is not None:
        updates["name"] = member_data.name

    if member_data.email is not None:
        existing = find_user_by_email(member_data.email)
        if existing and existing["id"] != member_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
        updates["email"] = member_data.email

    if member_data.status is not None:
        updates["status"] = member_data.status.value

    org = _get_active_org(current_user.get("organizationId"))
    updated_user = _apply_updates_with_email_reset(
        user=user,
        updates=updates,
        role_label="MEMBER",
        organization_name=org.get("name"),
    )
    org_brief = _get_org_brief_by_id(updated_user.get("organizationId"))
    return Response(success=True, data=_serialize_user(updated_user, org_brief))


@router.delete(
    "/members/{member_id}",
    response_model=Response[MessageResponse],
    summary="Delete member (owner only)",
)
async def delete_member(
    member_id: str,
    current_user: dict = Depends(require_owner),
):
    user = find_user_by_id(member_id)
    if (
        not user
        or user.get("role") != "MEMBER"
        or user.get("organizationId") != current_user.get("organizationId")
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    _delete_user(member_id)
    return Response(
        success=True,
        data=MessageResponse(message="Member deleted successfully"),
    )
