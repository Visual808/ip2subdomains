# ip2subdomains

A Python-based subdomain enumeration tool that uses multiple reconnaissance techniques to discover subdomains for a given domain. This tool is designed for legitimate security testing, bug bounty hunting, and infrastructure assessment.

## Features

- **DNS Brute Force**: Tests common subdomain names using multithreaded DNS queries
- **Zone Transfer Attempts**: Tries DNS zone transfers on target name servers
- **Certificate Transparency**: Queries Certificate Transparency logs for historical subdomain data
- **Reverse DNS Lookup**: Performs reverse DNS queries on the main domain's IP addresses
- **Multi-threaded Processing**: Fast enumeration using configurable thread pools
- **Output Flexibility**: Console output with optional file export
- **Comprehensive Wordlist**: Built-in list of common subdomain patterns

## Installation

### Prerequisites

- Python 3.6 or higher
- pip package manager

### Dependencies

Install required Python packages:

```bash
pip install dnspython requests
```

Or using requirements.txt:

```bash
pip install -r requirements.txt
```

### Download

Clone or download the script:

```bash
# If using git
git clone <repository-url>
cd subdomain-enumeration

# Or download subdomain_enum.py directly
```

## Usage

### Basic Syntax

```bash
python subdomain_enum.py -d <domain> [-o <output_file>] [-t <threads>]
```

### Required Arguments

- `-d, --domain`: Target domain to enumerate subdomains for

### Optional Arguments

- `-o, --output`: Output file path to save discovered subdomains
- `-t, --threads`: Number of threads for DNS brute force (default: 50)

### Examples

#### Basic enumeration
```bash
python subdomain_enum.py -d example.com
```

#### Save results to file
```bash
python subdomain_enum.py -d example.com -o subdomains.txt
```

#### Use custom thread count for faster scanning
```bash
python subdomain_enum.py -d example.com -o results.txt -t 100
```

#### Scan subdomain of a full URL
```bash
python subdomain_enum.py -d https://example.com -o output.txt
```

## Sample Output

```
[*] Target domain: example.com
[*] Using 50 threads
[*] Starting subdomain enumeration for example.com
[*] Attempting zone transfer for example.com
[-] Zone transfer failed: [Errno -2] Name or service not known
[*] Starting DNS brute force for example.com
[+] Found: www.example.com
[+] Found: mail.example.com
[+] Found: ftp.example.com
[*] Checking certificate transparency logs for example.com
[+] Found: api.example.com
[+] Found: dev.example.com
[*] Performing reverse DNS lookup for example.com

[*] Enumeration completed in 15.32 seconds
[*] Found 5 subdomains
[*] Results saved to subdomains.txt

[*] Found subdomains:
  api.example.com
  dev.example.com
  ftp.example.com
  mail.example.com
  www.example.com
```

## Enumeration Techniques

### 1. DNS Brute Force
- Tests a comprehensive list of common subdomain names
- Uses multithreaded DNS queries for efficiency
- Includes subdomains for web services, email, FTP, development, and infrastructure

### 2. DNS Zone Transfer
- Attempts AXFR requests against discovered name servers
- Often restricted but can reveal complete zone information when successful
- Fastest method when available

### 3. Certificate Transparency Logs
- Queries crt.sh database for SSL/TLS certificates
- Reveals historical subdomains that may no longer be in DNS
- Useful for finding development and staging environments

### 4. Reverse DNS Lookup
- Performs PTR record queries on the main domain's IP addresses
- Can discover additional hostnames pointing to the same infrastructure

## Configuration

### Thread Tuning
- Default: 50 threads
- Increase for faster scanning: `-t 100` or `-t 200`
- Decrease if experiencing timeouts: `-t 20` or `-t 10`

### Timeout Settings
- DNS queries timeout after standard resolver limits
- Certificate transparency queries timeout after 10 seconds
- Adjust in source code if needed for slower connections

## Output Formats

### Console Output
- Real-time discovery notifications
- Summary statistics
- Complete sorted subdomain list

### File Output
- One subdomain per line
- Sorted alphabetically
- Plain text format suitable for further processing

## Legal and Ethical Considerations

⚠️ **Important**: This tool should only be used for:
- Authorized security testing
- Bug bounty programs with proper scope
- Your own domains and infrastructure
- Educational purposes in controlled environments

**Do not use this tool against domains you do not own or have explicit permission to test.**

## Troubleshooting

### Common Issues

#### DNS Resolution Errors
```
[Errno -2] Name or service not known
```
- Check internet connectivity
- Verify domain name spelling
- Try using public DNS servers (8.8.8.8, 1.1.1.1)

#### Rate Limiting
```
Timeout errors or slow responses
```
- Reduce thread count: `-t 20`
- Add delays between requests
- Use VPN if IP-based limiting

#### Permission Errors
```
Permission denied when saving file
```
- Check file path permissions
- Use absolute paths
- Run with appropriate user privileges

### Performance Tips

1. **Optimal Thread Count**: Start with 50 threads and adjust based on your network
2. **Network Quality**: Slower connections benefit from fewer threads
3. **Target Response**: Some domains respond better to lower request rates
4. **Firewall Rules**: Corporate firewalls may block high-frequency DNS requests

## Contributing

Contributions are welcome! Areas for improvement:
- Additional enumeration techniques
- Expanded subdomain wordlists
- Output format options (JSON, CSV)
- Integration with other security tools
- Performance optimizations

## License

This tool is provided for educational and authorized testing purposes only. Users are responsible for complying with applicable laws and regulations.

## Changelog

### Version 1.0
- Initial release
- DNS brute force enumeration
- Certificate transparency integration
- Zone transfer attempts
- Reverse DNS lookup
- Multi-threaded processing
- File output support

## Support

For issues, questions, or feature requests, please:
1. Check the troubleshooting section
2. Review existing issues
3. Create a detailed bug report with:
   - Python version
   - Operating system
   - Complete error messages
   - Steps to reproduce
