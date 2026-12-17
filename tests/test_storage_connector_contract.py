"""Contract tests for contracts/storage-connector.schema.json (BYO-Storage)."""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from storage_connector import validate_connector_manifest  # noqa: E402

SCHEMA_PATH = ROOT / "contracts" / "storage-connector.schema.json"
DOC_PATH = ROOT / "core" / "STORAGE_CONNECTORS.md"


class StorageConnectorContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_schema_and_doc_exist(self) -> None:
        self.assertTrue(SCHEMA_PATH.is_file())
        self.assertTrue(DOC_PATH.is_file())
        self.assertEqual(self.schema["properties"]["schema_version"]["const"], "wayslate-storage-connector/v1")
        self.assertEqual(self.schema["$id"], "https://wayslate.invalid/contracts/storage-connector.schema.json")

    def test_git_reference_connector_valid(self) -> None:
        manifest = {
            "schema_version": "wayslate-storage-connector/v1",
            "connector_id": "core-git",
            "backend_type": "git",
            "display_name": "Primary Git Repository",
            "domain": "software",
            "root_locator": "git@example.org:team/project.git",
            "approval_mode": "git_pr",
            "write_policy": "propose_only",
            "freshness_token_kind": "git_commit_sha",
            "capabilities": {
                "versioning": True,
                "atomic_cas": True,
                "offline_cache": True,
                "branch_review": True,
                "binary_attachments": False,
            },
            "auth": {"mode": "ssh_agent"},
        }
        self.assertEqual(validate_connector_manifest(manifest, self.schema), [])

    def test_google_drive_finance_connector_valid(self) -> None:
        manifest = {
            "schema_version": "wayslate-storage-connector/v1",
            "connector_id": "finance-gdrive",
            "backend_type": "google_drive",
            "display_name": "Personal Finance (Google Drive)",
            "domain": "finance",
            "root_locator": "gdrive://folder/personal-finance-root",
            "local_cache_dir": "~/.wayslate/.wayslate-state/cache/finance-gdrive",
            "connector_driver": "mcp:google-drive",
            "approval_mode": "proposal_folder",
            "write_policy": "propose_only",
            "freshness_token_kind": "drive_revision_id",
            "capabilities": {
                "versioning": True,
                "atomic_cas": False,
                "offline_cache": True,
                "branch_review": False,
                "binary_attachments": True,
                "change_feed": True,
            },
            "auth": {
                "mode": "oauth_external_connector",
                "credential_ref": "keyring:wayslate/finance-gdrive",
            },
            "mounts": [
                {"surface": "bootstrap", "path": "AI_BOOTSTRAP.md"},
                {"surface": "context_state", "path": "CONTEXT.md"},
                {"surface": "skills", "path": "Skills/"},
                {"surface": "data_artifacts", "path": "ledgers/", "read_only": True},
                {"surface": "proposals", "path": "proposals/"},
            ],
        }
        self.assertEqual(validate_connector_manifest(manifest, self.schema), [])

    def test_local_fs_connector_valid(self) -> None:
        manifest = {
            "schema_version": "wayslate-storage-connector/v1",
            "connector_id": "studio-local",
            "backend_type": "local_fs",
            "domain": "architecture",
            "root_locator": "~/Documents/studio-context",
            "approval_mode": "human_diff_review",
            "freshness_token_kind": "mtime_and_sha256",
            "capabilities": {
                "versioning": False,
                "atomic_cas": False,
                "offline_cache": True,
                "branch_review": False,
                "binary_attachments": True,
            },
            "auth": {"mode": "none"},
        }
        self.assertEqual(validate_connector_manifest(manifest, self.schema), [])

    def test_notion_wiki_connector_with_provider_bindings_valid(self) -> None:
        manifest = {
            "schema_version": "wayslate-storage-connector/v1",
            "connector_id": "handbook-notion",
            "backend_type": "notion",
            "display_name": "Team Handbook (Notion)",
            "domain": "operations",
            "root_locator": "notion://page/handbook-root-id",
            "connector_driver": "mcp:notion",
            "provider_bindings": {
                "opencode": "mcp:notion",
                "copilot": "mcp:notion",
                "generic_mcp": "https://mcp.notion.com/mcp",
            },
            "approval_mode": "draft_page_status",
            "write_policy": "propose_only",
            "freshness_token_kind": "wiki_page_version",
            "capabilities": {
                "versioning": True,
                "atomic_cas": False,
                "offline_cache": False,
                "branch_review": False,
                "binary_attachments": True,
            },
            "auth": {"mode": "oauth_external_connector", "credential_ref": "mcp:notion-oauth"},
        }
        self.assertEqual(validate_connector_manifest(manifest, self.schema), [])

    def test_inline_secret_and_invalid_nested_fields_rejected(self) -> None:
        manifest = {
            "schema_version": "wayslate-storage-connector/v1",
            "connector_id": "bad-drive",
            "backend_type": "google_drive",
            "root_locator": "gdrive://folder/finance",
            "approval_mode": "proposal_folder",
            "capabilities": {
                "versioning": True,
                "atomic_cas": False,
                "offline_cache": False,
                "branch_review": False,
                "binary_attachments": True,
                "unknown_cap": True,
            },
            "auth": {
                "mode": "oauth_external_connector",
                "credential_ref": "ya29.a0AfH6SMBxFakeLeakToken1234567890",
            },
            "mounts": [{"surface": "invalid_surface", "path": "x"}],
        }
        errors = validate_connector_manifest(manifest, self.schema)
        self.assertTrue(any("inline secret" in e for e in errors))
        self.assertTrue(any("credential_ref format" in e for e in errors))
        self.assertTrue(any("unexpected capability keys" in e for e in errors))
        self.assertTrue(any("invalid surface" in e for e in errors))

    def test_example_personal_gdrive_connector_valid(self) -> None:
        example = ROOT / "examples" / "personal-gdrive" / "storage-connector.json"
        self.assertTrue(example.is_file())
        manifest = json.loads(example.read_text(encoding="utf-8"))
        self.assertEqual(validate_connector_manifest(manifest, self.schema), [])


if __name__ == "__main__":
    unittest.main()
