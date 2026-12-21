import ipaddress
import json
from pathlib import Path
import socket
import ssl
import urllib.error


def validate_ipv4_and_mask(ip, netmask):
    """Memvalidasi alamat IPv4 dan subnet mask dotted-decimal."""
    if not isinstance(ip, str) or not ip.strip():
        raise ValueError("Alamat IPv4 tidak boleh kosong.")
    if not isinstance(netmask, str) or not netmask.strip():
        raise ValueError("Netmask tidak boleh kosong.")

    ip_clean = ip.strip()
    mask_clean = netmask.strip()

    if "/" in ip_clean:
        raise ValueError("Gunakan alamat IPv4 saja tanpa CIDR pada field 'ip'.")

    ipaddress.IPv4Address(ip_clean)
    if "." not in mask_clean:
        raise ValueError("Gunakan subnet mask dotted-decimal (mis. 255.255.255.0).")

    ipaddress.IPv4Interface(f"{ip_clean}/{mask_clean}")
    return ip_clean, mask_clean


def validate_loopback_payload(payload):
    """Memvalidasi struktur payload JSON sesuai schema ietf-interfaces."""
    if not isinstance(payload, dict) or "ietf-interfaces:interface" not in payload:
        raise ValueError("Root key 'ietf-interfaces:interface' tidak ditemukan.")

    iface = payload["ietf-interfaces:interface"]
    if not isinstance(iface, dict):
        raise ValueError("Nilai 'ietf-interfaces:interface' harus berupa objek JSON.")

    for key in ("name", "type", "enabled"):
        if key not in iface:
            raise ValueError(f"Field wajib '{key}' belum ada pada payload.")

    name = iface["name"]
    if not isinstance(name, str) or not name.startswith("Loopback") or not name[8:].isdigit():
        raise ValueError(
            "Nama interface harus berformat 'Loopback<angka>' (contoh: Loopback99)."
        )

    if iface["type"] != "iana-if-type:softwareLoopback":
        raise ValueError(
            "Field 'type' untuk Loopback harus 'iana-if-type:softwareLoopback'."
        )

    if not isinstance(iface["enabled"], bool):
        raise ValueError("Field 'enabled' harus bertipe boolean (true/false).")

    ipv4_cfg = iface.get("ietf-ip:ipv4")
    if ipv4_cfg is not None:
        addresses = ipv4_cfg.get("address") if isinstance(ipv4_cfg, dict) else None
        if not isinstance(addresses, list) or len(addresses) == 0:
            raise ValueError("'ietf-ip:ipv4.address' harus berisi minimal satu objek IP.")
        for entry in addresses:
            if not isinstance(entry, dict) or "ip" not in entry or "netmask" not in entry:
                raise ValueError("Setiap entri IPv4 wajib memiliki 'ip' dan 'netmask'.")
            validate_ipv4_and_mask(entry["ip"], entry["netmask"])

    return payload


def load_and_validate_payload(filepath):
    """Membaca file JSON payload YANG dan langsung memvalidasinya."""
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            payload = json.load(file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"File payload tidak ditemukan: {filepath}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Format JSON tidak valid di '{filepath}': {exc.msg} (baris {exc.lineno})."
        ) from exc

    return validate_loopback_payload(payload)


def handle_restconf_status(status_code, response_text=""):
    """Mengembalikan (sukses, pesan) berdasarkan status HTTP RESTCONF."""
    if status_code in (200, 201, 204):
        return True, f"Perubahan RESTCONF berhasil diterapkan (HTTP {status_code})."

    messages = {
        400: "Bad Request: format payload atau sintaks RESTCONF tidak valid.",
        401: "Unauthorized: username/password RESTCONF salah.",
        403: "Forbidden: akun tidak memiliki izin untuk mengubah konfigurasi.",
        404: "Not Found: endpoint atau interface/model YANG tidak ditemukan.",
        409: "Conflict: konfigurasi bentrok dengan kondisi running-config saat ini.",
        415: "Unsupported Media Type: pastikan header 'application/yang-data+json'.",
        422: "Unprocessable Entity: nilai data melanggar aturan schema YANG.",
    }
    detail = messages.get(
        status_code,
        f"Error server perangkat atau status tidak terduga (HTTP {status_code}).",
    )
    if response_text:
        detail += f" Detail: {response_text[:200]}"
    return False, detail


