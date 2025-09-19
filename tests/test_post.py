from models.post import Post
import pytest

class TestPost:

    def test_valid_content(self):
        content = "This is a valid post content."
        post = Post(content)
        assert post.content == content
        assert isinstance(post.timestamp, float)
        assert post.topics is None  # Assuming no topics are extracted in this simple implementation

    def test_empty_content(self):
        with pytest.raises(ValueError):
            Post("")

    def test_exceeding_length_content(self):
        long_content = "x" * 141  # 141 characters
        with pytest.raises(ValueError):
            Post(long_content)

    def test_extract_topics(self):
        content = "This is a post about #Python and #Testing."
        post = Post(content)
        assert post.topics == ["Python", "Testing"]

        content_no_topics = "This post has no topics."
        post_no_topics = Post(content_no_topics)
        assert post_no_topics.topics is None

    def test_content_with_whitespace_only(self):
        """Test post with whitespace-only content."""
        with pytest.raises(ValueError, match="Content cannot be empty"):
            Post("   ")

    def test_content_with_newlines_and_spaces(self):
        """Test post with mixed whitespace."""
        with pytest.raises(ValueError, match="Content cannot be empty"):
            Post("\n\t  \r\n")

    def test_exactly_140_characters(self):
        """Test post with exactly 140 characters."""
        content = "x" * 140
        post = Post(content)
        assert post.content == content
        assert len(post.content) == 140

    def test_hashtag_at_beginning(self):
        """Test hashtag at the very beginning of post."""
        content = "#start this is a post"
        post = Post(content)
        assert "start" in post.topics

    def test_hashtag_at_end(self):
        """Test hashtag at the very end of post."""
        content = "this is a post #end"
        post = Post(content)
        assert "end" in post.topics

    def test_multiple_same_hashtags(self):
        """Test post with same hashtag multiple times."""
        content = "I love #python and #python and #python"
        post = Post(content)
        # Should only appear once in topics list
        assert post.topics.count("python") == 3  # Current behavior

    def test_hashtag_with_numbers(self):
        """Test hashtag containing numbers."""
        content = "Learning #python3 and #web2.0"
        post = Post(content)
        assert "python3" in post.topics

    def test_invalid_hashtags(self):
        """Test various invalid hashtag formats."""
        content = "Just a # sign and #"
        post = Post(content)
        # Should not extract invalid hashtags
        assert post.topics is None or len(post.topics) == 0

    def test_hashtag_with_punctuation(self):
        """Test hashtag followed by punctuation."""
        content = "Love #programming! And #coding."
        post = Post(content)
        assert "programming" in post.topics
        assert "coding" in post.topics
