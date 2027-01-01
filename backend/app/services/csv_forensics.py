
import io
import pandas as pd

from app.services.alert_classification import classify_alerts

from app.services.attack_detection import (
    detect_brute_force,
    detect_password_spraying,
    detect_privilege_changes
)

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_ROWS = 100000

REQUIRED_COLUMNS = [
    "timestamp",
    "event_type"
]


def analyze_csv_file(file_content: bytes):

    if not file_content:
        raise ValueError("Uploaded CSV file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 10 MB size limit.")

    try:
        df = pd.read_csv(
            io.BytesIO(file_content),
            encoding="utf-8",
            on_bad_lines="error"
        )

        df.columns = [
            str(column).strip().lower()
            for column in df.columns
        ]

        missing_columns = [
            column for column in REQUIRED_COLUMNS
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        if len(df) > MAX_ROWS:
            raise ValueError("CSV contains too many rows.")

        if df.empty:
            raise ValueError("CSV contains no records.")

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce",
            utc=True
        )

        invalid_timestamps = int(
            df["timestamp"].isna().sum()
        )

        summary = {
            "total_events": int(len(df)),
            "valid_timestamps": int(
                len(df) - invalid_timestamps
            ),
            "invalid_timestamps": invalid_timestamps,
            "columns": list(df.columns)
        }

        valid_df = df.dropna(
            subset=["timestamp"]
        ).copy()

        events = valid_df.to_dict(
            orient="records"
        )

        # Run detection rules
        brute_force_alerts = detect_brute_force(events)

        password_spraying_alerts = (
            detect_password_spraying(events)
        )

        privilege_change_alerts = (
            detect_privilege_changes(events)
        )

        # Combine detection results
        detected_alerts = (
            brute_force_alerts
            + password_spraying_alerts
            + privilege_change_alerts
        )

        # Classify alerts and generate severity summary
        classification_result = classify_alerts(
            detected_alerts
        )

        return {
            "status": "success",
            "message": "CSV analysis completed.",

            "summary": summary,

            "detection": {
                "total_alerts": len(detected_alerts),

                "brute_force_alerts": len(
                    brute_force_alerts
                ),

                "password_spraying_alerts": len(
                    password_spraying_alerts
                ),

                "privilege_change_alerts": len(
                    privilege_change_alerts
                ),

                "alerts": detected_alerts
            },

            "classification": classification_result
        }

    except pd.errors.ParserError:
        raise ValueError("Invalid CSV format.")

    except UnicodeDecodeError:
        raise ValueError("CSV must use UTF-8 encoding.")
