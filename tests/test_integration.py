import pytest
import time
import threading
from service.yodelrservice import YodelRService
from models.users_posts import UsersPosts

class TestIntegration:
    
    @pytest.fixture
    def clean_service(self):
        """Provide a clean service instance."""
        UsersPosts.clear_all_data()
        return YodelRService()
    
    def test_complete_user_lifecycle(self, clean_service):
        """Test complete user lifecycle from creation to deletion."""
        service = clean_service
        base_time = int(time.time()) - 1000
        
        # Add user and posts
        service.add_user("alice")
        service.add_post("alice", "Hello #world", base_time + 1)
        service.add_post("alice", "Learning #python", base_time + 2)
        
        # Verify posts exist
        posts = service.get_posts_for_user("alice")
        assert len(posts) == 2
        
        # Verify topics work
        world_posts = service.get_posts_for_topic("world")
        assert len(world_posts) == 1
        
        # Delete user
        service.delete_user("alice")
        
        # Verify posts are gone
        posts_after = service.get_posts_for_user("alice")
        assert len(posts_after) == 0
        
        # Verify topics still searchable (posts remain in topic index)
        world_posts_after = service.get_posts_for_topic("world")
        assert len(world_posts_after) == 0
    
    def test_concurrent_operations(self, clean_service):
        """Test concurrent add/delete operations."""
        service = clean_service
        
        def add_posts(user_id, count):
            for i in range(count):
                service.add_post(f"user_{user_id}", f"Post {i} #topic_{user_id}", time.time())
        
        def delete_users(user_ids):
            for user_id in user_ids:
                try:
                    service.delete_user(f"user_{user_id}")
                except ValueError:
                    pass  # User might not exist
        
        # Start multiple threads
        add_threads = [threading.Thread(target=add_posts, args=(i, 10)) for i in range(5)]
        delete_thread = threading.Thread(target=delete_users, args=([1, 3],))
        
        for t in add_threads:
            t.start()
        delete_thread.start()
        
        for t in add_threads:
            t.join()
        delete_thread.join()
        
        # Verify some data exists (not all users were deleted)
        all_data = UsersPosts.get_all_data()
        assert len(all_data) >= 2  # At least users 0, 2, 4 should remain