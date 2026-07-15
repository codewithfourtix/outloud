from outloud._chunking import split_text


def test_empty_text():
    assert split_text("") == []
    assert split_text("   \n\t  ") == []


def test_short_text_is_one_chunk():
    assert split_text("Hello, world.") == ["Hello, world."]


def test_whitespace_is_normalized():
    assert split_text("Hello,\n  world.") == ["Hello, world."]


def test_sentences_group_up_to_max_chars():
    text = "One. Two. Three. Four."
    assert split_text(text, max_chars=12) == ["One. Two.", "Three. Four."]


def test_sentence_punctuation_is_kept():
    chunks = split_text("Really? Yes! Fine.", max_chars=10)
    assert chunks == ["Really?", "Yes! Fine."]


def test_long_sentence_splits_at_commas():
    text = "alpha beta gamma, delta epsilon zeta, eta theta iota"
    chunks = split_text(text, max_chars=20)
    assert chunks == ["alpha beta gamma,", "delta epsilon zeta,", "eta theta iota"]


def test_run_on_text_splits_at_spaces():
    text = "word " * 40
    chunks = split_text(text.strip(), max_chars=25)
    assert all(len(c) <= 25 for c in chunks)
    assert " ".join(chunks) == text.strip()


def test_no_chunk_exceeds_max_chars():
    text = (
        "This is a fairly long paragraph of text. It has several sentences! "
        "Some are short. Others go on and on, with commas, clauses, and more "
        "clauses, far beyond any reasonable length for a single breath?"
    )
    for max_chars in (30, 50, 100, 300):
        for chunk in split_text(text, max_chars=max_chars):
            assert len(chunk) <= max_chars


def test_nothing_is_lost():
    text = "First sentence here. Second one there! Third, with a comma. Done?"
    chunks = split_text(text, max_chars=25)
    assert " ".join(chunks) == text
