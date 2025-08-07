#!/usr/bin/env python3
"""
Subdomain Enumeration Tool
Enumerates subdomains for a given domain using various techniques including:
- DNS brute force with common subdomain wordlist
- DNS zone transfer attempts
- Certificate transparency logs
- Search engine queries (limited)
"""

import argparse
import dns.resolver
import dns.zone
import dns.query
import requests
import threading
import time
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
import json

class SubdomainEnumerator:
    def __init__(self, domain, output_file=None, threads=50):
        self.domain = domain.lower()
        self.output_file = output_file
        self.threads = threads
        self.found_subdomains = set()
        self.lock = threading.Lock()
        
        # Common subdomain wordlist
        self.common_subdomains = [
            'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop', 'ns1', 'webdisk',
            'ns2', 'cpanel', 'whm', 'autodiscover', 'autoconfig', 'mx', 'email', 'imap',
            'pop3', 'help', 'support', 'forum', 'blog', 'shop', 'api', 'dev', 'test',
            'staging', 'admin', 'secure', 'vpn', 'cdn', 'files', 'download', 'app',
            'mobile', 'm', 'wap', 'portal', 'news', 'media', 'wiki', 'docs', 'demo',
            'beta', 'old', 'new', 'static', 'assets', 'img', 'images', 'video', 'videos',
            'upload', 'uploads', 'file', 'backup', 'db', 'database', 'sql', 'mysql',
            'oracle', 'postgres', 'web', 'http', 'https', 'ssl', 'remote', 'host',
            'server', 'srv', 'gateway', 'gw', 'firewall', 'fw', 'router', 'switch',
            'hub', 'nas', 'san', 'dhcp', 'tftp', 'ntp', 'ldap', 'ldaps', 'radius',
            'tacacs', 'syslog', 'monitor', 'stats', 'graph', 'grafana', 'kibana',
            'elastic', 'logstash', 'jenkins', 'bamboo', 'teamcity', 'build', 'ci',
            'git', 'svn', 'repo', 'repository', 'code', 'source', 'gitlab', 'github',
            'bitbucket', 'jira', 'confluence', 'redmine', 'trac', 'bugzilla', 'mantis'
        ]

    def log_subdomain(self, subdomain):
        """Thread-safe logging of found subdomains"""
        with self.lock:
            if subdomain not in self.found_subdomains:
                self.found_subdomains.add(subdomain)
                print(f"[+] Found: {subdomain}")

    def dns_lookup(self, subdomain):
        """Perform DNS lookup for a subdomain"""
        full_domain = f"{subdomain}.{self.domain}"
        try:
            answers = dns.resolver.resolve(full_domain, 'A')
            if answers:
                self.log_subdomain(full_domain)
                return full_domain
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.Timeout):
            pass
        except Exception as e:
            pass
        return None

    def brute_force_dns(self):
        """Brute force DNS with common subdomain names"""
        print(f"[*] Starting DNS brute force for {self.domain}")
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = [executor.submit(self.dns_lookup, sub) for sub in self.common_subdomains]
            
            for future in as_completed(futures):
                future.result()

    def zone_transfer(self):
        """Attempt DNS zone transfer"""
        print(f"[*] Attempting zone transfer for {self.domain}")
        try:
            # Get name servers
            ns_answers = dns.resolver.resolve(self.domain, 'NS')
            name_servers = [str(ns) for ns in ns_answers]
            
            for ns in name_servers:
                try:
                    zone = dns.zone.from_xfr(dns.query.xfr(ns, self.domain))
                    for name, node in zone.nodes.items():
                        subdomain = f"{name}.{self.domain}"
                        if subdomain != self.domain:
                            self.log_subdomain(subdomain)
                    print(f"[+] Zone transfer successful from {ns}")
                    return True
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"[-] Zone transfer failed: {e}")
        return False

    def certificate_transparency(self):
        """Query certificate transparency logs"""
        print(f"[*] Checking certificate transparency logs for {self.domain}")
        try:
            url = f"https://crt.sh/?q=%.{self.domain}&output=json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                certificates = response.json()
                for cert in certificates:
                    if 'name_value' in cert:
                        names = cert['name_value'].split('\n')
                        for name in names:
                            name = name.strip().lower()
                            if name.endswith(f".{self.domain}") and name != self.domain:
                                # Remove wildcard prefix if present
                                if name.startswith('*.'):
                                    name = name[2:]
                                self.log_subdomain(name)
                                
        except Exception as e:
            print(f"[-] Certificate transparency lookup failed: {e}")

    def reverse_dns_lookup(self):
        """Attempt to find subdomains through reverse DNS of domain's IP"""
        print(f"[*] Performing reverse DNS lookup for {self.domain}")
        try:
            # Get IP of main domain
            answers = dns.resolver.resolve(self.domain, 'A')
            for answer in answers:
                ip = str(answer)
                try:
                    # Reverse lookup
                    reverse_name = dns.resolver.resolve_address(ip)
                    for rname in reverse_name:
                        hostname = str(rname).rstrip('.')
                        if hostname.endswith(f".{self.domain}") and hostname != self.domain:
                            self.log_subdomain(hostname)
                except Exception:
                    pass
        except Exception as e:
            print(f"[-] Reverse DNS lookup failed: {e}")

    def enumerate(self):
        """Main enumeration function"""
        print(f"[*] Starting subdomain enumeration for {self.domain}")
        print(f"[*] Using {self.threads} threads")
        
        start_time = time.time()
        
        # Try zone transfer first (fastest if it works)
        if not self.zone_transfer():
            # If zone transfer fails, use other methods
            self.brute_force_dns()
        
        # Always check certificate transparency
        self.certificate_transparency()
        
        # Reverse DNS lookup
        self.reverse_dns_lookup()
        
        end_time = time.time()
        
        print(f"\n[*] Enumeration completed in {end_time - start_time:.2f} seconds")
        print(f"[*] Found {len(self.found_subdomains)} subdomains")
        
        # Sort results
        sorted_subdomains = sorted(list(self.found_subdomains))
        
        # Output results
        if self.output_file:
            try:
                with open(self.output_file, 'w') as f:
                    for subdomain in sorted_subdomains:
                        f.write(f"{subdomain}\n")
                print(f"[*] Results saved to {self.output_file}")
            except Exception as e:
                print(f"[-] Error saving to file: {e}")
        
        # Print all found subdomains
        print("\n[*] Found subdomains:")
        for subdomain in sorted_subdomains:
            print(f"  {subdomain}")
        
        return sorted_subdomains

def main():
    parser = argparse.ArgumentParser(
        description="Subdomain enumeration tool using DNS and other sources",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python subdomain_enum.py -d example.com
  python subdomain_enum.py -d example.com -o subdomains.txt
  python subdomain_enum.py -d example.com -o results.txt -t 100
        """
    )
    
    parser.add_argument('-d', '--domain', required=True, 
                       help='Target domain to enumerate subdomains for')
    parser.add_argument('-o', '--output', 
                       help='Output file to save results')
    parser.add_argument('-t', '--threads', type=int, default=50,
                       help='Number of threads for DNS brute force (default: 50)')
    
    args = parser.parse_args()
    
    # Validate domain
    domain = args.domain.strip().lower()
    if domain.startswith('http://') or domain.startswith('https://'):
        domain = urlparse(domain).netloc
    
    print(f"[*] Target domain: {domain}")
    
    try:
        enumerator = SubdomainEnumerator(domain, args.output, args.threads)
        results = enumerator.enumerate()
        
        if results:
            print(f"\n[+] Successfully enumerated {len(results)} subdomains")
        else:
            print("\n[-] No subdomains found")
            
    except KeyboardInterrupt:
        print("\n[!] Enumeration interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[-] Error during enumeration: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
