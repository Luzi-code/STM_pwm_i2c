
import serial

ser = serial.Serial("COM14", 921600, timeout=0.1)

counts = {1: 0, 2: 0, 3: 0}
current_mode = None
active = False


def read_packet(size):
    data = bytearray()

    while len(data) < size:
        chunk = ser.read(size - len(data))
        if chunk:
            data.extend(chunk)

    return bytes(data)


try:
    while True:
        packet = read_packet(4)

        packet_type = packet[0]

        # Переключение режима
        if packet_type == 0x02:
            new_mode = packet[1]

            if current_mode is not None:
                print(f"\n--- Mode {current_mode} finished ---")
                print(f"DATA received: {counts[current_mode]}")

            current_mode = new_mode
            counts[current_mode] = 0
            active = True

        # Измерение тока
        elif packet_type == 0x01:
            current_uA = int.from_bytes(
                packet[1:4],
                byteorder='little',
                signed=True
            )


            if active:
                counts[current_mode] += 1

except KeyboardInterrupt:
    print("\nStopped")

finally:
    ser.close()
