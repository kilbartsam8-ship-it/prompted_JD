class AIVideoError(Exception):
    """Base exception for AI video generation errors."""
    pass

class scriptGenerationError(AIVideoError):
    """Exception raised when script generation fails."""
    def __init__(self, message: str = "Failed to generate script."):
        self.message = message
        super().__init__(self.message)

class TTSError(AIVideoError):
    """Exception raised when text-to-speech conversion fails."""
    def __init__(self, message: str = "Failed to convert text to speech."):
        self.message = message
        super().__init__(self.message)

class SubtitleError(AIVideoError):
    """Exception raised when subtitle generation fails."""
    def __init__(self, message: str = "Failed to generate subtitles."):
        self.message = message
        super().__init__(self.message)

class VideoRenderingError(AIVideoError):
    """Exception raised when video rendering fails."""
    def __init__(self, message: str = "Failed to render video."):
        self.message = message
        super().__init__(self.message)

class ModerationError(AIVideoError):
    """Exception raised when content moderation fails."""
    def __init__(self, message: str = "Content failed moderation."):
        self.message = message
        super().__init__(self.message)

class ModerationRejectionError(ModerationError):
    """Exception raised when content is explicitly rejected by moderation."""
    def __init__(self, message: str = "Content rejected by moderation."):
        self.message = message
        super().__init__(self.message)
        
