
FROM python:3.11-slim-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libxcb-xinerama0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxcb-xfixes0 \
    libxkbcommon-x11-0 \
    libdbus-1-3 \
    libx11-xcb1 \
    libxcb-cursor0 \
    libxcb-util1 \
    libsm6 \
    libfontconfig1 \
    libfreetype6 \
    libxrender1 \
    xvfb \
    x11vnc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir \
    --timeout 300 \
    --retries 5 \
    PyQt5==5.15.11

COPY main.py chest.py animals.json ./
COPY pic/ ./pic/

ENV QT_QPA_PLATFORM=xcb
ENV DISPLAY=:99

EXPOSE 5900

CMD ["sh", "-c", "Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset & sleep 2; x11vnc -display :99 -forever -shared -nopw -rfbport 5900 & exec python main.py"]

ENV VNC_PASSWORD=kot

# Меняем CMD, чтобы использовать пароль
CMD ["sh", "-c", "Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset & sleep 2; x11vnc -display :99 -forever -shared -passwd $VNC_PASSWORD -rfbport 5900 & exec python main.py"]
