from app.utils.config import get_config_loader


def test_config_loader_basic():
    cfg = get_config_loader()
    # basic keys should exist and be lists
    assert isinstance(cfg.get_political_statuses(), list)
    assert len(cfg.get_political_statuses()) >= 1
    assert isinstance(cfg.get_ethnicities(), list)
    assert len(cfg.get_ethnicities()) >= 1
    assert isinstance(cfg.get_positions(), list)
    assert len(cfg.get_positions()) >= 1
    assert isinstance(cfg.get_education_levels(), list)
    assert len(cfg.get_education_levels()) >= 1
    assert isinstance(cfg.get_weather_options(), list)
    assert len(cfg.get_weather_options()) >= 1
    # fetching an unknown key returns default
    assert cfg.get('nonexistent_key', 'default') == 'default'
