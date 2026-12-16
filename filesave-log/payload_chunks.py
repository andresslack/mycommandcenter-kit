#!/usr/bin/env python3
"""Split the panel payload into raw byte chunks plus a manifest.

The board ingest (stagefilesavepayload / finalizefilesavepayload)
receives the payload by file reference, chunk by chunk, and verifies
it against this manifest server-side. Hashes and counts are computed
here, by script, from the exact payload bytes; the agent passes only
file paths, run_id and sync_at, and never retypes entries, hashes or
counts.

Usage: python3 payload_chunks.py <payload file>

Outputs, beside the payload file:
  payload-chunks/chunk-000.bin, chunk-001.bin, ...
  payload-manifest.json

Manifest shape (version 1):
  {version, chunk_size, chunk_count,
   chunks: [{seq, bytes, sha256}, ...],
   payload_bytes, payload_sha256, entry_count, eligible_count}

eligible_count is the payload stats.eligible value, cross-checked
against the number of non-pinned entries; a mismatch aborts before
anything is written.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

# Raw bytes per chunk. 60,000 raw bytes is about 80KB base64.
CHUNK_SIZE = 60_000


def write_payload_chunks(payload_file: Path, chunk_size: int = CHUNK_SIZE) -> dict:
    payload_bytes = payload_file.read_bytes()
    payload = json.loads(payload_bytes)
    entries = payload["entries"]
    eligible = payload["stats"]["eligible"]
    non_pinned = sum(1 for e in entries if not e.get("pinned"))
    if eligible != non_pinned:
        raise ValueError(
            f"eligible mismatch: stats.eligible={eligible} "
            f"non-pinned entries={non_pinned}; chunks not written"
        )

    chunk_dir = payload_file.parent / "payload-chunks"
    if chunk_dir.exists():
        shutil.rmtree(chunk_dir)
    chunk_dir.mkdir(parents=True)

    chunks = []
    for seq, start in enumerate(range(0, len(payload_bytes), chunk_size)):
        piece = payload_bytes[start:start + chunk_size]
        (chunk_dir / f"chunk-{seq:03d}.bin").write_bytes(piece)
        chunks.append({
            "seq": seq,
            "bytes": len(piece),
            "sha256": hashlib.sha256(piece).hexdigest(),
        })

    manifest = {
        "version": 1,
        "chunk_size": chunk_size,
        "chunk_count": len(chunks),
        "chunks": chunks,
        "payload_bytes": len(payload_bytes),
        "payload_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        "entry_count": len(entries),
        "eligible_count": eligible,
    }
    manifest_file = payload_file.parent / "payload-manifest.json"
    manifest_file.write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python3 payload_chunks.py <payload file>",
              file=sys.stderr)
        raise SystemExit(2)
    target = Path(sys.argv[1])
    m = write_payload_chunks(target)
    print(
        f"chunks={m['chunk_count']} payload_bytes={m['payload_bytes']} "
        f"entries={m['entry_count']} eligible={m['eligible_count']}"
    )
