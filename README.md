# IPv4/IPv6 Address Checker Application

A collaborative Python CLI application developed by **Team Localhost** for the Cisco DEVASC Project (Activity 3 & Activity 4). This application uses a public REST API (`ipapi.co`) to retrieve and display detailed information about IPv4 and IPv6 addresses.

## Team Members (Team Localhost)
| Role | Name | Focus Area |
| :--- | :--- | :--- |
| **Facilitator / Scrum Leader** | Muhammad Ramadhan Az Zikri | Core API Integration, Unit Testing, CI/CD Pipeline |
| **Recorder** | Rinaldi Maulana | System Flowchart (draw.io), Documentation, Project Backlog |
| **Member** | Nassywa Aqilla Dharma | CLI Interface, Input Validation, Backlog Features |

## Core Features (Activity 3)
- Retrieve public IPv4/IPv6 address details via REST API.
- Display IP version, city, region, country, and ISP/Organization.
- Clean CLI output formatting with basic error handling for invalid IP inputs.

## Project Backlog / Future Enhancements (Activity 4)
- [ ] Add automated input validation for IPv4 and IPv6 formats.
- [ ] Export IP lookup results to a local JSON or CSV file.
- [ ] Implement automated unit tests using Python `unittest`.
- [ ] Set up a CI/CD pipeline using GitHub Actions to run tests automatically on every push/PR.

## Tech Stack
- **Language:** Python 3
- **API:** `ipapi.co` (REST API)
- **Libraries:** `requests`, `unittest`
- **Version Control & CI/CD:** GitHub & GitHub Actions

## How to Run
```bash
# Clone the repository
git clone [https://github.com/rinaldi24trk-source/devasc-localhost-ip-checker.git](https://github.com/rinaldi24trk-source/devasc-localhost-ip-checker.git)
cd devasc-localhost-ip-checker

# Install dependencies
pip install requests

# Run the application
python app.py
