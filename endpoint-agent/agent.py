
import platform
import socket
import requests
from getpass import getpass

SERVER_URL = "http://127.0.0.1:8000"


def collect_device_information():

    hostname = socket.gethostname()

    try:
        ip_address = socket.gethostbyname(hostname)
    except socket.gaierror:
        ip_address = "127.0.0.1"

    return {
        "hostname": hostname,
        "ip_address": ip_address,
        "operating_system": platform.system(),
        "device_type": "Workstation",
        "description": platform.platform()
    }


def authenticate_admin():

    print("\n===== AEGIS-X ADMIN LOGIN =====")

    username = input("Admin username: ").strip()
    password = getpass("Admin password: ")

    try:
        response = requests.post(
            f"{SERVER_URL}/api/auth/login",
            data={
                "username": username,
                "password": password
            },
            timeout=10
        )

        response.raise_for_status()

        token = response.json()["access_token"]

        print("\nAdmin authentication successful!")

        return token

    except requests.RequestException as error:

        print("\nAuthentication failed:", error)

        if error.response is not None:
            print("Server response:", error.response.text)

        return None


def register_device(token, device_information):

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.post(
            f"{SERVER_URL}/api/devices/",
            json=device_information,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()

        print("\n================================")
        print("DEVICE REGISTERED SUCCESSFULLY")
        print("================================")

        print(response.json())

    except requests.RequestException as error:

        print("\nDevice registration failed:", error)

        if error.response is not None:
            print("Server response:", error.response.text)


def main():

    print("\n================================")
    print("      AEGIS-X ENDPOINT AGENT")
    print("================================")

    device = collect_device_information()

    print("\nDetected endpoint:")
    for key, value in device.items():
        print(f"{key}: {value}")

    token = authenticate_admin()

    if token:
        register_device(token, device)


if __name__ == "__main__":
    main()
