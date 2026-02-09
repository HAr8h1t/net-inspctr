import socket
import subprocess
import platform

def get_ip_info():
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        print("\n[ IP INFORMATION ]")
        print(f"Hostname : {hostname}")
        print(f"Local IP : {ip}")
    except Exception as e:
        print("Error getting IP info:", e)

def ping_test():
    target = input("\nEnter website or IP to ping: ").strip()
    if not target:
        print("Invalid target.")
        return

    print(f"\n[ PING TEST → {target} ]")
    try:
        subprocess.run(
            ["ping", "-c", "4", target],
            check=True
        )
    except subprocess.CalledProcessError:
        print("Ping failed. Check internet or target.")

def list_ports():
    print("\n[ LISTENING PORTS ]")
    try:
        subprocess.run(["ss", "-tuln"])
    except FileNotFoundError:
        print("Command not found (Linux only).")

def dns_lookup():
    domain = input("\nEnter domain for DNS lookup: ").strip()
    if not domain:
        print("Invalid domain.")
        return

    try:
        ip = socket.gethostbyname(domain)
        print(f"{domain} → {ip}")
    except socket.gaierror:
        print("DNS lookup failed.")

def show_menu():
    print("""
==============================
   NETWORK TOOL (Python)
==============================
1. Show IP info
2. Ping a host
3. List listening ports
4. DNS lookup
5. Exit
""")

while True:
    show_menu()
    choice = input("Choose an option (1-5): ").strip()

    if choice == "1":
        get_ip_info()
    elif choice == "2":
        ping_test()
    elif choice == "3":
        list_ports()
    elif choice == "4":
        dns_lookup()
    elif choice == "5":
        print("Exiting... 👋")
        break
    else:
        print("Invalid choice.")

