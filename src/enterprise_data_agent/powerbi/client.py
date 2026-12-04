"""Enterprise Power BI REST client.

Separate from SQL modules. Handles Entra token acquisition, workspace /
dataset / report metadata, governed DAX execution and refresh operations.
"""
from __future__ import annotations

import time
from typing import Any

from ..config import PowerBiSettings
from .dax import validate_dax_query

API_BASE = "https://api.powerbi.com/v1.0/myorg"
SCOPE = "https://analysis.windows.net/powerbi/api/.default"


class PowerBiError(RuntimeError):
    pass


class PowerBiClient:
    def __init__(self, settings: PowerBiSettings, timeout_seconds: int = 30) -> None:
        self.settings = settings
        self.timeout_seconds = timeout_seconds
        self._token: str | None = None
        self._token_expires_at = 0.0

    def _require_config(self) -> None:
        missing = [
            name for name, value in {
                "ENTRA_TENANT_ID": self.settings.tenant_id,
                "ENTRA_CLIENT_ID": self.settings.client_id,
                "ENTRA_CLIENT_SECRET": self.settings.client_secret,
            }.items() if not value
        ]
        if missing:
            raise PowerBiError(f"Missing Power BI configuration: {', '.join(missing)}")

    def get_token(self) -> str:
        if self._token and time.time() < self._token_expires_at - 60:
            return self._token
        self._require_config()
        from msal import ConfidentialClientApplication

        app = ConfidentialClientApplication(
            self.settings.client_id,
            client_credential=self.settings.client_secret,
            authority=f"https://login.microsoftonline.com/{self.settings.tenant_id}",
        )
        result = app.acquire_token_for_client([SCOPE])
        if "access_token" not in result:
            raise PowerBiError(result.get("error_description") or "Power BI token request failed")
        self._token = result["access_token"]
        self._token_expires_at = time.time() + int(result.get("expires_in", 3600))
        return self._token

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        import requests

        headers = {"Authorization": f"Bearer {self.get_token()}"}
        response = requests.request(
            method,
            f"{API_BASE}{path}",
            headers=headers,
            timeout=self.timeout_seconds,
            **kwargs,
        )
        if response.status_code >= 400:
            raise PowerBiError(
                f"Power BI API {method} {path} failed ({response.status_code}): {response.text[:500]}"
            )
        if not response.content:
            return {"status_code": response.status_code}
        return response.json()

    def _workspace_id(self, workspace_id: str | None) -> str:
        value = workspace_id or self.settings.workspace_id
        if not value:
            raise PowerBiError("POWERBI_WORKSPACE_ID is not configured")
        return value

    def _dataset_id(self, dataset_id: str | None) -> str:
        value = dataset_id or self.settings.dataset_id
        if not value:
            raise PowerBiError("POWERBI_DATASET_ID is not configured")
        return value

    def list_workspaces(self) -> list[dict[str, Any]]:
        return self._request("GET", "/groups").get("value", [])

    def list_datasets(self, workspace_id: str | None = None) -> list[dict[str, Any]]:
        workspace = self._workspace_id(workspace_id)
        return self._request("GET", f"/groups/{workspace}/datasets").get("value", [])

    def list_reports(self, workspace_id: str | None = None) -> list[dict[str, Any]]:
        workspace = self._workspace_id(workspace_id)
        return self._request("GET", f"/groups/{workspace}/reports").get("value", [])

    def get_dataset(self, workspace_id: str | None = None,
                    dataset_id: str | None = None) -> dict[str, Any]:
        workspace = self._workspace_id(workspace_id)
        dataset = self._dataset_id(dataset_id)
        return self._request("GET", f"/groups/{workspace}/datasets/{dataset}")

    def execute_dax(self, dax: str, dataset_id: str | None = None) -> list[dict[str, Any]]:
        dataset = self._dataset_id(dataset_id)
        body = {
            "queries": [{"query": validate_dax_query(dax)}],
            "serializerSettings": {"includeNulls": True},
        }
        data = self._request("POST", f"/datasets/{dataset}/executeQueries", json=body)
        try:
            return data["results"][0]["tables"][0]["rows"]
        except (KeyError, IndexError, TypeError) as exc:
            raise PowerBiError(f"Unexpected Power BI DAX response: {str(data)[:500]}") from exc

    def refresh_dataset(self, workspace_id: str | None = None,
                        dataset_id: str | None = None) -> dict[str, Any]:
        if not self.settings.allow_refresh:
            raise PermissionError("POWERBI_ALLOW_REFRESH=false; refresh is disabled")
        workspace = self._workspace_id(workspace_id)
        dataset = self._dataset_id(dataset_id)
        result = self._request(
            "POST",
            f"/groups/{workspace}/datasets/{dataset}/refreshes",
            json={"notifyOption": "NoNotification"},
        )
        return {"message": "Refresh requested", "result": result}

    def get_refresh_history(self, workspace_id: str | None = None,
                            dataset_id: str | None = None, top: int = 5) -> list[dict[str, Any]]:
        workspace = self._workspace_id(workspace_id)
        dataset = self._dataset_id(dataset_id)
        safe_top = max(1, min(top, 60))
        return self._request(
            "GET", f"/groups/{workspace}/datasets/{dataset}/refreshes?$top={safe_top}"
        ).get("value", [])

    def get_latest_refresh_status(self) -> dict[str, Any]:
        history = self.get_refresh_history(top=1)
        if not history:
            return {"status": "NoRefreshHistory"}
        latest = history[0]
        return {
            "status": latest.get("status"),
            "start_time": latest.get("startTime"),
            "end_time": latest.get("endTime"),
            "request_id": latest.get("requestId"),
        }
