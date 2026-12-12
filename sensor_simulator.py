import os
import json
import random
import time

from datetime import datetime, timezone
from azure.iot.device import IoTHubDeviceClient, Message
from dotenv import load_dotenv

load_dotenv()

SEND_INTERVAL = int(os.getenv("SEND_INTERVAL", "10"))

# Configuration for the three sensor locations
SENSORS = [
    {
        "deviceId": "dows-lake",
        "location": "Dow's Lake",
        "connectionString": os.getenv(
            "DOWS_LAKE_CONNECTION_STRING"
        ),
        "iceThickness": 35,
        "surfaceTemperature": -5,
        "snowAccumulation": 2,
        "externalTemperature": -10
    },
    {
        "deviceId": "fifth-avenue",
        "location": "Fifth Avenue",
        "connectionString": os.getenv(
            "FIFTH_AVENUE_CONNECTION_STRING"
        ),
        "iceThickness": 27,
        "surfaceTemperature": -1,
        "snowAccumulation": 4,
        "externalTemperature": -7
    },
    {
        "deviceId": "nac",
        "location": "NAC",
        "connectionString": os.getenv(
            "NAC_CONNECTION_STRING"
        ),
        "iceThickness": 22,
        "surfaceTemperature": 1,
        "snowAccumulation": 6,
        "externalTemperature": -3
    }
]


def generate_reading(sensor):
    """Generate a simulated sensor reading."""

    return {
        "deviceId": sensor["deviceId"],
        "location": sensor["location"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "iceThickness": round(
            sensor["iceThickness"] + random.uniform(-1, 1), 2
        ),
        "surfaceTemperature": round(
            sensor["surfaceTemperature"] + random.uniform(-0.5, 0.5), 2
        ),
        "snowAccumulation": round(
            max(0, sensor["snowAccumulation"] + random.uniform(-0.5, 0.5)), 2
        ),
        "externalTemperature": round(
            sensor["externalTemperature"] + random.uniform(-1, 1), 2
        )
    }


def main():
    clients = []

    try:
        # Connect each simulated device to IoT Hub
        for sensor in SENSORS:
            if not sensor["connectionString"]:
                raise ValueError(
                    f"Missing connection string: {sensor['deviceId']}"
                )

            client = IoTHubDeviceClient.create_from_connection_string(
                sensor["connectionString"]
            )

            clients.append((sensor, client))
            client.connect()

            print(f"Connected: {sensor['location']}")

        print("\nRideau Canal Sensor Simulator Started\n")

        # Continuously send sensor readings
        while True:
            for sensor, client in clients:
                reading = generate_reading(sensor)

                message = Message(json.dumps(reading))
                message.content_type = "application/json"
                message.content_encoding = "utf-8"

                client.send_message(message)

                print(f"Sent: {json.dumps(reading)}")

            time.sleep(SEND_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopping simulator...")

    finally:
        for sensor, client in clients:
            try:
                client.shutdown()
                print(f"Disconnected: {sensor['location']}")
            except Exception as error:
                print(f"Shutdown error: {error}")


if __name__ == "__main__":
    main()