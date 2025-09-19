import threading
import time
from collections import defaultdict
from typing import List, Dict, Optional
from .post import Post

class UsersPosts:
    """Thread-safe data store for user posts."""
    
    # Class constants
    EMPTY_USER_ID_ERROR = "User ID cannot be empty"
    EMPTY_CONTENT_ERROR = "Content cannot be empty"
    EMPTY_TOPIC_ERROR = "Topic cannot be empty"
    INVALID_TIMESTAMP_ERROR = "Timestamps cannot be negative"
    INVALID_TIMESTAMP_RANGE_ERROR = "Invalid timestamp range"
    INVALID_TIMESTAMP_ERROR = "Cannot query future timestamps"
    INVALID_CONTENT_TYPE_ERROR = "Content must be a string"

    
    _data: Dict[str, List[Post]] = defaultdict(list)
    _data_lock = threading.RLock()  # Lock for thread-safe operations
    
    @classmethod
    def add_user(cls, user_id: str) -> None:
        """Add a new user if not already present."""
        if not user_id:
            raise ValueError(cls.EMPTY_USER_ID_ERROR)
            
        with cls._data_lock:
            if user_id not in cls._data:
                cls._data[user_id] = []

    @classmethod
    def add_post(cls, user_id: str, content: str, timestamp: Optional[int] = None) -> None:
        """Add a post for a specific user by creating Post instance from content."""
        if not user_id or user_id is None:
            raise ValueError(cls.EMPTY_USER_ID_ERROR)
        if content is None or (isinstance(content, str) and content.strip() == ""):
            raise ValueError(cls.EMPTY_CONTENT_ERROR)
        if not isinstance(content, str):
            raise TypeError(cls.INVALID_CONTENT_TYPE_ERROR)

        try:
            # Create Post instance inside the method
            post = Post(content)
            
            # Override timestamp if provided
            if timestamp is not None:
                post.timestamp = timestamp
                
        except ValueError as e:
            raise ValueError(f"Invalid post content: {e}")
            
        with cls._data_lock:
            cls._data[user_id].append(post)

    @classmethod
    def get_posts(cls, user_id: str) -> List[Post]:
        """Get all posts for a specific user."""
        if not user_id:
            raise ValueError(cls.EMPTY_USER_ID_ERROR)
            
        with cls._data_lock:
            return list(cls._data[user_id])  # Return copy to prevent external modification
        
    @classmethod
    def delete_user(cls, user_id: str) -> bool:
        """Delete all posts for a user. Returns True if user existed, False otherwise."""
        if not user_id:
            raise ValueError(cls.EMPTY_USER_ID_ERROR)
            
        with cls._data_lock:
            if user_id in cls._data:
                del cls._data[user_id]
                return True
            return False

    @classmethod
    def get_all_data(cls) -> Dict[str, List[Post]]:
        """Get a copy of all user posts data."""
        with cls._data_lock:
            return {user_id: list(posts) for user_id, posts in cls._data.items()}
    
    @classmethod
    def clear_all_data(cls) -> None:
        """Clear all data (useful for testing)."""
        with cls._data_lock:
            cls._data.clear()
    
    @classmethod
    def get_user_count(cls) -> int:
        """Get the number of users with posts."""
        with cls._data_lock:
            return len(cls._data)

    @classmethod
    def get_posts_for_topic(cls, topic: str) -> List[Post]:
        """Get all posts for a specific topic."""
        if not topic:
            raise ValueError(cls.EMPTY_TOPIC_ERROR)

        with cls._data_lock:
            posts_with_topic = []
            for posts in cls._data.values():
                for post in posts:
                    # Check if post has topics and the topic exists in them
                    if post.topics and topic in post.topics:
                        posts_with_topic.append(post)
            return posts_with_topic

    @classmethod
    def get_trending_topics(cls, from_timestamp: int, to_timestamp: int) -> List[str]:
        """Get trending topics within a specific time range."""
        cls._validate_timestamp_range(from_timestamp, to_timestamp)

        with cls._data_lock:
            topic_count = defaultdict(int)
            cls._count_topics_in_range(topic_count, from_timestamp, to_timestamp)
            return cls._sort_trending_topics(topic_count)

    @classmethod
    def _validate_timestamp_range(cls, from_timestamp: int, to_timestamp: int) -> None:
        """Validate timestamp range parameters."""
        current_time = time.time()
        
        if from_timestamp < 0 or to_timestamp < 0:
            raise ValueError(cls.INVALID_TIMESTAMP_ERROR)
        if from_timestamp > to_timestamp:
            raise ValueError(cls.INVALID_TIMESTAMP_RANGE_ERROR)
        if to_timestamp > current_time:
            raise ValueError(cls.INVALID_TIMESTAMP_ERROR)
        if from_timestamp > current_time:
            raise ValueError(cls.INVALID_TIMESTAMP_ERROR)

    @classmethod
    def _count_topics_in_range(cls, topic_count: defaultdict, from_timestamp: int, to_timestamp: int) -> None:
        """Count topics within the specified timestamp range."""
        for posts in cls._data.values():
            for post in posts:
                if from_timestamp <= post.timestamp <= to_timestamp and post.topics:
                    for topic in post.topics:
                        topic_count[topic] += 1

    @classmethod
    def _sort_trending_topics(cls, topic_count: defaultdict) -> List[str]:
        """Sort topics by count descending, then alphabetically ascending.
        1. Sort topics by count in descending order (most mentions first).
        2. Sort by alphabetical order if counts are the same.
        """
        sorted_topics = sorted(topic_count.items(),
                                key=lambda x: (-x[1], x[0]))
        return [topic for topic, count in sorted_topics]


