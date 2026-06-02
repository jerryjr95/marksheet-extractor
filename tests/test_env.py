from app import config


def test_required_config_defaults_are_available():
    assert config.SECRET_KEY
    assert config.ALGORITHM == "HS256"
    assert config.MAX_FILE_SIZE_BYTES == 10 * 1024 * 1024
