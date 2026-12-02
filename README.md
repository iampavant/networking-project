<<<<<<< HEAD
# networking-project
A beginner-friendly network health dashboard built with Flask and SQLite to check manually added IPv4 devices using ping, display their status and response time, and store check history.
# NetWatch — Network Health Dashboard

NetWatch is a simple web application built with Python, Flask, and SQLite. It lets users add IPv4 devices, check their reachability using ping, view response status and response time, and review previous checks.

## Tech Stack
- Python and Flask
- SQLite
- HTML5 and CSS3
- Python `subprocess` and system `ping`

## Features
- Add and remove devices by name and IPv4 address
- Check device reachability
- Display online/offline status and response time
- Store and view check history
- Basic networking notes

This is a learning project. It checks only devices manually added by the user; ping results may be affected by firewall or network settings.
=======
# NetWatch — Network Health Dashboard

A beginner-friendly networking project built with Flask, SQLite, HTML, CSS, and a small amount of JavaScript-free form handling.

## Features
- Add manually selected IPv4 devices
- Check reachability using one ping
- Store devices and check history in SQLite
- View recent status and response time
- Networking notes for IP, TCP/IP, ICMP ping, DNS, DHCP, MAC, TCP/UDP, and troubleshooting

## Run on Windows
1. Install Python 3.10 or newer.
2. Open Command Prompt in this folder.
3. Create and activate a virtual environment:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   ```
4. Install dependencies:
   ```bat
   pip install -r requirements.txt
   ```
5. Start:
   ```bat
   python app.py
   ```
6. Open `http://127.0.0.1:5000`.

The SQLite database `network.db` is created automatically.

## Safety and limitations
Only check devices you own or are authorized to monitor. The app does not scan networks or discover devices automatically. Ping can be blocked by firewalls, so “Offline” means no ping reply was received, not definitive proof that a device is powered off. This is a learning/demo project, not production monitoring software.
>>>>>>> d9088bd (Initial commit: NetWatch network health dashboard)
