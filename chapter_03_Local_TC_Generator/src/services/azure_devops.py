"""Azure DevOps REST API integration: fetch and format work items."""

from __future__ import annotations

import base64
from typing import Optional

import requests

from utils.config import Config

API_VERSION = "7.1-preview.3"

MISSING = "Information not available in the Azure DevOps ticket."


class AzureAuthError(Exception):
    pass


class WorkItemNotFoundError(Exception):
    pass


class AzureApiError(Exception):
    pass


class AzureNetworkError(Exception):
    pass


def _auth_header(cfg: Config) -> dict:
    token = base64.b64encode(f"{cfg.azdo_email}:{cfg.azdo_pat}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


def _project_name(cfg: Config) -> str:
    """Return just the project name, tolerating a full URL in AZDO_PROJECT."""
    project = (cfg.azdo_project or "").strip()
    if project.startswith(("http://", "https://")):
        project = project.rstrip("/").split("/")[-1]
    return project


def _base_url(cfg: Config) -> str:
    """Return the org-scoped Azure DevOps base URL.

    Handles both layouts:
    - https://dev.azure.com + AZDO_ORG -> https://dev.azure.com/<org>
    - https://<org>.visualstudio.com  (org already in the URL)
    """
    url = cfg.azdo_url.rstrip("/")
    org = (cfg.azdo_org or "").strip()
    if "dev.azure.com" in url and org and org != "ENV_PLACEHOLDER":
        return f"{url}/{org}"
    return url


def fetch_work_item(work_item_id: str, cfg: Config) -> dict:
    """Fetch a work item and return its fields plus metadata."""
    project = _project_name(cfg)
    url = (
        f"{_base_url(cfg)}/{project}/_apis/wit/workitems/"
        f"{work_item_id}?api-version={API_VERSION}&$expand=all"
    )
    try:
        resp = requests.get(url, headers=_auth_header(cfg), timeout=30)
    except requests.exceptions.RequestException as exc:
        raise AzureNetworkError(f"Could not reach Azure DevOps: {exc.__class__.__name__}.") from exc

    if resp.status_code == 401:
        raise AzureAuthError("Azure DevOps authentication failed. Check your email/PAT in Settings.")
    if resp.status_code == 404:
        raise WorkItemNotFoundError(f"Ticket {work_item_id} not found in {project}.")
    if resp.status_code != 200:
        raise AzureApiError(f"Azure DevOps returned an unexpected status ({resp.status_code}).")

    try:
        data = resp.json()
    except ValueError as exc:
        raise AzureApiError("Azure DevOps returned an unreadable response.") from exc

    return {"id": work_item_id, "url": data.get("url", ""), "fields": data.get("fields", {})}


def _field(fields: dict, name: str) -> Optional[str]:
    value = fields.get(name)
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def format_ticket_for_prompt(work_item: dict) -> str:
    """Convert a work item to a clean text summary for the LLM prompt."""
    fields = work_item.get("fields", {})
    lines = [
        f"Work item ID: {work_item.get('id', '')}",
        f"Title: {_field(fields, 'System.Title') or MISSING}",
        f"Type: {_field(fields, 'System.WorkItemType') or MISSING}",
        f"State: {_field(fields, 'System.State') or MISSING}",
        f"Priority: {_field(fields, 'Microsoft.VSTS.Common.Priority') or MISSING}",
        f"Severity: {_field(fields, 'Microsoft.VSTS.Common.Severity') or MISSING}",
        f"Assigned To: {_field(fields, 'System.AssignedTo') or MISSING}",
        f"Area Path: {_field(fields, 'System.AreaPath') or MISSING}",
        f"Iteration Path: {_field(fields, 'System.IterationPath') or MISSING}",
        f"Tags: {_field(fields, 'System.Tags') or MISSING}",
    ]

    description = _field(fields, "System.Description")
    lines.append(f"Description: {description or MISSING}")

    acceptance = _field(fields, "Microsoft.VSTS.Common.AcceptanceCriteria")
    lines.append(f"Acceptance Criteria: {acceptance or MISSING}")

    repro = _field(fields, "Microsoft.VSTS.TCM.ReproSteps")
    lines.append(f"Repro Steps: {repro or MISSING}")

    known = {
        "System.Title", "System.Description", "System.WorkItemType", "System.State",
        "System.AssignedTo", "System.AreaPath", "System.IterationPath", "System.Tags",
        "Microsoft.VSTS.Common.Priority", "Microsoft.VSTS.Common.Severity",
        "Microsoft.VSTS.Common.AcceptanceCriteria", "Microsoft.VSTS.TCM.ReproSteps",
    }
    for key in sorted(fields.keys()):
        if key in known:
            continue
        value = _field(fields, key)
        if value:
            lines.append(f"{key}: {value}")

    return "\n".join(lines)


def _project_api_url(cfg: Config) -> str:
    return f"{_base_url(cfg)}/_apis/projects/{_project_name(cfg)}?api-version=7.1"


def fetch_project_info(cfg: Config) -> dict:
    """Fetch basic project info to verify Azure DevOps connectivity."""
    try:
        resp = requests.get(_project_api_url(cfg), headers=_auth_header(cfg), timeout=15)
    except requests.exceptions.RequestException as exc:
        raise AzureNetworkError(f"Could not reach Azure DevOps: {exc.__class__.__name__}.") from exc

    if resp.status_code == 401:
        raise AzureAuthError("Azure DevOps authentication failed. Check your email/PAT in Settings.")
    if resp.status_code == 404:
        raise AzureApiError(f"Project '{cfg.azdo_project}' was not found in organization '{cfg.azdo_org}'.")
    if resp.status_code != 200:
        raise AzureApiError(f"Azure DevOps returned an unexpected status ({resp.status_code}).")

    try:
        return resp.json()
    except ValueError as exc:
        raise AzureApiError("Azure DevOps returned an unreadable response.") from exc
