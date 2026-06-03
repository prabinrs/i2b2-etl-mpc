#!/usr/bin/env python3
import argparse
import requests
import tempfile
import os
import subprocess
import sys


SAMPLE_CSV = "concept_code,concept_name\nC001,Test Concept 1\nC002,Test Concept 2\n"


def upload_file(upload_url: str, file_path: str, token: str | None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    with open(file_path, "rb") as f:
        files = {"file": (os.path.basename(file_path), f, "text/csv")}
        resp = requests.post(upload_url, files=files, headers=headers)
    return resp


def run_mcp_cli(file_path: str, project_id: str):
    cmd = [sys.executable, "examples/cli_client.py", file_path, project_id]
    return subprocess.run(cmd, check=False)


def main():
    parser = argparse.ArgumentParser(description="Integration test: upload CSV to i2b2 and optionally call MCP")
    parser.add_argument("--upload-url", help="i2b2 upload URL (multipart POST)")
    parser.add_argument("--token", help="Bearer token for i2b2 (optional)")
    parser.add_argument("--file", help="Path to CSV file (optional). If omitted, a temp sample CSV will be used")
    parser.add_argument("--mcp-call", action="store_true", help="After upload, call MCP CLI to ingest the same file path into demo_project")
    parser.add_argument("--project-id", default="demo_project", help="Project id for MCP ingestion (default: demo_project)")
    args = parser.parse_args()

    # Prepare CSV
    cleanup = False
    if args.file:
        file_path = args.file
        if not os.path.exists(file_path):
            print(f"Error: provided file does not exist: {file_path}")
            sys.exit(2)
    else:
        tf = tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w")
        tf.write(SAMPLE_CSV)
        tf.close()
        file_path = tf.name
        cleanup = True

    print(f"Uploading '{file_path}' to {args.upload_url} ...")
    try:
        resp = upload_file(args.upload_url, file_path, args.token)
        print(f"Upload response: {resp.status_code} {resp.reason}")
        try:
            print(resp.text)
        except Exception:
            pass
    except Exception as e:
        print(f"Upload failed: {e}")
        if cleanup:
            os.unlink(file_path)
        sys.exit(1)

    if args.mcp_call:
        print("Invoking MCP CLI to ingest the file...")
        rc = run_mcp_cli(file_path, args.project_id)
        print(f"MCP CLI exited with code {rc.returncode}")

    if cleanup:
        os.unlink(file_path)


if __name__ == "__main__":
    main()
