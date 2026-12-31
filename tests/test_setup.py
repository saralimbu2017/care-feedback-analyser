from care_feedback.download import RAW


def test_data_is_saved_in_the_ignored_folder():
    assert RAW.parts[0] == "data"