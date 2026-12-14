
import json
import ipaddress
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

def validate_ip(ip):
    """Memvalidasi alamat IPv4 atau IPv6."""
    return ipaddress.ip_address(ip)

def check_ip(ip):
    try:
        # Validasi alamat IP
        ip_obj = validate_ip(ip)

        # Mengambil data dari API
        url = f"https://ipwho.is/{ip_obj}"

        with urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        if not data.get("success"):
            print("\nGagal mengambil informasi IP.")
            print("Pesan:", data.get("message", "Unknown error"))
            return

        # Menampilkan hasil
        print("\n========== IP INFORMATION ==========")
        print("IP Address :", data.get("ip", "-"))
        print("IP Version :", ip_obj.version)
        print("City       :", data.get("city", "-"))
        print("Region     :", data.get("region", "-"))
        print("Country    :", data.get("country", "-"))
        print("ISP        :", data.get("connection", {}).get("isp", "-"))
        print("====================================")

    except ValueError:
        print("\nError: Format alamat IP tidak valid.")

    except HTTPError as e:
        print(f"\nHTTP Error: {e.code}")

    except URLError:
        print("\nError: Tidak dapat terhubung ke API.")

    except TimeoutError:
        print("\nError: Koneksi ke API mengalami timeout.")

    except Exception as e:
        print(f"\nTerjadi kesalahan: {e}")


def main():
    print("====================================")
    print("       IPv4 / IPv6 ADDRESS CHECKER")
    print("====================================")

    ip = input("Masukkan alamat IP: ").strip()

    check_ip(ip)


if __name__ == "__main__":
    main()
