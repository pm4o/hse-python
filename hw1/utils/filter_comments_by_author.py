from typing import List
from models.comment import Comment
from models.user import User

def filter_comments_by_author(comments: List[Comment], author: User) -> List[Comment]:
    return [c for c in comments if c.author_id == author.id]