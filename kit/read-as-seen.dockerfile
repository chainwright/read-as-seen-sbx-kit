# syntax=docker/dockerfile:1
FROM debian:13-slim AS root
RUN apt-get update \
 && apt-get install -y --no-install-recommends bubblewrap python3-venv tesseract-ocr tesseract-ocr-eng \
 && python3 -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir pypdfium2==5.16.0 pillow==13.0.0 \
 && rm -rf /var/lib/apt /var/cache /var/log /usr/share/doc /usr/share/man /usr/share/locale /root/.cache \
 && find / -xdev -type f -perm /6000 -exec chmod a-s {} +
COPY read_as_seen.py /opt/read_as_seen.py

# The overlay: one command, and the root filesystem it locks itself into.
FROM scratch
COPY --from=root / /opt/read-as-seen/root/
COPY read-as-seen /usr/local/bin/read-as-seen
