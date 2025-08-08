import rclpy
from rclpy.node import Node
from ultralytics import YOLO
import cv2
import threading

# GStreamer pipeline
GSTREAMER_PIPELINE_STRING = (
    "udpsrc port=5600 ! "
    "application/x-rtp, encoding-name=H264, payload=96 ! "
    "rtph264depay ! "
    "avdec_h264 ! "
    "videoconvert ! "
    "appsink"
)

class DetectorNode(Node):
    def __init__(self):
        super().__init__('detector_node')
        self.get_logger().info("YOLO Detector Node başlatılıyor...")

        # YOLO model yükle
        self.model = YOLO("yolov8n.pt")
        self.get_logger().info("YOLO modeli yüklendi.")

        # GStreamer kamerayı aç
        self.cap = cv2.VideoCapture(GSTREAMER_PIPELINE_STRING, cv2.CAP_GSTREAMER)
        if self.cap.isOpened():
            self.get_logger().info("Kamera akışı başladı.")
        else:
            self.get_logger().error("Kamera akışı başlatılamadı.")

        # Timer başlat
        self.timer = self.create_timer(0.1, self.timer_callback)

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().warn("Çerçeve alınamadı.")
            return

        try:
            results = self.model.predict(frame)
            annotated = results[0].plot()
        except Exception as e:
            self.get_logger().error(f"YOLO hatası: {e}")
            annotated = frame

        threading.Thread(target=self.show_frame, args=(annotated,), daemon=True).start()

    def show_frame(self, frame):
        try:
            cv2.imshow("YOLO Tespit", frame)
            cv2.waitKey(1)
        except Exception as e:
            self.get_logger().error(f"Görüntü gösterme hatası: {e}")

    def __del__(self):
        self.get_logger().info("Temizlik yapılıyor...")
        if hasattr(self, 'cap') and self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()


def main(args=None):
    rclpy.init(args=args)
    node = DetectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Klavye kesmesi ile çıkılıyor...")
    finally:
        node.__del__()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
