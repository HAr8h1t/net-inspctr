# Network Inspector 🛜

A Linux-based Python networking utility that provides basic network inspection features such as IP information, ping testing, port listing, and DNS lookup.

> ⚠️ Educational and defensive use only.

---

## 🚀 Features

- Show local hostname and IP address
- Ping any domain or IP
- List listening TCP/UDP ports (using `ss`)
- DNS lookup for domains
- Menu-driven CLI interface

---

## 🧰 Requirements

- Linux (tested on Ubuntu / WSL)
- Python 3.10+
- `ss` command available (iproute2)

---

## 📦 Setup

```bash
git clone git@github.com:HAr8h1t/network-inspector.git
cd network-inspector
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 inspector.py



