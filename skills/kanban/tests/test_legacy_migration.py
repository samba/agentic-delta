#!/usr/bin/env python3
"""Regression coverage for transactional legacy Kanban migration."""

from __future__ import annotations

import contextlib
import hashlib
import io
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
import kanban  # noqa: E402


class LegacyMigrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.db = self.root / "kanban.db"
        self.create_legacy_database()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def create_legacy_database(self) -> None:
        conn = sqlite3.connect(self.db)
        try:
            conn.executescript(
                """
                CREATE TABLE intents (
                    id TEXT PRIMARY KEY, kind TEXT, summary TEXT, state TEXT,
                    closure TEXT, raw_json TEXT, created_at INTEGER, updated_at INTEGER
                );
                CREATE TABLE tasks (
                    id TEXT PRIMARY KEY, column_name TEXT, goal TEXT, owner TEXT,
                    scope TEXT, raw_json TEXT, updated_at INTEGER
                );
                CREATE TABLE task_dependencies (
                    task_id TEXT NOT NULL, dependency TEXT NOT NULL
                );
                INSERT INTO intents VALUES
                    ('intent-a', 'capability', 'migration fixture', 'captured', NULL, '{}', 1, 1);
                INSERT INTO tasks VALUES
                    ('task-a', 'Backlog', 'task A', 'unassigned', 'test', '{}', 1),
                    ('task-b', 'Backlog', 'task B', 'unassigned', 'test', '{}', 1);
                INSERT INTO task_dependencies VALUES
                    ('task-a', 'task-b'),
                    ('task-a', 'missing-task'),
                    ('task-a', 'task-a');
                """
            )
        finally:
            conn.close()

    def digest(self) -> str:
        return hashlib.sha256(self.db.read_bytes()).hexdigest()

    def test_valid_edges_survive_and_invalid_edges_are_reported(self) -> None:
        warnings = io.StringIO()
        with contextlib.redirect_stderr(warnings):
            conn = kanban.open_initialized_database(self.db, kanban.DEFAULT_SCHEMA_PATH)
        try:
            edges = conn.execute(
                "SELECT task_id, dependency_id FROM task_dependencies ORDER BY task_id, dependency_id"
            ).fetchall()
        finally:
            conn.close()

        self.assertEqual([tuple(edge) for edge in edges], [("task-a", "task-b")])
        self.assertIn("task-a->missing-task: missing-dependency", warnings.getvalue())
        self.assertIn("task-a->task-a: self-reference", warnings.getvalue())

    def test_failed_staged_migration_leaves_source_unchanged(self) -> None:
        before = self.digest()
        bad_schema = self.root / "bad-schema.sql"
        bad_schema.write_text("THIS IS NOT SQLITE;\n", encoding="utf-8")

        with self.assertRaises(sqlite3.DatabaseError):
            kanban.open_initialized_database(self.db, bad_schema)

        self.assertEqual(self.digest(), before)

    def test_migrate_check_is_read_only_and_reports_orphans(self) -> None:
        before = self.digest()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(
                kanban.main(["--db", str(self.db), "migrate", "check"]), 0
            )
        self.assertIn("task-a->missing-task: missing-dependency", output.getvalue())
        self.assertEqual(self.digest(), before)


if __name__ == "__main__":
    unittest.main()
