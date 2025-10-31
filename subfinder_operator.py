import subprocess
import requests
import json
from colorama import Fore, Style, init

init(autoreset=True)

class SubdomainFinder:
    def __init__(self, domain):
        self.domain = domain
        self.subdomains = set()

    def run_command(self, command):
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            return result.stdout.splitlines()
        except subprocess.TimeoutExpired:
            return []

    def amass(self):
        print(Fore.CYAN + "\n[+] Using Amass...")
        cmd = f"amass enum -passive -d {self.domain}"
        self.subdomains.update(self.run_command(cmd))

    def subfinder(self):
        print(Fore.CYAN + "\n[+] Using Subfinder...")
        cmd = f"subfinder -silent -d {self.domain}"
        self.subdomains.update(self.run_command(cmd))

    def assetfinder(self):
        print(Fore.CYAN + "\n[+] Using Assetfinder...")
        cmd = f"assetfinder --subs-only {self.domain}"
        self.subdomains.update(self.run_command(cmd))

    def sublist3r(self):
        print(Fore.CYAN + "\n[+] Using Sublist3r...")
        cmd = f"sublist3r -d {self.domain} -o output.txt"
        self.run_command(cmd)
        try:
            with open("output.txt", "r") as file:
                self.subdomains.update(file.read().splitlines())
        except FileNotFoundError:
            pass

    def securitytrails(self, api_key):
        print(Fore.CYAN + "\n[+] Using SecurityTrails API...")
        url = f"https://api.securitytrails.com/v1/domain/{self.domain}/subdomains"
        headers = {"APIKEY": api_key}
        try:
            response = requests.get(url, headers=headers, timeout=30)
            data = response.json()
            self.subdomains.update(data["subdomains"])
        except requests.exceptions.Timeout:
            print(Fore.RED + "[!] SecurityTrails API timed out")

    def find_subdomains(self, api_key=None):
        self.amass()
        self.subfinder()
        self.assetfinder()
        self.sublist3r()
        if api_key:
            self.securitytrails(api_key)
        return sorted(list(self.subdomains))

def main():
    domain = input(Fore.GREEN + "[?] Enter the target domain: ")
    api_key = input(Fore.YELLOW + "[?] Enter your SecurityTrails API key (optional): ")
    finder = SubdomainFinder(domain)
    print(Fore.BLUE + f"\n[*] Finding subdomains for {domain}...")
    subdomains = finder.find_subdomains(api_key)
    print(Fore.GREEN + f"\n[+] Found {len(subdomains)} unique subdomains for {domain}:")
    for subdomain in subdomains:
        print(Fore.WHITE + subdomain)

if __name__ == "__main__":
    main()
