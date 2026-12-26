"""Persistent JSON storage for settings, records, statistics, and achievements."""

from __future__ import annotations

import copy
import json
import os
from datetime import datetime
from typing import Any

from settings import DEFAULT_SETTINGS, SAVE_FILE


def default_save_data() -> dict[str, Any]:
    """Return a clean default save payload."""
    return {
        "version": 2,
        "settings": copy.deepcopy(DEFAULT_SETTINGS),
        "records": {
            "high_score": 0,
            "best_time": 0.0,
            "best_combo": 1,
            "best_level": 1,
        },
        "stats": {
            "total_games": 0,
            "total_wins": 0,
            "total_losses": 0,
            "total_score": 0,
            "total_collectibles": 0,
            "total_dash_uses": 0,
            "total_emp_uses": 0,
            "total_enemies_neutralized": 0,
            "total_bosses_defeated": 0,
            "total_play_time": 0.0,
        },
        "achievements": {},
        "recent_runs": [],
    }


def _deep_merge(defaults: dict[str, Any], loaded: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(defaults)
    for key, value in loaded.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


class SaveManager:
    """Safely loads and persists game state to a local JSON file."""

    def __init__(self, filepath: str = SAVE_FILE):
        self.filepath = filepath
        self.data = self.load()

    def load(self) -> dict[str, Any]:
        defaults = default_save_data()
        if not os.path.exists(self.filepath):
            return defaults
        try:
            with open(self.filepath, "r", encoding="utf-8") as handle:
                raw = json.load(handle)
            if not isinstance(raw, dict):
                return defaults
            merged = _deep_merge(defaults, raw)
            # Validate settings bounds
            settings = merged["settings"]
            settings["volume"] = max(0.0, min(1.0, float(settings.get("volume", 0.6))))
            settings["muted"] = bool(settings.get("muted", False))
            if settings.get("quality") not in ("low", "medium", "high"):
                settings["quality"] = "high"
            settings["reduce_flash"] = bool(settings.get("reduce_flash", False))
            settings["reduce_shake"] = bool(settings.get("reduce_shake", False))
            return merged
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return defaults

    def save(self) -> bool:
        directory = os.path.dirname(self.filepath)
        try:
            if directory:
                os.makedirs(directory, exist_ok=True)
            tmp_path = f"{self.filepath}.tmp"
            with open(tmp_path, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2, ensure_ascii=False)
            os.replace(tmp_path, self.filepath)
            return True
        except OSError:
            return False

    @property
    def settings(self) -> dict[str, Any]:
        return self.data["settings"]

    @property
    def records(self) -> dict[str, Any]:
        return self.data["records"]

    @property
    def stats(self) -> dict[str, Any]:
        return self.data["stats"]

    @property
    def achievements(self) -> dict[str, str]:
        return self.data["achievements"]

    @property
    def recent_runs(self) -> list[dict[str, Any]]:
        return self.data["recent_runs"]

    def unlock_achievement(self, achievement_id: str) -> bool:
        if achievement_id in self.data["achievements"]:
            return False
        self.data["achievements"][achievement_id] = datetime.now().strftime("%Y-%m-%d %H:%M")
        return True

    def record_run(
        self,
        *,
        won: bool,
        score: int,
        elapsed: float,
        level: int,
        max_combo: int,
        collectibles: int,
        dash_uses: int,
        emp_uses: int,
        enemies_neutralized: int,
        bosses_defeated: int,
        reason: str,
    ) -> bool:
        """Update cumulative statistics, records, and recent run history.

        Returns True when the run sets a new high score.
        """
        records = self.data["records"]
        stats = self.data["stats"]

        is_new_record = score > int(records.get("high_score", 0))
        if is_new_record:
            records["high_score"] = int(score)
        if elapsed > float(records.get("best_time", 0.0)):
            records["best_time"] = round(float(elapsed), 1)
        if max_combo > int(records.get("best_combo", 1)):
            records["best_combo"] = int(max_combo)
        if level > int(records.get("best_level", 1)):
            records["best_level"] = int(level)

        stats["total_games"] += 1
        if won:
            stats["total_wins"] += 1
        else:
            stats["total_losses"] += 1
        stats["total_score"] += int(score)
        stats["total_collectibles"] += int(collectibles)
        stats["total_dash_uses"] += int(dash_uses)
        stats["total_emp_uses"] += int(emp_uses)
        stats["total_enemies_neutralized"] += int(enemies_neutralized)
        stats["total_bosses_defeated"] += int(bosses_defeated)
        stats["total_play_time"] = round(float(stats["total_play_time"]) + float(elapsed), 1)

        entry = {
            "date": datetime.now().strftime("%d/%m %H:%M"),
            "result": "VITORIA" if won else "DERROTA",
            "reason": reason,
            "score": int(score),
            "time": round(float(elapsed), 1),
            "level": int(level),
            "combo": int(max_combo),
        }
        self.data["recent_runs"].insert(0, entry)
        self.data["recent_runs"] = self.data["recent_runs"][:8]
        self.save()
        return is_new_record

    def reset_progress(self) -> None:
        current_settings = copy.deepcopy(self.data["settings"])
        self.data = default_save_data()
        self.data["settings"] = current_settings
        self.save()
