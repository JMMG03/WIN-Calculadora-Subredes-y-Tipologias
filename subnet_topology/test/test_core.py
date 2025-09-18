# subnet_topology/tests/test_core.py
from subnet_topology.network.core import IPv4Address
import pytest


def test_basic_calculations_classic_24():
    ip = IPv4Address("192.168.1.50", 24)
    assert ip.to_binary().count(".") == 3
    assert ip.get_network_address() == "192.168.1.0"
    assert ip.get_broadcast_address() == "192.168.1.255"
    assert ip.get_host_range() == ("192.168.1.1", "192.168.1.254")
    assert ip.get_number_of_hosts() == 254


@pytest.mark.parametrize(
    "ip,cidr,expected_net,expected_bcast,hosts",
    [
        ("10.0.0.1", 8, "10.0.0.0", "10.255.255.255", (1 << 24) - 2),
        ("172.16.5.9", 16, "172.16.0.0", "172.16.255.255", (1 << 16) - 2),
        ("192.168.0.100", 20, "192.168.0.0", "192.168.15.255", (1 << 12) - 2),
    ],
)
def test_various_networks(ip, cidr, expected_net, expected_bcast, hosts):
    obj = IPv4Address(ip, cidr)
    assert obj.get_network_address() == expected_net
    assert obj.get_broadcast_address() == expected_bcast
    assert obj.get_number_of_hosts() == hosts


def test_edges_cidr_31_and_32():
    ip31 = IPv4Address("1.2.3.4", 31)
    assert ip31.get_number_of_hosts() == 0
    assert ip31.get_host_range() == ("", "")

    ip32 = IPv4Address("255.255.255.255", 32)
    assert ip32.get_number_of_hosts() == 0
    assert ip32.get_host_range() == ("", "")


def test_cidr_zero():
    ip = IPv4Address("8.8.8.8", 0)
    assert ip.get_network_address() == "0.0.0.0"
    assert ip.get_broadcast_address() == "255.255.255.255"
    # hosts enormes pero positivos: 2**32 - 2
    assert ip.get_number_of_hosts() == (1 << 32) - 2
