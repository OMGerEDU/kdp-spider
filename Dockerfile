FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    xvfb \
    libxi6 \
    libgconf-2-4 \
    libxrender1 \
    libxtst6 \
    libfontconfig1 \
    libnss3 \
    libxcursor1 \
    libxss1 \
    libasound2 \
    libglib2.0-0 \
    libdbus-1-3 \
    libxcb1 \
    libx11-xcb1 \
    libxkbcommon0 \
    libegl1 \
    libopengl0 \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

# Install Google Chrome
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update && apt-get install -y google-chrome-stable

# Set up project directory
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Set display variable for Xvfb
ENV DISPLAY=:99

# Command to run (using Xvfb for headless execution of GUI apps)
CMD ["sh", "-c", "Xvfb :99 -screen 0 1024x768x24 & python main.py"]
