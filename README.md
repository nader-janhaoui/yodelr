# Yodelr - Micro Communication Platform

A Python implementation of the Yodelr social media platform from the year 3023.

## Logic for storing posts and searching for popular topics
### Store Posts with Metadata
The idea is to use a dict to store the users and their posts, each post will be added to the list with metadata like timestamp list of topics found in the post. for searching the most popular topics, we can search in the tags list of each topic filter by the timestamp to select the period.

The format of the dict will be like this:

```python
{
    "user1": [
        {
            "post": "I love #python and #coding",
            "timestamp": 1633036800,
            "tags": ["#python", "#coding"]
        },
        {
            "post": "Learning #javascript is fun! #coding",
            "timestamp": 1633123200,
            "tags": ["#javascript", "#coding"]
        }
    ],
    "user2": [
        {
            "post": "#python is great for data science! #datascience",
            "timestamp": 1633209600,
            "tags": ["#python", "#datascience"]
        }
    ]
}
```

### Make the structure more efficient

To make the structure more efficient, we can use a defaultdict from the collections module to automatically handle missing keys. This will simplify the code and improve performance when adding new posts.
```python
from collections import defaultdict
data = defaultdict(list)
```

### Create a new file for the data structure
To keep the code organized, we create a users_posts.py that will contain the data structure and related functions for adding posts and retrieving popular tags.

```python
from collections import defaultdict
import threading

data = defaultdict(list)
data_lock = threading.Lock()
```

### Make the structure thread-safe
To make the structure thread-safe, we can use threading.Lock to ensure that only one thread can modify the data structure at a time. This will prevent race conditions and ensure data integrity.

```python
import threading   
data_lock = threading.Lock()
```

#### Count Tag Occurrences
Count the occurrences of each tag in the specified time period and return the top N tags. Prepare the occurrences number will not help because the time period is dynamic.


## Features

- User registration and management
- 140-character posts with hashtag support
- Topic-based post retrieval
- Trending topics analysis
- Thread-safe operations

## Project Structure

```
app/
├── main.py                 # Main application entry point
├── service/                # Service layer
│   ├── __init__.py
│   ├── yodelr.py          # Abstract interface
│   └── yodelrservice.py   # Service implementation
├── models/                 # Data models
│   ├── post.py            # Post model
│   └── users_posts.py     # Data store
├── tests/                  # Unit tests
│   ├── test_post.py
│   ├── test_users_post.py
│   └── test_yodelr_service.py
├── pytest.ini            # Test configuration
└── README.md
```

## Running the Application

```bash
# Run the main application
python main.py

# Run tests
python -m pytest tests

# Run specific test file
python -m pytest tests/test_yodelr_service.py -v
```

## Requirements

- Python 3.6+
- No external dependencies (uses only standard library)
- pytest (for running tests)

## API Usage Example

```python
from service.yodelrservice import YodelRService

service = YodelRService()

# Add user
service.add_user("john")

# Add posts
service.add_post("john", "just #chilling today", 1)
service.add_post("john", "eating #steak for dinner", 2)

# Get user posts (sorted by timestamp descending)
posts = service.get_posts_for_user("john")

# Get posts by topic
steak_posts = service.get_posts_for_topic("steak")

# Get trending topics
trending = service.get_trending_topics(1, 3)
```

## Testing

The implementation includes comprehensive unit tests covering:
- Post creation and validation
- User management
- Topic extraction
- Trending topics calculation
- Error handling and edge cases

Run all tests:
```bash
python -m pytest tests
```

## Performance Testing

Performance tests for large datasets are included in `tests/test_performance.py` using the [pytest-benchmark](https://pytest-benchmark.readthedocs.io/) plugin. These tests measure the speed of key operations (retrieving posts, trending topics, topic search) with thousands of users and posts.

### Running Performance Tests

First, install pytest-benchmark if you haven't already:

```bash
pip install pytest-benchmark
```

Then run the performance tests:

```bash
pytest tests/test_performance.py --benchmark-only
```

This will output timing statistics for each performance test. You can compare results across runs using:

```bash
pytest tests/test_performance.py --benchmark-autosave
pytest-benchmark compare
```

### What is Measured?
- Retrieval of all posts for a user with many posts
- Trending topics calculation over large time windows
- Topic-based search across a large dataset

These tests help ensure the application remains performant as data volume grows.


