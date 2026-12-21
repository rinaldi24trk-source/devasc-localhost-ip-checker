
import json
import getpass
import urllib.request
import urllib.error

API_URL = "https://webexapis.com/v1/rooms?max=100"


def main():
    print("=== WEBEX ROOM ID FINDER ===")

    token = getpass.getpass("Masukkan Bot Access Token: ")

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    request = urllib.request.Request(
        API_URL,
        headers=headers,
        method="GET"
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))

        rooms = data.get("items", [])

        print("\nDaftar Space yang dapat diakses bot:")

        for room in rooms:
            print(f"\nNama Space : {room.get('title')}")
            print(f"Room ID    : {room.get('id')}")

    except urllib.error.HTTPError as error:
        print(f"HTTP Error: {error.code}")
        print(error.read().decode("utf-8", errors="replace"))

    except Exception as error:
        print(f"Terjadi kesalahan: {error}")


if __name__ == "__main__":
    main()
