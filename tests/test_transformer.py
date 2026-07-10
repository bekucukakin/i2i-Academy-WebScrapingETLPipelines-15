from src.transformer import clean_price, clean_stock_count, clean_availability, clean_rating


def test_clean_price_parses_pound_string():
    assert clean_price("£51.77") == 51.77


def test_clean_price_handles_missing_value():
    assert clean_price(None) is None


def test_clean_stock_count_parses_available_text():
    assert clean_stock_count("In stock (22 available)") == 22


def test_clean_stock_count_handles_missing_number():
    assert clean_stock_count("In stock") is None


def test_clean_availability_normalizes_in_stock():
    assert clean_availability("In stock (22 available)") == "In stock"


def test_clean_availability_normalizes_out_of_stock():
    assert clean_availability("Out of stock") == "Out of stock"


def test_clean_rating_maps_word_to_number():
    assert clean_rating("Four") == 4


def test_clean_rating_handles_unknown_word():
    assert clean_rating(None) is None
