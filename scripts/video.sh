#!/usr/bin/env bash
# Show the HDMI capture device with low latency. Extra arguments go to mpv.
# Override the device with VIDEO_DEV=/dev/videoN.
set -euo pipefail

dev=${VIDEO_DEV:-$(compgen -G '/dev/v4l/by-id/*UGREEN*-video-index0' | head -n1 || true)}
if [[ -z $dev ]]; then
    echo "No UGREEN capture device found; set VIDEO_DEV." >&2
    exit 1
fi

exec mpv "av://v4l2:$dev" \
    --demuxer-lavf-o=input_format=mjpeg,video_size=1920x1080,framerate=60 \
    --profile=low-latency --untimed --no-cache --no-audio \
    --title=tentakle "$@"
