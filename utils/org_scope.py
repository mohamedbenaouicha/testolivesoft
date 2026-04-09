from fastapi import HTTPException, status

from services.transcription_service.services.manager_service import get_source_transcription_manager


def is_admin(user: dict) -> bool:
    return user.get("role") == "ADMIN"


def resolve_org_id(user: dict, requested_org_id: str | None) -> str | None:
    """Resolve organization id for the current user."""
    if is_admin(user):
        return requested_org_id
    org_id = user.get("organizationId")
    if not org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not linked to an organization.",
        )
    if requested_org_id and requested_org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization mismatch.",
        )
    return org_id


def get_source_or_403(user: dict, source_id: str) -> dict:
    """Return source if user can access it, else raise 403/404."""
    manager = get_source_transcription_manager()
    source = manager.registry.get_source(source_id)
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found.",
        )
    if is_admin(user):
        return source
    org_id = user.get("organizationId")
    if not org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not linked to an organization.",
        )
    if source.get("organization_id") != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Source not in your organization.",
        )
    return source


def resolve_source_ids(user: dict, requested_ids: list[str] | None) -> list[str] | None:
    """Restrict source list to org scope for non-admin users."""
    if is_admin(user):
        return requested_ids
    org_id = user.get("organizationId")
    if not org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not linked to an organization.",
        )
    manager = get_source_transcription_manager()
    all_sources = manager.registry.list_sources(skip=0, limit=None).get("items", [])
    allowed = {s.get("id") for s in all_sources if s.get("organization_id") == org_id}
    if requested_ids is None:
        return [sid for sid in allowed if sid]
    return [sid for sid in requested_ids if sid in allowed]
