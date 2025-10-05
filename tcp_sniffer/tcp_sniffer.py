import optparse
import sys
from socket import *
from threading import * # Semaphores or currentThreads 

screenLock = Semaphore(1)


def connScan(tgtHost, tgtPort):
    try:
        connSkt = socket(AF_INET, SOCK_STREAM)
        connSkt.connect((tgtHost, tgtPort))
        connSkt.send("_m1dasKn0ck\r\n")
        results = connSkt.recv(100)
        screenLock.acquire()
        print(f"[+]{tgtPort}/tcp open")
        print("[+] " + str(results))
    except:
        screenLock.acquire()
        print(f"[-]{tgtPort}/tcp closed")
    finally:
        screenLock.release()
        connSkt.close()


def portScan(tgtHost, tgtPorts):
    try:
        tgtIP = gethostbyname(tgtHost)
    except:
        print(f"[-] Cannot Resolve {tgtHost}: Unknown Host")
        return

    try:
        tgtName = gethostbyaddr(tgtIP)
        print("\n[+] Scan Results for: " + tgtName[0])
    except:
        print("\n[+] Scan Results for: " + tgtIP)

    setdefaulttimeout(1)
    for tgtPort in tgtPorts:
        t = Thread(target=connScan, args=(tgtHost, int(tgtPort)))
        t.start()


def main():
    parser = optparse.OptionParser("usage %prog " + "-H <target host> -p <target port>")
    parser.add_option("-H", dest="tgtHost", type="string", help="specify target host")
    parser.add_option(
        "-p",
        dest="tgtPort",
        type="string",
        help="specify target port(s) separated by a comma",
    )

    (options, args) = parser.parse_args()

    tgtHost = options.tgtHost
    tgtPorts = str(options.tgtPort).split(",")

    if (tgtHost is None) or (options.tgtPort is None):
        print(parser.usage)
        sys.exit(0)

    portScan(tgtHost, tgtPorts)


if __name__ == "__main__":
    main()
