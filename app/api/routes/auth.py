from fastapi import APIRouter ,HTTPException,Depends,status
from datetime import datetime, timedelta, timezone
from app.api.schema.user_schema import (
    LoginData,
    LoginRequest,
    UserResponse,
    UserPublic,
    Response,
    MessageResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    ChangePasswordRequest,
)

from utils.user_store import find_user_by_email, read_json_file, update_user
from utils.auth import verify_password, get_current_user, create_access_token, ensure_active_org, hash_password
from services.email_service.email_service import send_password_reset_email
import secrets
from utils.rate_limiter import rate_limit

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post(
    "/login",
    response_model=Response[LoginData],
    summary="user login",
    description="Authenticate user and return JWT token",
    dependencies=[Depends(rate_limit("login", 10, 60))],
)
async def login(credentials:LoginRequest):
    user=find_user_by_email(credentials.email)
    if not user :
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials"
        )
    if not verify_password(credentials.password, user['password']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if user['status'] in ['INACTIVE', 'PENDING']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is {user['status'].lower()}. Please contact administrator."
        )

    ensure_active_org(user)
    
    token = create_access_token(user['id'])
    user_public =UserPublic(id=user["id"],name=user['name'],email=user['email'],role=user['role'],organizationId=user.get('organizationId'))


    return Response(success=True,
    data=LoginData(token=token,user=user_public))


@router.get('/me',
            response_model=Response[UserResponse],
            summary="Get current user ",
            description="Return current authenticated user infromation")
async def get_me(current_user: dict = Depends(get_current_user)):
    user_data = UserResponse(**{k: v for k, v in current_user.items() if k != 'password'})
    return Response(success=True, data=user_data)

@router.post(
    "/logout",
    response_model=Response[MessageResponse],
    summary="User logout",
    description="Logout user (stateless JWT, returns success message)"
)
async def logout(current_user: dict = Depends(get_current_user)):
    return Response(
        success=True,
        data=MessageResponse(message='Logged out successfully')
    )


def _find_user_by_reset_token(token: str) -> dict | None:
    users = read_json_file("users.json")
    for user in users:
        if user.get("resetToken") == token:
            return user
    return None

@router.post(
        "/change-password",
        response_model=Response[MessageResponse],
        summary="Change password for authenticated user",
        description="Allow authenticated user to change their password",
        dependencies=[Depends(rate_limit("change_password", 5, 60))],
)
async def change_password(
    payload: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
):
    if not verify_password(payload.currentPassword, current_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    if verify_password(payload.newPassword, current_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password cannot be the same as the old password"
        )
    update_user(current_user["id"], {
        "password": hash_password(payload.newPassword),
        "resetToken": None,
        "resetExpiresAt": None,
    })
    return Response(success=True, data=MessageResponse(message="Password changed successfully"))
@router.post(
    "/forgot-password",
    response_model=Response[MessageResponse],
    summary="Request password reset",
    dependencies=[Depends(rate_limit("forgot_password", 5, 60))],
)
async def forgot_password(payload: ForgotPasswordRequest):
    user = find_user_by_email(payload.email)
    if not user:
        return Response(success=True, data=MessageResponse(message="If the account exists, a reset email was sent."))

    reset_token = secrets.token_urlsafe(32)
    reset_expires = datetime.now(timezone.utc) + timedelta(hours=1)
    update_user(user["id"], {
        "resetToken": reset_token,
        "resetExpiresAt": reset_expires.isoformat(),
    })

    send_password_reset_email(
        to_email=user["email"],
        recipient_name=user.get("name", ""),
        reset_token=reset_token,
    )

    return Response(success=True, data=MessageResponse(message="If the account exists, a reset email was sent."))


@router.post(
    "/reset-password",
    response_model=Response[MessageResponse],
    summary="Reset password with token",
    dependencies=[Depends(rate_limit("reset_password", 5, 60))],
)
async def reset_password(payload: ResetPasswordRequest):
    user = _find_user_by_reset_token(payload.token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reset token not found"
        )

    expires_raw = user.get("resetExpiresAt")
    if not expires_raw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token is invalid"
        )

    try:
        expires_at = datetime.fromisoformat(expires_raw)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token is invalid"
        )

    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token has expired"
        )

    update_user(user["id"], {
        "password": hash_password(payload.newPassword),
        "resetToken": None,
        "resetExpiresAt": None,
    })

    return Response(success=True, data=MessageResponse(message="Password reset successfully"))
