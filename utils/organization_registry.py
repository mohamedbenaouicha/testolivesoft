import json
import os
import threading
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
import uuid


class OrganizationRegistryRepository:
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        if not self.file_path.exists():
            self._write({"organizations": []})

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    @staticmethod
    def _normalize_status(value: str | None) -> str | None:
        if value is None:
            return None
        if hasattr(value, "value"):
            value = value.value
        status = str(value).strip().upper()
        if status not in {"ACTIVE", "INACTIVE"}:
            raise ValueError("Status must be ACTIVE or INACTIVE.")
        return status

    @staticmethod
    def _apply_status_default(org: Dict[str, Any]) -> Dict[str, Any]:
        if "status" not in org or not org.get("status"):
            org = dict(org)
            org["status"] = "ACTIVE"
        return org

    def _read(self) -> Dict[str, Any]:
        if not self.file_path.exists():
            return {"organizations": []}

        with open(self.file_path, "r", encoding="utf-8-sig") as f:
            payload = json.load(f)
        if not isinstance(payload, dict) or not isinstance(payload.get("organizations"), list):
            return {"organizations": []}
        return payload

    def _write(self, payload: Dict[str, Any]) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def create_organization(self, *,
        name: str,
        email: str,
        status: str | None = None,
        # Add other fields as needed
    ) -> Dict[str, Any]:
        with self._lock:
            payload = self._read()
            for org in payload["organizations"]:
                if org["name"] == name:
                    raise ValueError(f"Organization '{name}' already exists.")
            now = self._now_iso()
            normalized_status = self._normalize_status(status) or "ACTIVE"
            org = {
                "id": str(uuid.uuid4()),
                "name": name,
                "email": email,
                "status": normalized_status,
                "created_at": now,
                "updated_at": now,
            }
            payload["organizations"].append(org)
            self._write(payload)
            return self._apply_status_default(org)

    def list_organizations(self, skip: int = 0, limit: int | None = None) -> dict[str, Any]:
        payload = self._read()
        all_orgs = sorted(
            [self._apply_status_default(o) for o in payload["organizations"]],
            key=lambda o: o.get("created_at", ""),
            reverse=True
        )
        total_items = len(all_orgs)
        if limit is not None and limit > 0:
            items = all_orgs[skip:skip + limit]
            total_pages = math.ceil(total_items / limit)
        else:
            items = all_orgs[skip:]
            total_pages = 1
        return {"total_items": total_items, "total_pages": total_pages, "items": items}

    def get_organization(self, org_id: str) -> dict[str, Any] | None:
        with self._lock:
            payload = self._read()
            for org in payload["organizations"]:
                if org["id"] == org_id:
                    return self._apply_status_default(org)
        return None

    def update_organization(self, org_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        with self._lock:
            payload = self._read()
            for i, org in enumerate(payload["organizations"]):
                if org["id"] != org_id:
                    continue
                new_name = updates.get("name")
                if new_name and new_name != org["name"]:
                    for other in payload["organizations"]:
                        if other["id"] != org_id and other["name"] == new_name:
                            raise ValueError(f"Organization '{new_name}' already exists.")
                if "status" in updates:
                    updates["status"] = self._normalize_status(updates["status"])
                merged = {**org, **updates, "updated_at": self._now_iso()}
                payload["organizations"][i] = merged
                self._write(payload)
                return self._apply_status_default(merged)
        return None

    def delete_organization(self, org_id: str) -> bool:
        with self._lock:
            payload = self._read()
            previous = len(payload["organizations"])
            payload["organizations"] = [o for o in payload["organizations"] if o.get("id") != org_id]
            if len(payload["organizations"]) == previous:
                return False
            self._write(payload)
            return True


def get_org_registry() -> OrganizationRegistryRepository:
    repo_root = Path(__file__).resolve().parents[1]
    default_path = repo_root / "data" / "organization_registry.json"
    registry_path = os.getenv("ORGANIZATION_REGISTRY_PATH", str(default_path))
    return OrganizationRegistryRepository(file_path=registry_path)
