from typing import List

from models.users_posts import UsersPosts
from .yodelr import Yodelr


class YodelRService(Yodelr):
    """Service layer implementation for Yodelr interface."""
    
    # Constants for error messages
    EMPTY_USER_NAME_ERROR = "User name cannot be empty"
    EMPTY_POST_TEXT_ERROR = "Post text cannot be empty"

    def __init__(self):
        """Initialize the service with UsersPosts data store."""
        self.users_posts = UsersPosts

    def add_user(self, user_name: str) -> None:
        """Add a new user to the system."""
        if not user_name or not user_name.strip():
            raise ValueError(self.EMPTY_USER_NAME_ERROR)
        self.users_posts.add_user(user_name)

    def add_post(self, user_name: str, post_text: str, timestamp: int) -> None:
        """Add a post for a user."""
        if not user_name or not user_name.strip():
            raise ValueError(self.EMPTY_USER_NAME_ERROR)
        if not post_text or not post_text.strip():
            raise ValueError(self.EMPTY_POST_TEXT_ERROR)
        
        self.users_posts.add_post(user_name, post_text, timestamp)

    def delete_user(self, user_name: str) -> None:
        """Delete a user and all their posts."""
        if not user_name or not user_name.strip():
            raise ValueError(self.EMPTY_USER_NAME_ERROR)
        
        deleted = self.users_posts.delete_user(user_name)
        if not deleted:
            raise ValueError(f"User '{user_name}' not found")

    def get_posts_for_user(self, user_name: str) -> List[str]:
        """Get all posts for a specific user."""
        if not user_name or not user_name.strip():
            raise ValueError(self.EMPTY_USER_NAME_ERROR)
        posts = self.users_posts.get_posts(user_name)
        return [post.content for post in posts]

    def get_posts_for_topic(self, topic: str) -> List[str]:
        """Get all posts containing a specific topic."""
        if not topic or not topic.strip():
            raise ValueError("Topic cannot be empty")
        posts = self.users_posts.get_posts_for_topic(topic)
        return [post.content for post in posts]

    def get_trending_topics(self, from_timestamp: int, to_timestamp: int) -> List[str]:
        """Get trending topics within a time range."""
        if from_timestamp < 0 or to_timestamp < 0:
            raise ValueError("Timestamps cannot be negative")
        if from_timestamp > to_timestamp:
            raise ValueError("From timestamp cannot be greater than to timestamp")
        return self.users_posts.get_trending_topics(from_timestamp, to_timestamp)