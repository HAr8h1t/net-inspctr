import concurrent.futures
import ipaddress
import platform
import socket
import subprocess
import sys

# Try importing psutil for advanced, cross-platform port and connection analysis
try:
    import psutil
except ImportError:
    print("[!] Missing 'psutil' library. Please install it using: pip install psutil")
    print("[*] Falling back to basic system commands for port listening.\n")
    psutil = None

# ANSI colors for high-end terminal formatting
class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

def print_header(title):
    print(f"\n{Colors.BOLD}{Colors.BLUE}[ {title.upper()} ]{Colors.RESET}")

def get_ip_info():
    """Gathers advanced IP configuration and active network interfaces."""
    print_header("Network Interface Information")
    try:
        hostname = socket.gethostname()
        print(f"{Colors.BOLD}Hostname:{Colors.RESET} {hostname}")
        print(f"{Colors.BOLD}OS System:{Colors.RESET} {platform.system()} {platform.release()}")
        
        if psutil:
            interfaces = psutil.net_if_addrs()
            for interface_name, interface_addresses in interfaces.items():
                for address in interface_addresses:
                    if address.family == socket.AF_INET:
                        print(f"  └─ {Colors.GREEN}{interface_name}{Colors.RESET}: {address.address} (Netmask: {address.netmask})")
        else:
            # Basic fallback
            local_ip = socket.gethostbyname(hostname)
            print(f"  └─ {Colors.GREEN}Primary IP{Colors.RESET}: {local_ip}")
    except Exception as e:
        print(f"{Colors.RED}Error gathering IP info: {e}{Colors.RESET}")

