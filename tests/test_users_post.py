import pytest
import time
from models.post import Post
from models.users_posts import UsersPosts

class TestUserPost:
    def setup_method(self):
        # Clear data before each test
        UsersPosts.clear_all_data()

    def test_add_and_get_post(self):
        user_id = "user1"
        content = "Hello world! #greeting"
        
        UsersPosts.add_post(user_id, content)
        posts = UsersPosts.get_posts(user_id)
        
        assert len(posts) == 1
        assert posts[0].content == content
        assert posts[0].topics == ["greeting"]

    def test_add_post_invalid_user(self):
        content = "Hello world!"
        with pytest.raises(ValueError):
            UsersPosts.add_post("", content)

    def test_add_post_invalid_post(self):
        user_id = "user1"
        content = {"not": "a string"}
        with pytest.raises(TypeError):
            UsersPosts.add_post(user_id, content)

    def test_get_posts_no_user(self):
        with pytest.raises(ValueError):
            UsersPosts.get_posts("")

    def test_delete_user(self):
        user_id = "user1"
        content = "Hello world!"
        UsersPosts.add_post(user_id, content)
        assert UsersPosts.get_user_count() == 1
        
        deleted = UsersPosts.delete_user(user_id)
        assert deleted is True
        assert UsersPosts.get_user_count() == 0
        
        # Deleting again should return False
        deleted_again = UsersPosts.delete_user(user_id)
        assert deleted_again is False

    def test_get_all_data(self):
        user1 = "user1"
        user2 = "user2"
        
        UsersPosts.add_post(user1, "Post from user1 #topic1")
        UsersPosts.add_post(user2, "Post from user2 #topic2")

        all_data = UsersPosts.get_all_data()
        
        assert len(all_data) == 2
        assert user1 in all_data
        assert user2 in all_data
        assert all_data[user1][0].content == "Post from user1 #topic1"
        assert all_data[user2][0].content == "Post from user2 #topic2"

    def test_thread_safety(self):
        import threading

        user_id = "user_thread"
        
        def add_posts():
            for i in range(100):
                UsersPosts.add_post(user_id, f"Post {i} from {user_id}")

        threads = [threading.Thread(target=add_posts) for _ in range(10)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        posts = UsersPosts.get_posts(user_id)
        assert len(posts) == 1000

    def test_sort_trending_topics(self):
        import time
        # Use realistic timestamps that are in the past
        base_time = int(time.time()) - 10000  # 100 seconds ago
        
        UsersPosts.add_post("user1", "Post 1 #topic1", base_time + 1)
        UsersPosts.add_post("user2", "Post 2 #topic2", base_time + 2)
        UsersPosts.add_post("user1", "Post 3 #topic1", base_time + 3)
        UsersPosts.add_post("user2", "Post 4 #topic2", base_time + 4)
        UsersPosts.add_post("user1", "Post 5 #topic3", base_time + 5)

        trending = UsersPosts.get_trending_topics(base_time + 1, base_time + 5)
        assert trending == ["topic1", "topic2", "topic3"]
    
    def test_trending_topics_future_timestamps(self):
        current_time = int(time.time())
        future_time = current_time + 3600  # 1 hour in the future
        
        # Should raise error when querying future timestamps
        with pytest.raises(ValueError, match="Cannot query future timestamps"):
            UsersPosts.get_trending_topics(current_time, future_time)
            
        with pytest.raises(ValueError, match="Cannot query future timestamps"):
            UsersPosts.get_trending_topics(future_time, future_time + 100)

    def test_add_post_none_content(self):
        """Test adding post with None content."""
        with pytest.raises(ValueError, match="Content cannot be empty"):
            UsersPosts.add_post("user1", None)

    def test_add_post_whitespace_content(self):
        """Test adding post with whitespace-only content."""
        with pytest.raises(ValueError, match="Content cannot be empty"):
            UsersPosts.add_post("user1", "   ")

    def test_add_post_negative_timestamp(self):
        """Test adding post with negative timestamp."""
        UsersPosts.add_post("user1", "test post", -1)
        posts = UsersPosts.get_posts("user1")
        assert posts[0].timestamp == -1  # Should allow negative timestamps in storage

    def test_get_posts_for_topic_none(self):
        """Test getting posts for None topic."""
        with pytest.raises(ValueError, match="Topic cannot be empty"):
            UsersPosts.get_posts_for_topic(None)

    def test_get_posts_for_topic_case_sensitivity(self):
        """Test topic search case sensitivity."""
        UsersPosts.add_post("user1", "Post about #Python", 1234567890)
        UsersPosts.add_post("user2", "Post about #python", 1234567891)
        
        # Topics should be case sensitive
        python_posts = UsersPosts.get_posts_for_topic("Python")
        assert len(python_posts) == 1
        
        lowercase_posts = UsersPosts.get_posts_for_topic("python")
        assert len(lowercase_posts) == 1

    def test_trending_topics_equal_timestamps(self):
        """Test trending topics with posts at exact same timestamp."""
        import time
        base_time = int(time.time()) - 100
        
        UsersPosts.add_post("user1", "Post 1 #topic1", base_time)
        UsersPosts.add_post("user2", "Post 2 #topic2", base_time)
        UsersPosts.add_post("user3", "Post 3 #topic1", base_time)
        
        trending = UsersPosts.get_trending_topics(base_time, base_time)
        assert "topic1" in trending
        assert "topic2" in trending

    def test_delete_user_empty_string(self):
        """Test deleting user with empty string."""
        with pytest.raises(ValueError, match="User ID cannot be empty"):
            UsersPosts.delete_user("")

    def test_add_user_duplicate(self):
        """Test adding same user multiple times."""
        UsersPosts.add_user("user1")
        UsersPosts.add_user("user1")  # Should not raise error
        
        # Add post to verify user exists
        UsersPosts.add_post("user1", "test", 123)
        posts = UsersPosts.get_posts("user1")
        assert len(posts) == 1



