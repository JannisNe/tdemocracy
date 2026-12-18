from tdemocracy.model import PhotometricPoint


def test_photometric_point_allows_missing_template_metadata():
    point = PhotometricPoint.model_validate({
        "id": 1,
        "source": "LSST_DP",
        "time": 1.0,
        "flux": 2.0,
        "fluxerr": 0.1,
        "band": "lssti",
        "zp": 31.4,
        "zpsys": "ab",
    })

    assert point.template_instrument is None
    assert point.template_version is None
