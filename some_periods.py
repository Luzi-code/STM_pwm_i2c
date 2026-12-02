
import serial
import matplotlib.pyplot as plt
from collections import deque
import time
import numpy as np

ser = serial.Serial("COM14", 921600, timeout=0.1)
rx_buffer = bytearray()
print(ser.is_open)


# Отдельные данные для каждого режима ШИМ
data = {
    1: {"t": deque(), "i": deque()},
    2: {"t": deque(), "i": deque()},
    3: {"t": deque(), "i": deque()}
}

plt.ion()
fig, ax = plt.subplots(figsize=(18, 5))

points = {
    1: ax.scatter([], [], label="Symmetric PWM", s=5),
    2: ax.scatter([], [], label="Diagonal PWM", s=5),
    3: ax.scatter([], [], label="Alternating PWM", s=5)
}

ax.set_xlabel("Time (s)")
ax.set_ylabel("Current (A)")
ax.grid()
ax.legend()

current_mode = None
mode_start = time.monotonic()
sample_idx = 0
fs = 19000
pwm_freq = 1250
display_periods = 6
window_offset = 10
SMOOTH_WINDOW = 0.01
display_time = display_periods / pwm_freq
raw = 0

def process_data(packet):
    global current_mode, sample_idx

    packet_type = packet[0]

    # Переключение режима
    if packet_type == 0x02:
        if current_mode is not None:
            t = list(data[current_mode]["t"])
            i = list(data[current_mode]["i"])

            if len(i) > 0:
                # Находим положение максимума тока

                window = max(1, int(SMOOTH_WINDOW * fs))
                smooth_i = np.convolve(
                    i,
                    np.ones(window) / window,
                    mode='valid'
                )

                peak_idx = np.argmax(smooth_i)
                peak_t = t[peak_idx]

                # Сдвигаем весь сигнал так, чтобы максимум был в t = 0
                t = [x - peak_t for x in t]

                # Сохраняем выровненное время
                data[current_mode]["t"].clear()
                data[current_mode]["t"].extend(t)

            points[current_mode].set_offsets(np.column_stack((t, i)))
            print(f"Mode {current_mode} collected: {len(t)} points")

            ax.relim()
            ax.autoscale_view()

            ax.set_xlim(window_offset / pwm_freq, (display_periods+window_offset) / pwm_freq)
            all_i = [i for mode in data.values() for i in mode["i"]]

            if all_i:
                ymin, ymax = min(all_i), max(all_i)
                margin = max((ymax - ymin) * 0.01, 0.0001)
                ax.set_ylim(ymin - margin, ymax + margin)
            fig.canvas.draw()
            fig.canvas.flush_events()
        current_mode = packet[1]
        sample_idx = 0

        data[current_mode]["t"].clear()
        data[current_mode]["i"].clear()

        print(f"New PWM mode: {current_mode}")
        return

    # Измерение тока
    elif packet_type == 0x01:
        raw = int.from_bytes(packet[1:4], byteorder="little", signed=False)

        if raw & 0x800000:
            raw -= 0x1000000

        if (current_mode is None) or (current_mode>3):
            return

        current = raw / 1e6  # Масштабирование пока оставляем условным

        t = sample_idx / fs
        data[current_mode]["t"].append(t)
        data[current_mode]["i"].append(current)

        sample_idx += 1





try:
    while True:
        # Считываем первую строку
        chunk = ser.read(ser.in_waiting or 1)
        rx_buffer.extend(chunk)

        while len(rx_buffer) >= 4:

            if rx_buffer[0] not in (0x01, 0x02):
                del rx_buffer[0]
                continue

            packet = rx_buffer[:4]
            del rx_buffer[:4]

            process_data(packet)


except KeyboardInterrupt:
    print("Stopped")

finally:
    ser.close()
