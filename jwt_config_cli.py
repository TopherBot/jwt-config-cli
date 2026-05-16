#!/usr/bin/env python3
"""jwt_config_cli – Tiny CLI to generate a JWT from a Pydantic‑validated config.

Features:
- Supports YAML or JSON config files.
- Config schema enforced with Pydantic.
- Generates HS256‑signed JWT and prints it.

Usage:
    python -m jwt_config_cli <path-to-config>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

import jwt
from pydantic import BaseModel, Field, ValidationError

# Optional: YAML support – fall back to JSON if PyYAML missing
try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None


class JWTConfig(BaseModel):
    """Pydantic schema for the configuration file.

    - ``secret_key``: the HMAC secret used for signing.
    - ``exp_seconds``: token expiration relative to now.
    - ``payload``: dictionary of additional claims.
    """

    secret_key: str = Field(..., description="HMAC secret for HS256 signing")
    exp_seconds: int = Field(3600, ge=0, description="Expiration time in seconds from now")
    payload: Dict[str, Any] = Field(default_factory=dict, description="Custom JWT claims")


def load_config(path: Path) -> JWTConfig:
    """Load a YAML or JSON config file and validate it with ``JWTConfig``.

    Raises:
        FileNotFoundError: if the file does not exist.
        ValueError: if the file extension is unsupported.
        ValidationError: if the data does not conform to the schema.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")

    raw: Any
    if path.suffix.lower() in {".yaml", ".yml"}:
        if yaml is None:
            raise ImportError("PyYAML is required for .yaml/.yml config files")
        raw = yaml.safe_load(path.read_text())
    elif path.suffix.lower() == ".json":
        raw = json.loads(path.read_text())
    else:
        raise ValueError("Unsupported config format. Use .json, .yaml, or .yml")

    return JWTConfig.model_validate(raw)


def create_jwt(cfg: JWTConfig) -> str:
    """Create a signed JWT using the supplied configuration.

    The ``exp`` claim is added automatically based on ``exp_seconds``.
    """
    from datetime import datetime, timezone, timedelta

    payload = dict(cfg.payload)  # copy to avoid mutating the original
    payload["exp"] = datetime.now(tz=timezone.utc) + timedelta(seconds=cfg.exp_seconds)
    token = jwt.encode(payload, cfg.secret_key, algorithm="HS256")
    # ``jwt.encode`` returns ``str`` in PyJWT>=2
    return token


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    if not argv:
        print("Usage: python -m jwt_config_cli <config-path>", file=sys.stderr)
        return 1

    cfg_path = Path(argv[0])
    try:
        cfg = load_config(cfg_path)
    except (FileNotFoundError, ValueError, ValidationError, ImportError) as exc:
        print(f"Error loading config: {exc}", file=sys.stderr)
        return 1

    token = create_jwt(cfg)
    print(token)
    return 0


if __name__ == "__main__":
    sys.exit(main())
