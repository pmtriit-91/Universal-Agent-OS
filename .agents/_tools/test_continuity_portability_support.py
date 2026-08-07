#!/usr/bin/env python3
"""Temporary AOS-15 compatibility bridge; removal is owned by NAV-CP-F7."""

from continuity_portability.test_support import (
    SOURCE_ROOT,
    W4_TEST_PATH,
    ReparseStat,
    create_directory_redirect,
    digest,
    export_bundle,
    initialize_w4,
    load_w4,
    prepare_fixture,
    rehash_export_inventory,
    rehash_manifest,
    rehash_restore_plan,
    remove_directory_redirect,
    run_cli,
    write_json,
)

__all__ = (
    "SOURCE_ROOT",
    "W4_TEST_PATH",
    "ReparseStat",
    "create_directory_redirect",
    "digest",
    "export_bundle",
    "initialize_w4",
    "load_w4",
    "prepare_fixture",
    "rehash_export_inventory",
    "rehash_manifest",
    "rehash_restore_plan",
    "remove_directory_redirect",
    "run_cli",
    "write_json",
)
