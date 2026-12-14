import pytest

from fashion_search.relevance import matches


@pytest.mark.parametrize(
    "name",
    [
        "Relaxed-Fit Half-Zip Sweatshirt",
        "Quarter Zip Pullover",
        "Essential Quarter-Zip Sweater",
        "1/4 Zip Fleece",
        "Cable-Knit 1/2 Zip Sweater",
        "Halfzip Top",
    ],
)
def test_quarter_zip_matches_all_spellings(name):
    assert matches("quarter zip", name)


@pytest.mark.parametrize(
    "name",
    [
        # Real H&M results for "quarter zip" that are not quarter zips.
        "Rugby Sweatshirt",
        "2-Piece Color-Block Set",
        "Regular-Fit Knit Polo Shirt",
        "Quick Dry Running Half Tights",  # "half" alone is not "half zip"
        "Zip-Through Hoodie",  # "zip" alone is not "quarter zip"
    ],
)
def test_quarter_zip_rejects_other_items(name):
    assert not matches("quarter zip", name)


def test_query_spelling_does_not_matter():
    for query in ["quarter zip", "Quarter-Zip", "1/4 zip", "half zip", "QUARTERZIP"]:
        assert matches(query, "Relaxed-Fit Half-Zip Sweatshirt"), query


def test_every_query_word_must_appear():
    assert matches("half zip sweater", "Fine-Knit Half-Zip Sweater")
    assert not matches("half zip sweater", "Relaxed-Fit Half-Zip Sweatshirt")


def test_plural_query_matches_singular_name():
    assert matches("quarter zip sweaters", "Fine-Knit Half-Zip Sweater")
    assert matches("dresses", "Linen Dress")


def test_word_inside_a_synonym_phrase_still_matches():
    assert matches("zip", "Half-Zip Sweater")


def test_matches_whole_words_only():
    assert not matches("tee", "Teddy Fleece Sweatshirt")
