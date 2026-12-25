"""parse_text splits a message into its comment text and its first URL."""

from knowledge_engine.parser import ParsedMessage, parse_message, parse_text


def test_url_only_message():
    result = parse_text("https://example.com/article")
    assert result == ParsedMessage(text="", url="https://example.com/article")


def test_url_with_a_comment():
    result = parse_text("Read this later https://example.com/post")
    assert result == ParsedMessage(
        text="Read this later",
        url="https://example.com/post",
    )


def test_comment_on_both_sides_of_the_url():
    result = parse_text("Look at http://example.org/page before Friday")
    assert result == ParsedMessage(
        text="Look at before Friday",
        url="http://example.org/page",
    )


def test_only_the_first_url_is_taken():
    result = parse_text("https://example.com/one https://example.com/two")
    assert result == ParsedMessage(
        text="https://example.com/two",
        url="https://example.com/one",
    )


def test_plain_text_without_a_url():
    result = parse_text("  Buy more coffee  ")
    assert result == ParsedMessage(text="Buy more coffee", url=None)


def test_empty_text():
    assert parse_text("") == ParsedMessage(text="", url=None)


def test_whitespace_only_text():
    assert parse_text(" \n\t ") == ParsedMessage(text="", url=None)


def test_parse_message_reads_the_text_field():
    message = {"message_id": 10, "text": "Note https://example.com/a"}
    result = parse_message(message)
    assert result == ParsedMessage(text="Note", url="https://example.com/a")


def test_parse_message_without_text():
    """A photo message has no "text" field."""
    message = {"message_id": 11, "photo": []}
    assert parse_message(message) == ParsedMessage(text="", url=None)


def test_trailing_period_is_not_part_of_the_url():
    result = parse_text("see https://example.com.")
    assert result == ParsedMessage(text="see", url="https://example.com")


def test_closing_bracket_is_not_part_of_the_url():
    assert parse_text("(https://example.com/a)").url == "https://example.com/a"


def test_several_trailing_marks_are_removed():
    assert parse_text("Wow https://example.com/b?!").url == "https://example.com/b"
