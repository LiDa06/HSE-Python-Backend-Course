def filter_comments_by_author(comments, author):
    author_id = author.id
    return [comment for comment in comments if comment.author_id == author_id]