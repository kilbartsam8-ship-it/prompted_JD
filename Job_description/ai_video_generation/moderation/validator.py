from Job_description.ai_video_generation.moderation.models import ModerationResult
from Job_description.ai_video_generation.exception import ModerationRejectionError


class AudioModerationValidator:
    def validate(self, result: ModerationResult):
        if not result.is_allowed:
            raise ModerationRejectionError(
                f"Audio content rejected. Severity={result.severity}"
            )