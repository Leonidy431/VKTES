from blueos.lidar_snow_filter import MAX_REJECT_STREAK, LidarSnowFilter


def test_needs_three_samples() -> None:
    f = LidarSnowFilter()
    assert f.update(1.0) is None and f.update(1.0) is None
    assert f.update(1.0) == 1.0


def test_snowflake_rejected() -> None:
    f = LidarSnowFilter()
    for _ in range(5):
        f.update(1.2)
    assert f.update(0.3) == 1.2  # снежинка перед лучом
    assert f.update(1.25) == 1.2


def test_out_of_range_and_nan() -> None:
    f = LidarSnowFilter()
    for x in (float("nan"), 0.05, 20.0):
        assert f.update(x) is None


def test_blocked_lens_resets() -> None:
    f = LidarSnowFilter()
    for _ in range(5):
        f.update(1.0)
    for _ in range(MAX_REJECT_STREAK):
        f.update(float("nan"))
    assert f.estimate is None
