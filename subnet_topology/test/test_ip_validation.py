# subnet_topology/tests/test_ip_validation.py
import pytest
from subnet_topology.network.core import IPv4Address


@pytest.mark.parametrize(
    "bad_ip",
    [
        "",
        "300.1.1.1",
        "192.168.1",
        "a.b.c.d",
        "192.168.-1.1",
        "192.168.1.256",
        "192.168.1.1.1",
        "192..1.1",
    ],
)
def test_invalid_ip_raises(bad_ip):
    with pytest.raises(ValueError):
        IPv4Address(bad_ip, 24)


@pytest.mark.parametrize("bad_cidr", [-1, 33, 100])
def test_invalid_cidr_raises(bad_cidr):
    with pytest.raises(ValueError):
        IPv4Address("1.1.1.1", bad_cidr)


@pytest.mark.parametrize("good_ip", ["0.0.0.0", "255.255.255.255", "1.2.3.4", "192.168.0.1"])
def test_validate_ip_str(good_ip):
    assert IPv4Address.validate_ip_str(good_ip) is True
