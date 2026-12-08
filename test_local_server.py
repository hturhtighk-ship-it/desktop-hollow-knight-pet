"""Check whether QLocalServer provides mutual exclusion on this machine."""

import sys

from PySide6.QtCore import QCoreApplication
from PySide6.QtNetwork import QLocalServer, QLocalSocket

app = QCoreApplication(sys.argv)
name = "VisualPetProbe"

server = QLocalServer()
server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
ok = server.listen(name)
print("first listen ->", ok, server.errorString())

if not ok:
    sock = QLocalSocket()
    sock.connectToServer(name)
    connected = sock.waitForConnected(500)
    print("connect to existing ->", connected)
    if connected:
        sock.write(b"hello")
        sock.flush()
        sock.waitForBytesWritten(500)
        print("sent handover message")
    QLocalServer.removeServer(name)
    server2 = QLocalServer()
    server2.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    print("re-listen after remove ->", server2.listen(name))
else:
    # a second server on the same name must fail
    other = QLocalServer()
    other.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    print("second listen on same name ->", other.listen(name), "|", other.errorString())
