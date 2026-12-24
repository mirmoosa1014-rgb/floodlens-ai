import pytest
from fastapi.testclient import TestClient
import floodlens.api as api


@pytest.mark.parametrize('contents', ['{broken', 'null', '{}', '{"feature_schema": []}'])
def test_invalid_model_uses_missing_model_baseline(tmp_path, monkeypatch, contents):
    monkeypatch.setattr(api, 'ROOT', tmp_path)
    client = TestClient(api.app)
    expected = client.post('/api/scenario', json={}).json()
    path = tmp_path / 'models' / 'nowcast.json'
    path.parent.mkdir()
    path.write_text(contents)
    response = client.post('/api/scenario', json={})
    assert response.status_code == 200
    assert response.json() == expected
    assert path.read_text() == contents
