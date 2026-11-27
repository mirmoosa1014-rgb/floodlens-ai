import numpy as np
import pytest
from floodlens.policy import route


@pytest.mark.parametrize('field', ['budget_m', 'speed_m_s', 'time_budget_s', 'dwell_s'])
@pytest.mark.parametrize('value', [float('nan'), float('inf'), float('-inf'), True])
def test_route_rejects_nonphysical_limits(field, value):
    with pytest.raises(ValueError):
        route(np.zeros((16, 16)), np.ones(6), **{field: value})


def test_unknown_route_policy_is_not_silently_nearest():
    with pytest.raises(ValueError):
        route(np.zeros((16, 16)), np.ones(6), kind='prioritty')


@pytest.mark.parametrize('policy', ['priority', 'nearest'])
def test_valid_route_respects_return_trip_limits(policy):
    plan = route(np.zeros((16, 16)), np.ones(6), kind=policy)
    assert plan['arrivals']
    assert 0 < plan['distance_m'] <= plan['budget_m']
    assert 0 < plan['duration_s'] <= plan['time_budget_s']
    empty = route(np.zeros((16, 16)), np.ones(6), budget_m=0, time_budget_s=0, dwell_s=0, kind=policy)
    assert empty['arrivals'] == []
    assert empty['distance_m'] == empty['duration_s'] == 0
