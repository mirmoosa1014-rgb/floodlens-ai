import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
import floodlens.api as api
from floodlens.model import load

MODEL = json.loads((Path(__file__).parents[1] / 'models/nowcast.json').read_text())


@pytest.mark.parametrize('interval', [-1, True, '0.1', float('nan'), float('inf')])
def test_invalid_interval_rejected_and_api_falls_back(tmp_path, monkeypatch, interval):
    path = tmp_path / 'models' / 'nowcast.json'
    path.parent.mkdir()
    path.write_text(json.dumps(dict(MODEL, interval90_m=interval)))
    with pytest.raises(ValueError, match='interval'):
        load(path)
    monkeypatch.setattr(api, 'ROOT', tmp_path)
    response = TestClient(api.app).post('/api/scenario', json={})
    assert response.status_code == 200
    assert response.json()['model'] == 'interpolation fallback'
    assert response.json()['interval90_m'] is None


@pytest.mark.parametrize('interval', [None, 0, 0.025])
def test_supported_interval_retained(tmp_path, interval):
    path = tmp_path / 'model.json'
    path.write_text(json.dumps(dict(MODEL, interval90_m=interval)))
    assert load(path)['interval90_m'] == interval


def test_absent_interval_means_uncalibrated(tmp_path, monkeypatch):
    model = dict(MODEL)
    del model['interval90_m']
    path = tmp_path / 'models' / 'nowcast.json'
    path.parent.mkdir()
    path.write_text(json.dumps(model))
    monkeypatch.setattr(api, 'ROOT', tmp_path)
    response = TestClient(api.app).post('/api/scenario', json={})
    assert response.status_code == 200
    assert response.json()['interval90_m'] is None
    assert response.json()['model'] == 'ridge + causal inspection correction'
