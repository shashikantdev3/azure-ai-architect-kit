"""Knock on a door: which address does a name have here, and does the service let us in?

On your laptop: python labs/private-network/probe.py <host>
The lab runs the same file inside the network in Azure.
"""

import http.client
import ipaddress
import socket
import sys

host = sys.argv[1]
print("name:   ", host)
try:
    address = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)[0][4][0]
    kind = "PRIVATE" if ipaddress.ip_address(address).is_private else "PUBLIC"
    print("address:", address, f"({kind})")
    connection = http.client.HTTPSConnection(host, timeout=10)
    connection.request("GET", "/?comp=list", headers={"x-ms-version": "2023-11-03"})
    reply = connection.getresponse()
    print("answer: ", reply.status, reply.getheader("x-ms-error-code") or reply.reason)
except OSError as err:
    print("answer:  none,", err)
