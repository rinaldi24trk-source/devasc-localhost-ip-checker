import csv
import ipaddress
import json
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def validate_ip(ip):
    """
    Memvalidasi apakah input merupakan alamat IPv4 atau IPv6 yang valid.
    Mengembalikan objek ipaddress.IPv4Address / IPv6Address jika valid,
    atau memunculkan ValueError jika kosong / format tidak sesuai.
    """
    cleaned = ip.strip()
    if not cleaned:
        raise ValueError("Alamat IP tidak boleh kosong.")
    return ipaddress.ip_address(cleaned)


def build_cli_output(ip_obj, data):
    """
    Menyusun tampilan teks CLI yang rapi berdasarkan objek IP dan respons API.
    """
    lines = [
        "\n========== IP INFORMATION ==========",
        f"IP Address : {data.get('ip', str(ip_obj))}",
        f"IP Version : IPv{ip_obj.version}",
        f"City       : {data.get('city') or '-'}",
        f"Region     : {data.get('region') or '-'}",
        f"Country    : {data.get('country') or '-'}",
        f"ISP        : {data.get('connection', {}).get('isp') or '-'}",
        "====================================",
    ]
    return "\n".join(lines)


def build_export_record(ip_obj, data):
    """
    Menyiapkan data terstruktur (dictionary) untuk keperluan export JSON atau CSV.
    """
    return {
        "ip": data.get("ip", str(ip_obj)),
        "version": f"IPv{ip_obj.version}",
        "city": data.get("city") or "-",
        "region": data.get("region") or "-",
        "country": data.get("country") or "-",
        "isp": data.get("connection", {}).get("isp") or "-",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def export_to_json(record, filename="ip_lookup_result.json"):
    """
    Menyimpan hasil pengecekan IP ke file JSON lokal.
    """
    with open(filename, "w", encoding="utf-8") as json_file:
        json.dump(record, json_file, indent=4, ensure_ascii=False)
    return filename


def export_to_csv(record, filename="ip_lookup_result.csv"):
    """
    Menyimpan hasil pengecekan IP ke file CSV lokal.
    """
    fieldnames = ["ip", "version", "city", "region", "country", "isp", "checked_at"]
    with open(filename, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(record)
    return filename


def prompt_export(ip_obj, data):
    """
    Menampilkan opsi export hasil ke JSON atau CSV di terminal CLI.
    """
    choice = input("Export hasil ke file? (json / csv / n): ").strip().lower()
    record = build_export_record(ip_obj, data)

    if choice == "json":
        saved_path = export_to_json(record)
        print(f"Hasil berhasil di-export ke '{saved_path}'.")
    elif choice == "csv":
        saved_path = export_to_csv(record)
        print(f"Hasil berhasil di-export ke '{saved_path}'.")
    else:
        print("Export dilewati.")


def check_ip(ip):
    """
    Memvalidasi IP, mengambil informasi dari API, menampilkan output CLI,
    dan menawarkan export ke JSON/CSV.
    """
    try:
        # Validasi format alamat IPv4 / IPv6
        ip_obj = validate_ip(ip)

        # Mengambil data dari API
        url = f"https://ipwho.is/{ip_obj}"

        with urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        if not data.get("success"):
            print("\nGagal mengambil informasi IP.")
            print("Pesan:", data.get("message", "Unknown error"))
            return

        # Menampilkan hasil yang diformat di CLI
        print(build_cli_output(ip_obj, data))

        # Menawarkan export hasil ke JSON atau CSV
        prompt_export(ip_obj, data)

    except ValueError as e:
        pesan = str(e) if str(e) else "Format alamat IP tidak valid."
        print(f"\nError: {pesan}")

    except HTTPError as e:
        print(f"\nHTTP Error: {e.code}")

    except URLError:
        print("\nError: Tidak dapat terhubung ke API.")

    except TimeoutError:
        print("\nError: Koneksi ke API mengalami timeout.")

    except Exception as e:
        print(f"\nTerjadi kesalahan: {e}")


def main():
    """
    Titik masuk utama aplikasi CLI IPv4 / IPv6 Address Checker.
    """
    print("====================================")
    print("       IPv4 / IPv6 ADDRESS CHECKER")
    print("====================================")

    ip = input("Masukkan alamat IP: ").strip()

    check_ip(ip)


if __name__ == "__main__":
    main()