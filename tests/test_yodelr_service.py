import pytest

from service.yodelrservice import YodelRService
from models.users_posts import UsersPosts

class TestYodelRService:

    @pytest.fixture
    def service(self):
        UsersPosts.clear_all_data()  # Clear data before each test
        return YodelRService()

    def test_add_user(self, service):
        service.add_user("user_name")
        # User is added implicitly when first post is created
        # So we test by adding a post and checking if user has posts
        service.add_post("user_name", "test post", 1234567890)
        posts = service.get_posts_for_user("user_name")
        assert len(posts) == 1

    def test_add_post(self, service):
        service.add_post("user_name", "post_text", 1234567890)
        posts = service.get_posts_for_user("user_name")
        assert len(posts) == 1
        assert posts[0] == "post_text"

    def test_delete_user(self, service):
        # First add a user with a post
        service.add_post("user_name", "test post", 1234567890)
        posts = service.get_posts_for_user("user_name")
        assert len(posts) == 1
        
        # Then delete the user
        service.delete_user("user_name")
        posts_after_delete = service.get_posts_for_user("user_name")
        assert len(posts_after_delete) == 0

    def test_get_posts_for_user(self, service):
        # Test with multiple posts
        service.add_post("user_name", "first post", 1234567890)
        service.add_post("user_name", "second post", 1234567891)
        posts = service.get_posts_for_user("user_name")
        assert len(posts) == 2
        assert "first post" in posts
        assert "second post" in posts
        
    def test_get_posts_for_user_empty(self, service):
        # Test with user that has no posts
        posts = service.get_posts_for_user("nonexistent_user")
        assert len(posts) == 0

    def test_get_posts_for_topic(self, service):
        service.add_post("user1", "post about #programming and #coding", 1234567890)
        service.add_post("user2", "another #programming post", 1234567891)
        service.add_post("user3", "post about #cooking", 1234567892)
        
        programming_posts = service.get_posts_for_topic("programming")
        assert len(programming_posts) == 2
        assert "post about #programming and #coding" in programming_posts
        assert "another #programming post" in programming_posts
        
        cooking_posts = service.get_posts_for_topic("cooking")
        assert len(cooking_posts) == 1
        assert "post about #cooking" in cooking_posts
        
    def test_get_posts_for_topic_empty(self, service):
        posts = service.get_posts_for_topic("nonexistent_topic")
        assert len(posts) == 0

    def test_get_trending_topics(self, service):
        import time
        base_time = int(time.time()) - 100  # Use timestamps in the past
        
        # Add posts with topics that appear more than once
        service.add_post("user1", "post about #python", base_time + 1)
        service.add_post("user2", "another #python post", base_time + 2) 
        service.add_post("user3", "yet another #python post", base_time + 3)
        service.add_post("user1", "post about #java", base_time + 4)
        service.add_post("user2", "another #java post", base_time + 5)
        service.add_post("user3", "single #javascript post", base_time + 6)
        
        topics = service.get_trending_topics(base_time + 1, base_time + 6)
        # Should return topics sorted by frequency (desc) then alphabetically
        assert "python" in topics
        assert "java" in topics
        assert "javascript" in topics
        
    def test_get_trending_topics_empty_range(self, service):
        import time
        base_time = int(time.time()) - 100
        
        service.add_post("user1", "post about #python", base_time + 1)
        # Query for a time range that doesn't include any posts
        topics = service.get_trending_topics(base_time + 10, base_time + 20)
        assert len(topics) == 0
        
    def test_error_handling(self, service):
        # Test empty user name
        with pytest.raises(ValueError):
            service.add_user("")
            
        # Test empty post content  
        with pytest.raises(ValueError):
            service.add_post("user1", "", 1234567890)
            
        # Test post too long
        long_content = "x" * 141
        with pytest.raises(ValueError):
            service.add_post("user1", long_content, 1234567890)
            
        # Test future timestamps in trending topics
        import time
        current_time = int(time.time())
        future_time = current_time + 3600
        with pytest.raises(ValueError):
            service.get_trending_topics(current_time, future_time)
    

   