#!/usr/bin/env python3
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

root = Path(__file__).resolve().parent
rows = []
for path in sorted(root.rglob("*")):
    if not path.is_file() or "_work" in path.parts or "__pycache__" in path.parts:
        continue
    rel = path.relative_to(root).as_posix()
    if rel == "artifact-manifest.json":
        continue
    data = path.read_bytes()
    rows.append({"path": rel, "sha256": sha256(data).hexdigest(), "size_bytes": len(data)})
manifest = {
    "schema_version": "1.0",
    "task_id": "phase1-workbench-remediation-3-review-recovery-1/ai_for_science::skeptic_red_team",
    "runtime_id": "/root/c49_pr2_recovery_review",
    "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    "target_revision": "dbe204a81e294fb41a68ef8295350970e5a34e38",
    "disposition": "REJECT",
    "transient_work_directories_excluded": ["_work", "__pycache__"],
    "files": rows,
    "file_count": len(rows),
}
(root / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
