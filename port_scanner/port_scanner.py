import sys
import time
import socket
import optparse
from concurrent.futures import ThreadPoolExecutor  # For asynchronous thread execution

# worker threads
MAX_WORKERS = 100


def generate_port_segments(port_range):
    """
    Generates a list of ports from a given range.
    e.g. with 100 threads
    i->
        0-10000
    o->
        [0, 1000], [1001, 2000], [2001, 3000], ...

    """
    port_ranges = port_range.split("-")
    port_segments = []

    segment_size = int(
        (int(port_ranges[1]) - int(port_ranges[0])) / MAX_WORKERS
    )  # (max - min)/workers

    for i in range(MAX_WORKERS):
        start = int(port_ranges[0]) + (segment_size * i)
        end = start + segment_size
        port_segments.append([start, end])
    return port_segments


def scan_port(ip_addr, port_segment):

    print(f"[~] Scanning {ip_addr} from {port_segment[0]} to {port_segment[1]}.")
    # Loop through the range in port segments
    for port in range(int(port_segment[0]), int(port_segment[1])):
        # Attempt a TCP IPv4 connection
        try:
            scan_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            scan_socket.settimeout(2)
            scan_socket.connect((ip_addr, port))
            print(f"[!] Port {port} is open")
        except:
            None


def main():
    parser = optparse.OptionParser("usage %prog " + "-H <target host> -r <port range>")
    parser.add_option("-H", dest="tgtHost", type="string", help="specify target host")
    parser.add_option(
        "-r",
        dest="tgtPort",
        type="string",
        help="specify target port[s] separated by comma",
    )
    (options, args) = parser.parse_args()

    if (options.tgtHost == None) | (options.tgtPort == None):
        print(parser.usage)
        sys.exit(0)

    ip_addr = options.tgtHost
    # Divide port range into segments
    port_segments = generate_port_segments(options.tgtPort)

    # Start timer
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        executor.map(scan_port, [ip_addr] * len(port_segments), port_segments)
    # End timer
    end_time = time.time()
    print(f"[=] Scan took {end_time - start_time} seconds to complete ")


if __name__ == "__main__":
    main()
