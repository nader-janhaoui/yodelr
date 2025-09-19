import time
import re
from typing import Optional, List


class Post:
    """Represents a social media post with content, timestamp, and topics."""
    
    def __init__(self, content: str):
        self.content = self._validate_content(content)
        self.timestamp = time.time()
        self.topics = self._extract_topics()

    def _extract_topics(self) -> Optional[List[str]]:
        """Extract topics from hashtags in the content."""
        words = re.split(r'[\s.,!\-]+', self.content)
        topics = [word[1:] for word in words if word.startswith('#') and len(word) > 1]
        return topics if topics else None

    def _validate_content(self, content: str) -> str:
        """Validate post content length and emptiness."""
        if not content or not content.strip():
            raise ValueError("Content cannot be empty")
        if len(content) > 140:
            raise ValueError("Content must be 140 characters or less")
        return content
    