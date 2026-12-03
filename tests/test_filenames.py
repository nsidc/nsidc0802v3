from apply_gauss_smooth import parse_tb_fname


def test_parse_tb_fname():
    info = parse_tb_fname('tb_gw1am2_grd_psn25_h19r06_20240315.dat')
    assert info['gridid'] == 'psn25'
    assert info['ymd'] == '20240315'
