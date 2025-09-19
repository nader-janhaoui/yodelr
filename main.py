"""
Yodelr Application Main Entry Point

This is the main file for the Yodelr social media platform application.
It serves as the entry point for running the application.

Usage:
    python main.py

Author: Janhaoui Nader
Version: 1.0.0
"""

from service.yodelrservice import YodelRService
import time
from datetime import datetime


def demo_yodelr():
    """Demonstrate Yodelr functionality with the specification example."""
    print("=== Yodelr Demo ===")
    
    # Initialize service
    service = YodelRService()
    
    # Example from specification
    print("\n1. Adding user 'john'")
    service.add_user("john")
    
    print("2. Adding posts for john")
    service.add_post("john", "just #chilling today", 1)
    service.add_post("john", "eating #steak for dinner", 2)
    service.add_post("john", "ugh! this #steak tasted like dog food", 3)
    
    print("\n3. Getting posts for user 'john':")
    posts = service.get_posts_for_user("john")
    for i, post in enumerate(posts, 1):
        print(f"   {i}. {post}")
    
    print("\n4. Getting posts for topic 'steak':")
    steak_posts = service.get_posts_for_topic("steak")
    for i, post in enumerate(steak_posts, 1):
        print(f"   {i}. {post}")
    
    print("\n5. Getting trending topics (1, 3):")
    trending_1_3 = service.get_trending_topics(1, 3)
    print(f"   {trending_1_3}")
    
    print("\n6. Getting trending topics (2, 3):")
    trending_2_3 = service.get_trending_topics(2, 3)
    print(f"   {trending_2_3}")


def date_to_timestamp(date_str):
    """Convert date string (YYYY-MM-DD HH:MM:SS) to timestamp."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        return int(dt.timestamp())
    except ValueError:
        # Try date only format
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return int(dt.timestamp())


def interactive_demo():
    """Interactive demo for testing Yodelr functionality."""
    service = YodelRService()
    
    print("\n=== Interactive Yodelr Demo ===")
    print("Commands: add_user, add_post, get_user_posts, get_topic_posts, trending, quit")
    
    while True:
        try:
            command = input("\nEnter command: ").strip().lower()
            
            if command == "quit":
                break
            elif command == "add_user":
                username = input("Username: ")
                service.add_user(username)
                print(f"User '{username}' added!")
                
            elif command == "add_post":
                username = input("Username: ")
                post_text = input("Post text (max 140 chars): ")
                date_str = input("Date (YYYY-MM-DD HH:MM:SS or YYYY-MM-DD, leave empty for current time): ")
                if date_str.strip():
                    timestamp = date_to_timestamp(date_str)
                else:
                    timestamp = int(time.time())
                service.add_post(username, post_text, timestamp)
                print("Post added!")
                
            elif command == "get_user_posts":
                username = input("Username: ")
                posts = service.get_posts_for_user(username)
                print(f"\nPosts for {username}:")
                for i, post in enumerate(posts, 1):
                    print(f"  {i}. {post}")
                    
            elif command == "get_topic_posts":
                topic = input("Topic (without #): ")
                posts = service.get_posts_for_topic(topic)
                print(f"\nPosts for #{topic}:")
                for i, post in enumerate(posts, 1):
                    print(f"  {i}. {post}")
                    
            elif command == "trending":
                from_date = input("From date (YYYY-MM-DD HH:MM:SS or YYYY-MM-DD): ")
                to_date = input("To date (YYYY-MM-DD HH:MM:SS or YYYY-MM-DD): ")
                from_ts = date_to_timestamp(from_date)
                to_ts = date_to_timestamp(to_date)
                topics = service.get_trending_topics(from_ts, to_ts)
                print(f"Trending topics: {topics}")
                
            else:
                print("Unknown command!")
                
        except Exception as e:
            print(f"Error: {e}")


def main():
    """
    Main application entry point.
    
    This function initializes and starts the Yodelr application.
    """
    print("Welcome to Yodelr - The Micro Communication Platform!")
    
    try:
        # Run the specification demo
        demo_yodelr()
        
        # Ask if user wants interactive demo
        choice = input("\nWould you like to try the interactive demo? (y/n): ")
        if choice.lower() == 'y':
            interactive_demo()
            
    except Exception as e:
        print(f"Application error: {e}")
    
    print("\nThanks for using Yodelr!")


if __name__ == "__main__":
    main()