def handle_webex_status(status_code, response_text=""):
    """Mengembalikan (sukses, pesan) berdasarkan status HTTP Webex Teams API."""
    if status_code in (200, 201, 204):
        return True, f"Notifikasi Webex Teams terkirim (HTTP {status_code})."

    messages = {
        400: "Bad Request: format JSON pesan Webex atau parameter tidak valid.",
        401: "Unauthorized: token Bearer Webex salah atau sudah kedaluwarsa.",
        403: "Forbidden: bot/akun tidak memiliki akses ke room Webex tujuan.",
        404: "Not Found: roomId Webex tidak ditemukan.",
        429: "Too Many Requests: melebihi batas rate limit Webex API, coba lagi nanti.",
    }
    detail = messages.get(
        status_code,
        f"Gagal mengirim notifikasi Webex Teams (HTTP {status_code}).",
    )
    if response_text:
        detail += f" Detail: {response_text[:200]}"
    return False, detail


def handle_connection_error(exc, service="RESTCONF"):
    """Menangani error koneksi/SSL/timeout untuk urllib maupun requests."""
    exc_name = type(exc).__name__

    if isinstance(exc, urllib.error.HTTPError):
        body = exc.read().decode("utf-8", errors="ignore")
        if service.upper() == "WEBEX":
            return handle_webex_status(exc.code, body)
        return handle_restconf_status(exc.code, body)

    if isinstance(exc, (TimeoutError, socket.timeout)) or exc_name in (
        "Timeout",
        "ConnectTimeout",
        "ReadTimeout",
    ):
        return False, f"Koneksi ke {service} timeout. Periksa jaringan/IP perangkat."

    if isinstance(exc, ssl.SSLError) or exc_name == "SSLError":
        return False, (
            f"Kendala sertifikat SSL/TLS saat menghubungi {service}. "
            "Periksa konfigurasi verifikasi sertifikat lab."
        )

    if isinstance(exc, urllib.error.URLError) or exc_name == "ConnectionError":
        return False, f"Tidak dapat terhubung ke layanan {service}: {exc}"

    return False, f"Terjadi error tak terduga pada {service}: {exc}"


if __name__ == "__main__":
    print("=== Uji Lokal Modul error_handling.py ===")

    payload_path = Path(__file__).resolve().parent / "loopback_payload.json"
    try:
        valid_data = load_and_validate_payload(payload_path)
        print("[PASS] Payload valid:", valid_data["ietf-interfaces:interface"]["name"])
    except Exception as err:
        print("[FAIL] Uji payload valid:", err)

    invalid_samples = [
        ("IP salah", {
            "ietf-interfaces:interface": {
                "name": "Loopback99",
                "type": "iana-if-type:softwareLoopback",
                "enabled": True,
                "ietf-ip:ipv4": {"address": [{"ip": "999.1.1.1", "netmask": "255.255.255.0"}]},
            }
        }),
        ("Nama interface salah", {
            "ietf-interfaces:interface": {
                "name": "GigabitEthernet1",
                "type": "iana-if-type:softwareLoopback",
                "enabled": True,
            }
        }),
    ]
    for label, sample in invalid_samples:
        try:
            validate_loopback_payload(sample)
            print(f"[FAIL] {label} seharusnya ditolak.")
        except ValueError as err:
            print(f"[PASS] {label} tertangkap -> {err}")

    print("[INFO] RESTCONF 201:", handle_restconf_status(201))
    print("[INFO] RESTCONF 401:", handle_restconf_status(401))
    print("[INFO] Webex 404:", handle_webex_status(404))
