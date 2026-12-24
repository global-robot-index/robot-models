from gri_models.review import references


def test_wrong_photo_row_found_and_missing(tmp_path, monkeypatch):
    f = tmp_path / 'p.tsv'
    f.write_text('slug\tphoto_shows\tright_picture\tright_page\nrokae-zr6\tCR7\thttps://x/y.png\thttps://x\n', encoding='utf-8')
    monkeypatch.setattr(references, 'WRONG_PHOTOS', f)
    assert references.wrong_photo('rokae-zr6')['right_picture'] == 'https://x/y.png'
    assert references.wrong_photo('other') is None
    monkeypatch.setattr(references, 'WRONG_PHOTOS', tmp_path / 'none.tsv')
    assert references.wrong_photo('rokae-zr6') is None
