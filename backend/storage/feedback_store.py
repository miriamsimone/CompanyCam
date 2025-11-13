import json
import os
from datetime import datetime
from typing import Dict, Any
import uuid


class FeedbackStore:
    def __init__(self, storage_dir: str = "./storage/feedback"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    def _generate_feedback_id(self) -> str:
        """Generate a unique feedback ID."""
        return f"fb-{uuid.uuid4()}"

    def _get_feedback_file_path(self, feedback_id: str) -> str:
        """Get the file path for a feedback record."""
        return os.path.join(self.storage_dir, f"{feedback_id}.json")

    def store_feedback(self, photo_id: str, corrections: list, additional_detections: list) -> Dict[str, Any]:
        """
        Store feedback data for model retraining.

        Args:
            photo_id: ID of the analyzed photo
            corrections: List of correction objects
            additional_detections: List of additional detections

        Returns:
            Feedback confirmation with ID and metadata
        """
        feedback_id = self._generate_feedback_id()
        timestamp = datetime.utcnow().isoformat() + "Z"

        feedback_data = {
            "feedback_id": feedback_id,
            "photo_id": photo_id,
            "timestamp": timestamp,
            "corrections": corrections,
            "additional_detections": additional_detections,
            "corrections_count": len(corrections),
            "additional_detections_count": len(additional_detections)
        }

        # Store as individual JSON file for easy retraining data access
        file_path = self._get_feedback_file_path(feedback_id)
        with open(file_path, 'w') as f:
            json.dump(feedback_data, f, indent=2)

        return {
            "feedback_id": feedback_id,
            "photo_id": photo_id,
            "timestamp": timestamp,
            "corrections_count": len(corrections),
            "additional_detections_count": len(additional_detections),
            "status": "stored",
            "message": "Thank you for your feedback. This will help improve future analysis accuracy."
        }

    def get_feedback(self, feedback_id: str) -> Dict[str, Any]:
        """Retrieve a feedback record by ID."""
        file_path = self._get_feedback_file_path(feedback_id)
        if not os.path.exists(file_path):
            return None

        with open(file_path, 'r') as f:
            return json.load(f)

    def get_all_feedback(self) -> list:
        """Retrieve all feedback records (useful for retraining)."""
        feedback_records = []
        for filename in os.listdir(self.storage_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(self.storage_dir, filename)
                with open(file_path, 'r') as f:
                    feedback_records.append(json.load(f))
        return feedback_records