def advanced_ping():
    """Cross-platform ping with standard output parsing for response time."""
    target = input(f"\n{Colors.BOLD}Enter website or IP to ping: {Colors.RESET}").strip()
    if not target:
        print(f"{Colors.RED}Invalid target.{Colors.RESET}")
        return

    print_header(f"Ping Test → {target}")
    # Adjust flag based on operating system
    param = "-n" if platform.system().lower() == "windows" else "-c"
    
    try:
        # Run system ping cleanly without dumping raw text if it fails
        result = subprocess.run(
            ["ping", param, "4", target],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print(f"{Colors.GREEN}Successfully reached target!{Colors.RESET}")
            # Print just the summary statistics from the ping command output
            lines = result.stdout.strip().split('\n')
            for line in lines[-3:]: 
                print(f"  {line}")
        else:
            print(f"{Colors.RED}Ping failed. Target may be blocking ICMP requests or offline.{Colors.RESET}")
    except subprocess.TimeoutExpired:
        print(f"{Colors.RED}Ping timed out after 10 seconds.{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}Error executing ping: {e}{Colors.RESET}")

def list_ports():
    """Lists listening processes, ports, and associated PIDs cross-platform."""
    print_header("Active Listening Ports")
    
    if psutil:
        print(f"{Colors.BOLD}{'Proto':<6}{'Local Address':<25}{'Status':<15}{'PID':<10}{'Process Name'}{Colors.RESET}")
        print("-" * 70)
        try:
            connections = psutil.net_connections(kind='inet')
            listening_found = False
            for conn in connections:
                if conn.status == psutil.CONN_LISTEN:
                    listening_found = True
                    proto = "TCP" if conn.type == socket.SOCK_STREAM else "UDP"
                    local_addr = f"{conn.laddr.ip}:{conn.laddr.port}"
                    pid = conn.pid if conn.pid else "N/A"
                    
                    # Fetch the process name associated with the PID
                    proc_name = "Unknown"
                    if conn.pid:
                        try:
                            proc_name = psutil.Process(conn.pid).name()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            proc_name = "Access Denied"
                            
                    print(f"{proto:<6}{local_addr:<25}{Colors.GREEN}{conn.status::<15}{Colors.RESET}{pid:<10}{proc_name}")
            if not listening_found:
                print("No active listening ports found.")
        except Exception as e:
            print(f"{Colors.RED}Error scanning connections: {e}{Colors.RESET}")
    else:
        # Fallback to system shell commands if psutil is not available
        current_os = platform.system().lower()
        try:
            if current_os == "windows":
                subprocess.run(["netstat", "-ano"], check=True)
            else:
                subprocess.run(["ss", "-tuln"], check=True)
        except Exception as e:
            print(f"{Colors.RED}Could not retrieve ports using system fallback: {e}{Colors.RESET}")

def advanced_dns_lookup():
    """Performs target resolution and standard validation testing."""
    domain = input(f"\n{Colors.BOLD}Enter domain for DNS lookup (e.g., google.com): {Colors.RESET}").strip()
    if not domain:
        print(f"{Colors.RED}Invalid domain.{Colors.RESET}")
        return

    print_header(f"DNS Records for {domain}")
    try:
        # Core IP resolution
        ip = socket.gethostbyname(domain)
        print(f"  └─ {Colors.GREEN}IPv4 Address{Colors.RESET} : {ip}")
        
        # Reverse DNS lookup attempt
        try:
            rev_name, _, _ = socket.gethostbyaddr(ip)
            print(f"  └─ {Colors.GREEN}Reverse DNS{Colors.RESET}  : {rev_name}")
        except socket.herror:
            print(f"  └─ {Colors.GREEN}Reverse DNS{Colors.RESET}  : No PTR record found")
            
    except socket.gaierror:
        print(f"{Colors.RED}DNS lookup failed. Check the domain spelling or network connection.{Colors.RESET}")

def scan_single_port(target, port):
    """Helper connection worker for the custom port scanner."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1.0) # 1-second timeout per port connection
            result = s.connect_ex((target, port))
            if result == 0:
                return port
    except Exception:
        pass
    return None

def multi_threaded_port_scanner():
    """An advanced, multi-threaded internal TCP port scanner function."""
    print_header("Multi-Threaded Port Scanner")
    target = input(f"{Colors.BOLD}Enter target IP or Domain to scan: {Colors.RESET}").strip()
    if not target:
        return
    
    # Resolve target domain to IP if necessary
    try:
        target_ip = socket.gethostbyname(target)
    except socket.gaierror:
        print(f"{Colors.RED}Invalid target host profile.{Colors.RESET}")
        return

    print(f"\n1. Scan standard structural ports (1-1024)\n2. Scan a custom specific port range")
    range_choice = input(f"{Colors.BOLD}Choose range option (1-2): {Colors.RESET}").strip()
    
    if range_choice == "2":
        try:
            start_port = int(input("Start port: "))
            end_port = int(input("End port: "))
        except ValueError:
            print(f"{Colors.RED}Invalid numeric bounds.{Colors.RESET}")
            return
    else:
        start_port, end_port = 1, 1024

    print(f"\n[*] Scanning {Colors.YELLOW}{target_ip}{Colors.RESET} from port {start_port} to {end_port}...")
    open_ports = []
    
    # Leverage concurrent threads for lightning-fast port scanning
    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
        futures = [executor.submit(scan_single_port, target_ip, port) for port in range(start_port, end_port + 1)]
        for future in concurrent.futures.as_completed(futures):
            port_res = future.result()
            if port_res:
                open_ports.append(port_res)
                print(f"  [{Colors.GREEN}OPEN{Colors.RESET}] Port {Colors.BOLD}{port_res}{Colors.RESET} is listening")

    print(f"\n{Colors.BLUE}[*] Scan finished.{Colors.RESET} Found {len(open_ports)} open port(s).")

def show_menu():
    print(f"""
{Colors.BLUE}==============================================
    ADVANCED NETWORK INSPECTOR v2.0
=============================================={Colors.RESET}
 {Colors.GREEN}1.{Colors.RESET} Show Interface & IP configurations
 {Colors.GREEN}2.{Colors.RESET} Run Ping analysis (Cross-Platform)
 {Colors.GREEN}3.{Colors.RESET} View Active Listening Ports & Process PIDs
 {Colors.GREEN}4.{Colors.RESET} Run Domain DNS & Reverse Pointer Lookups
 {Colors.GREEN}5.{Colors.RESET} Multi-Threaded Target Port Scanner {Colors.YELLOW}(New){Colors.RESET}
 {Colors.RED}6.{Colors.RESET} Exit Inspector
""")

def main():
    # Windows fix to ensure ANSI color coding displays properly in Command Prompt/PowerShell
    if platform.system().lower() == "windows":
        import os
        os.system('color')

    while True:
        show_menu()
        choice = input(f"{Colors.BOLD}Select an operation (1-6): {Colors.RESET}").strip()

        if choice == "1":
            get_ip_info()
        elif choice == "2":
            advanced_ping()
        elif choice == "3":
            list_ports()
        elif choice == "4":
            advanced_dns_lookup()
        elif choice == "5":
            multi_threaded_port_scanner()
        elif choice == "6":
            print(f"\n{Colors.YELLOW}Shutting down Net Inspector. Safe travels! 👋{Colors.RESET}\n")
            sys.exit(0)
        else:
            print(f"{Colors.RED}Invalid entry. Please pick a number from 1 to 6.{Colors.RESET}")

if __name__ == "__main__":
    main()

