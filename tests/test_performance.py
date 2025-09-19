import pytest
import time
import random
import string
from service.yodelrservice import YodelRService
from models.users_posts import UsersPosts

class TestYodelrPerformance:
    
    @pytest.fixture
    def clean_service(self):
        UsersPosts.clear_all_data()
        return YodelRService()
    
    def generate_random_content(self, hashtags=2):
        """Generate random post content with hashtags."""
        words = [''.join(random.choices(string.ascii_lowercase, k=5)) for _ in range(10)]
        tags = [''.join(random.choices(string.ascii_lowercase, k=6)) for _ in range(hashtags)]
        content = ' '.join(words) + ' ' + ' '.join(f"#{tag}" for tag in tags)
        return content[:140]  # Ensure we don't exceed 140 chars
        
    def setup_test_data(self, service, users=100, posts_per_user=50, hashtags=2):
        """Generate test data with specified users and posts."""
        base_time = int(time.time()) - 10000
        
        # Create users with posts
        for user_idx in range(users):
            username = f"user_{user_idx}"
            service.add_user(username)
            
            # Add posts for each user
            for post_idx in range(posts_per_user):
                content = self.generate_random_content(hashtags)
                timestamp = base_time + user_idx*posts_per_user + post_idx
                service.add_post(username, content, timestamp)
                
        return base_time
    
    @pytest.mark.benchmark(
        group="retrieval",
        min_rounds=5,
        max_time=2.0,
        min_time=0.1,
        warmup=False
    )
    def test_get_posts_for_user_performance(self, clean_service, benchmark):
        """Test performance of retrieving posts for a user."""
        users = 100
        posts_per_user = 100
        self.setup_test_data(clean_service, users, posts_per_user)
        
        # Benchmark getting posts for a random user
        def get_posts():
            user_idx = random.randint(0, users-1)
            return clean_service.get_posts_for_user(f"user_{user_idx}")
        
        # Run the benchmark
        result = benchmark(get_posts)
        
        # Verify the result has the expected number of posts
        assert len(result) == posts_per_user
    
    @pytest.mark.benchmark(
        group="trending",
        min_rounds=5,
        max_time=2.0,
        min_time=0.1,
        warmup=False
    )
    def test_trending_topics_performance(self, clean_service, benchmark):
        """Test performance of getting trending topics."""
        users = 100
        posts_per_user = 50
        base_time = self.setup_test_data(clean_service, users, posts_per_user)
        
        # Benchmark getting trending topics over different time ranges
        def get_trending():
            # Use a random time window within the dataset
            time_range = random.randint(500, 2000)
            start_offset = random.randint(0, users*posts_per_user - time_range)
            from_ts = base_time + start_offset
            to_ts = from_ts + time_range
            return clean_service.get_trending_topics(from_ts, to_ts)
        
        # Run the benchmark
        benchmark(get_trending)
    
    @pytest.mark.benchmark(
        group="topic_search",
        min_rounds=5,
        max_time=2.0,
        min_time=0.1,
        warmup=False
    )
    def test_topic_search_performance(self, clean_service, benchmark):
        """Test performance of searching for posts by topic."""
        # Create consistent hashtags for more realistic testing
        common_tags = ['python', 'java', 'golang', 'rust', 'javascript', 'react', 'vue', 'angular']
        
        # Generate custom content with predictable tags
        def custom_content_generator(post_idx):
            words = [''.join(random.choices(string.ascii_lowercase, k=5)) for _ in range(8)]
            # Select 1-3 tags, with higher probability for common tags
            num_tags = random.randint(1, 3)
            if random.random() < 0.8:  # 80% chance to use common tags
                tags = random.sample(common_tags, min(num_tags, len(common_tags)))
            else:
                tags = [''.join(random.choices(string.ascii_lowercase, k=6)) for _ in range(num_tags)]
            return ' '.join(words) + ' ' + ' '.join(f"#{tag}" for tag in tags)
        
        # Setup data with custom content
        users = 200
        posts_per_user = 50
        base_time = int(time.time()) - 10000
        
        for user_idx in range(users):
            username = f"user_{user_idx}"
            clean_service.add_user(username)
            for post_idx in range(posts_per_user):
                content = custom_content_generator(post_idx)
                timestamp = base_time + user_idx*posts_per_user + post_idx
                clean_service.add_post(username, content, timestamp)
        
        # Benchmark searching for posts by topic
        def search_topic():
            # 80% of the time search for a common tag, 20% for a random one
            if random.random() < 0.8:
                topic = random.choice(common_tags)
            else:
                topic = ''.join(random.choices(string.ascii_lowercase, k=6))
            return clean_service.get_posts_for_topic(topic)
        
        # Run the benchmark
        benchmark(search_topic)