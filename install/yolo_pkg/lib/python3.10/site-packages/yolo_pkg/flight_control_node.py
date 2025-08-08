import rclpy
from rclpy.node import Node
from mavros_msgs.srv import SetMode, CommandBool

class FlightControlNode(Node):
    def __init__(self):
        super().__init__('flight_control_node')
        self.set_mode_service = self.create_client(SetMode, '/mavros/set_mode')
        self.arming_service = self.create_client(CommandBool, '/mavros/cmd/arming')
        self.timer = self.create_timer(0.5, self.timer_callback)
        self.is_armed = False
        self.mode_set = False

    
    def mode_callback(self, future):
        try:
            response = future.result()
            if response.mode_sent:
                self.get_logger().info("Mod başarıyla ayarlandı.")
                self.mode_set = True
            else:
                self.get_logger().warn("Mod ayarlanamadı!")
        except Exception as e:
            self.get_logger().error(f"SetMode servisi hatası: {str(e)}")

    
    def arming_callback(self, future):
        try:
            response = future.result()
            if response.success:
                self.get_logger().info("Drone ARM edildi.")
                self.is_armed = True
            else:
                self.get_logger().warn("ARM edilemedi!")
        except Exception as e:
            self.get_logger().error(f"Arming servisi hatası: {str(e)}")

    
    def timer_callback(self):
        if not self.set_mode_service.service_is_ready():
            self.get_logger().info("SetMode servisi hazır değil...")
            return

        if not self.arming_service.service_is_ready():
            self.get_logger().info("Arming servisi hazır değil...")
            return
        
        if not self.is_armed:
            req = CommandBool.Request()
            req.value = True

            future = self.arming_service.call_async(req)
            future.add_done_callback(self.arming_callback)

        elif not self.mode_set:
            req = SetMode.Request()
            req.base_mode = 0
            req.custom_mode = 'AUTO.MISSION'

            future = self.set_mode_service.call_async(req)
            future.add_done_callback(self.mode_callback)

        else:
            self.get_logger().info("Drone hazır: Mod set edildi, ARM tamam.")
            self.timer.cancel()

def main(args=None):
    rclpy.init(args=args)
    fcn = FlightControlNode()
    rclpy.spin(fcn)
    fcn.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()