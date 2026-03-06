"""Configuration management — loads .env and provides typed settings."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


class Config:
    """Central configuration loaded from environment / .env file."""

    def __init__(self, env_path: Path | None = None) -> None:
        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()  # search CWD / parents

        # --- Sandbox ---
        self.sandbox_enabled: bool = self._bool("SANDBOX_ENABLED", False)
        self.sandbox_python_enabled: bool | None = self._opt_bool("SANDBOX_PYTHON_ENABLED")
        self.sandbox_memory_limit: str = os.getenv("SANDBOX_MEMORY_LIMIT", "512m")
        self.sandbox_cpu_limit: str = os.getenv("SANDBOX_CPU_LIMIT", "1")
        self.sandbox_timeout: int = int(os.getenv("SANDBOX_TIMEOUT", "300"))
        self.sandbox_network: str = os.getenv("SANDBOX_NETWORK", "none")

        # --- Concurrency ---
        self.max_concurrent: int = int(os.getenv("MAX_CONCURRENT", "4"))

        # --- Issue limits ---
        self.max_issues_per_target: int = int(os.getenv("MAX_ISSUES_PER_TARGET", "50"))

        # --- Scoring weights ---
        self.score_weight_correctness: float = float(os.getenv("SCORE_WEIGHT_CORRECTNESS", "0.40"))
        self.score_weight_quality: float = float(os.getenv("SCORE_WEIGHT_QUALITY", "0.25"))
        self.score_weight_security: float = float(os.getenv("SCORE_WEIGHT_SECURITY", "0.20"))
        self.score_weight_maintainability: float = float(os.getenv("SCORE_WEIGHT_MAINTAINABILITY", "0.15"))

        # --- Java / Maven ---
        self.java_mvn_path: str | None = os.getenv("JAVA_MVN_PATH")
        self.java_mvn_settings: str | None = os.getenv("JAVA_MVN_SETTINGS")
        self.java_mvn_timeout: int = int(os.getenv("JAVA_MVN_TIMEOUT", "300"))
        self.java_mvn_skip_tests: bool = self._bool("JAVA_MVN_SKIP_TESTS", False)
        self.java_mvn_threads: str | None = os.getenv("JAVA_MVN_THREADS")

    # ---- Sandbox resolution helpers ----

    def is_sandbox_enabled(self, language: str = "python") -> bool:
        """Resolve sandbox toggle: per-language override → global toggle → default."""
        per_lang = self._opt_bool(f"SANDBOX_{language.upper()}_ENABLED")
        if per_lang is not None:
            return per_lang
        return self.sandbox_enabled

    def get_weights(self) -> dict[str, float]:
        """Return scoring weights, auto-normalized to sum to 1.0."""
        raw = {
            "correctness": self.score_weight_correctness,
            "quality": self.score_weight_quality,
            "security": self.score_weight_security,
            "maintainability": self.score_weight_maintainability,
        }
        total = sum(raw.values())
        if total == 0:
            # Fallback to equal weights
            return {k: 0.25 for k in raw}
        if abs(total - 1.0) > 1e-6:
            import sys
            print(
                f"WARNING: Scoring weights sum to {total:.4f}, normalizing to 1.0",
                file=sys.stderr,
            )
            return {k: v / total for k, v in raw.items()}
        return raw

    # ---- Private helpers ----

    @staticmethod
    def _bool(key: str, default: bool) -> bool:
        val = os.getenv(key)
        if val is None:
            return default
        return val.lower() in ("1", "true", "yes")

    @staticmethod
    def _opt_bool(key: str) -> bool | None:
        val = os.getenv(key)
        if val is None or val.strip() == "":
            return None
        return val.lower() in ("1", "true", "yes")
