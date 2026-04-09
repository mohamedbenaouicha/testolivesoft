from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Generic, TypeVar
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    OWNER = "OWNER"
    MEMBER = "MEMBER"


class UserStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    PENDING = "PENDING"


class OrgStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


# Request Models
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class ActivateAccountRequest(BaseModel):
    token: str = Field(..., min_length=10)
    newPassword: str = Field(..., min_length=8)


class ResendInviteRequest(BaseModel):
    email: EmailStr


class ResendInviteTokenRequest(BaseModel):
    token: str = Field(..., min_length=10)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    newPassword: str = Field(..., min_length=8)


class ChangePasswordRequest(BaseModel):
    currentPassword: str = Field(..., min_length=1)
    newPassword: str = Field(..., min_length=8)


class CreateMemberRequest(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    role: UserRole = Field(..., description="Must be OWNER or MEMBER")
    organizationId: Optional[str] = Field(
        default=None,
        description="Required for ADMIN when creating an OWNER. Ignored for OWNER."
    )


class CreateOwnerRequest(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    organizationId: str = Field(..., min_length=1)


class CreateUserRequest(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr


class UpdateMemberRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[UserStatus] = None


class CreateOrganizationRequest(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    status: Optional[OrgStatus] = None


class UpdateOrganizationRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[OrgStatus] = None


# Response Models
class UserBase(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole
    organizationId: Optional[str] = None
    status: UserStatus
    createdAt: str
    updatedAt: str


class UserResponse(UserBase):
    inviteToken: Optional[str] = None
    inviteExpiresAt: Optional[str] = None


class UserPublic(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole
    organizationId: Optional[str] = None


class LoginData(BaseModel):
    token: str
    user: UserPublic


class OrganizationResponse(BaseModel):
    id: str
    name: str
    email: str
    status: OrgStatus
    createdAt: str
    updatedAt: str

class UserSafeResponse(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole
    organization: Optional[dict] = None
    status: UserStatus
    createdAt: str
    updatedAt: str
# Generic Response Wrapper
T = TypeVar('T')

class Response(BaseModel, Generic[T]):
    success: bool = True
    data: T


class MessageResponse(BaseModel):
    message: str
