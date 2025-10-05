import nmap
import sys
import optparse
import concurrent.futures


def nmapScan(tgtHost, tgtPort):
    """
    Performs an Nmap scan on a single target host and port.
    Returns the scan state or a message on failure.
    """
    try:
        nmScan = nmap.PortScanner()
        nmScan.scan(tgtHost, str(tgtPort))
        state = nmScan[tgtHost]["tcp"][int(tgtPort)]["state"]
        return f"[*] {tgtHost} tcp/{tgtPort} {state}"
    except (KeyError, nmap.nmap.PortScannerError):
        return f"[-] Cannot scan host: {tgtHost} or port: {tgtPort}"


def main():
    """
    Parses command-line arguments and initiates Nmap scans using a thread pool.
    """
    parser = optparse.OptionParser("usage: %prog -H <target host> -p <target port>")
    parser.add_option("-H", dest="tgtHost", type="string", help="specify target host")
    parser.add_option(
        "-p",
        dest="tgtPort",
        type="string",
        help="specify target port(s) separated by a comma",
    )
    (options, args) = parser.parse_args()

    tgtHost = options.tgtHost
    tgtPorts = options.tgtPort.split(",") if options.tgtPort else []

    if not tgtHost or not tgtPorts:
        print(parser.usage)
        sys.exit(0)

    # Determine the number of concurrent threads based on the number of ports,
    # with a reasonable upper limit.
    max_workers = min(len(tgtPorts), 50)  # You can adjust this limit

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit each port to the thread pool for scanning
        future_to_port = {
            executor.submit(nmapScan, tgtHost, port.strip()): port for port in tgtPorts
        }
        for future in concurrent.futures.as_completed(future_to_port):
            result = future.result()
            print(result)


if __name__ == "__main__":
    main()
