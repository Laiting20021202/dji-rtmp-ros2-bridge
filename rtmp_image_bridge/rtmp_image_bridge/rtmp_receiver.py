import socket
import time
import uuid
from typing import Optional
from urllib.parse import urlparse, urlunparse

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


def _pick_host(default_host: str) -> str:
    """Return a reachable local IP for display."""
    if default_host not in ("0.0.0.0", "127.0.0.1", "localhost"):
        return default_host
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


class RtmpReceiver(Node):
    def __init__(self) -> None:
        super().__init__("rtmp_receiver")

        self.declare_parameter("rtmp_base_url", "rtmp://0.0.0.0:1935/live")
        self.declare_parameter("stream_key", "")
        self.declare_parameter("frame_id", "dji_mini4_pro_optical_frame")
        self.declare_parameter("fps", 30)

        base_url = self.get_parameter("rtmp_base_url").get_parameter_value().string_value
        stream_key = self.get_parameter("stream_key").get_parameter_value().string_value
        frame_id = self.get_parameter("frame_id").get_parameter_value().string_value
        fps = max(1, int(self.get_parameter("fps").get_parameter_value().integer_value))

        parsed = urlparse(base_url)
        host_for_rc = _pick_host(parsed.hostname or "127.0.0.1")
        port = f":{parsed.port}" if parsed.port else ""
        path = parsed.path if parsed.path else "/live"

        # URL used by DJI RC to push stream.
        if stream_key:
            push_path = f"{path}/{stream_key}"
            self.get_logger().info(f"Using custom stream_key: {stream_key}")
        else:
            push_path = path  # keep URL short, no key required
            self.get_logger().info("No stream_key required; URL kept short.")
        self.publish_url = f"{parsed.scheme}://{host_for_rc}{port}{push_path}"
        self.get_logger().info(f"DJI RC 2 RTMP URL: {self.publish_url}")

        # URL VideoCapture will read from (use resolved host to avoid surprises).
        capture_netloc = f"{host_for_rc}{port}"
        self.capture_url = urlunparse(
            parsed._replace(netloc=capture_netloc, path=push_path, query="", fragment="")
        )
        self.get_logger().info(f"Listening on: {self.capture_url}")

        self.frame_id = frame_id
        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Image, "dji_mini4_pro/image_raw", 10)

        self.cap: Optional[cv2.VideoCapture] = None
        self.last_warn = 0.0

        self.timer = self.create_timer(1.0 / fps, self._tick)

    def _ensure_capture(self) -> None:
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.capture_url, cv2.CAP_FFMPEG)
            if self.cap.isOpened():
                self.get_logger().info("RTMP connection established, waiting for frames...")
            else:
                now = time.time()
                if now - self.last_warn > 5.0:
                    self.get_logger().warn("Waiting for RTMP stream... (check RC 2 is pushing)")
                    self.last_warn = now

    def _tick(self) -> None:
        self._ensure_capture()
        if self.cap is None or not self.cap.isOpened():
            return

        ok, frame = self.cap.read()
        if not ok or frame is None:
            now = time.time()
            if now - self.last_warn > 5.0:
                self.get_logger().warn("No frame received yet, still waiting...")
                self.last_warn = now
            return

        msg = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        self.publisher.publish(msg)

    def destroy_node(self) -> bool:
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
        return super().destroy_node()


def main(args=None) -> None:
    rclpy.init(args=args)
    node = RtmpReceiver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
