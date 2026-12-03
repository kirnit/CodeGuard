import json
import os
from datetime import datetime
from pathlib import Path
from uuid import uuid4


def save_agent_debug(
    agent_name: str,
    data: dict
) -> None:

    if os.getenv("CODEGUARD_DEBUG") != "1":
        return

    output_dir = Path("logs")
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    run_id = uuid4().hex[:8]

    output_path = output_dir / (
        f"{agent_name}_{timestamp}_{run_id}.json"
    )

    output_path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
            default=str
        ),
        encoding="utf-8"
    )

    print(f"Debug saved: {output_path}", flush=True)