import pytest

from hazm import QuranReader


@pytest.fixture(scope="module")
def quran_reader():
    return QuranReader(quran_file="tests/files/quranic_corpus_morphology.txt")

def test_parts(quran_reader):
    parts = quran_reader.parts()
    assert next(parts)=={"loc": (1, 1, 1, 1), "text": "بِ", "tag": "P"}
    assert next(parts)=={"loc": (1, 1, 1, 2), "text": "سْمِ", "tag": "N", "lem": "ٱسْم", "root": "سمو"}
    assert next(parts)=={"loc": (1, 1, 2, 1), "text": "ٱللَّهِ", "tag": "PN", "lem": "ٱللَّه", "root": "اله"}

def test_words(quran_reader):
    assert next(quran_reader.words())== ("1.1.1", "بِسْمِ", "ٱسْم", "سمو", "P-N", [{"text": "بِ", "tag": "P"}, {"text": "سْمِ", "tag": "N", "lem": "ٱسْم", "root": "سمو"}])


def test_parts_rejects_code_in_location(tmp_path):
    marker = tmp_path / "executed.txt"
    location = f'(__import__("pathlib").Path({str(marker)!r}).write_text("pwned"),1)'
    corpus = tmp_path / "quranic_corpus_morphology.txt"
    corpus.write_text(
        "LOCATION\tFORM\tTAG\tFEATURES\n"
        f"{location}\tbi\tP\tPREFIX|bi+\n",
        encoding="utf8",
    )

    with pytest.raises(ValueError, match="Invalid corpus location"):
        list(QuranReader(quran_file=str(corpus)).parts())

    assert not marker.exists()


def test_words_rejects_code_in_location(tmp_path):
    marker = tmp_path / "executed.txt"
    location = f'(__import__("pathlib").Path({str(marker)!r}).write_text("pwned"),1)'
    corpus = tmp_path / "quranic_corpus_morphology.txt"
    corpus.write_text(
        "LOCATION\tFORM\tTAG\tFEATURES\n"
        f"{location}\tbi\tP\tPREFIX|bi+\n",
        encoding="utf8",
    )

    with pytest.raises(ValueError, match="Invalid corpus location"):
        next(QuranReader(quran_file=str(corpus)).words())

    assert not marker.exists()


@pytest.mark.parametrize("location", ["(1:1:x:1)", "(1:1:1:1", "(1:1:1:1)extra", "()"])
def test_parts_rejects_malformed_location(tmp_path, location):
    corpus = tmp_path / "quranic_corpus_morphology.txt"
    corpus.write_text(
        "LOCATION\tFORM\tTAG\tFEATURES\n"
        f"{location}\tbi\tP\tPREFIX|bi+\n",
        encoding="utf8",
    )

    with pytest.raises(ValueError, match="Invalid corpus location"):
        list(QuranReader(quran_file=str(corpus)).parts())
