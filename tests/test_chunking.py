import pytest

from src.chunking import chunk_documents


def test_chunk_documents_preserves_source_and_page():
    result = chunk_documents([{"text": "alpha beta gamma delta", "source": "guide.pdf", "page": 2}], chunk_size=12, overlap=3)
    assert result
    assert all(item["source"] == "guide.pdf" and item["page"] == 2 for item in result)


@pytest.mark.parametrize("chunk_size,overlap", [(0, 0), (10, 10), (10, 11), (-1, 0)])
def test_chunk_documents_rejects_invalid_chunk_configuration(chunk_size, overlap):
    with pytest.raises(ValueError):
        chunk_documents([{"text": "some text", "source": "x.txt", "page": None}], chunk_size, overlap)
