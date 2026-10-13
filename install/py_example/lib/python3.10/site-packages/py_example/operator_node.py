import rclpy
from rclpy.node import Node
from robx7_interfaces.srv import CheckSystem

class OperatorNode(Node):
    def __init__(self):
        super().__init__('operator_node')
        
        # Crea el cliente para el servicio 'check_system'
        self.cli = self.create_client(CheckSystem, 'check_system')
        
        # Bucle que espera a que el servicio esté disponible en la red ROS 2 antes de continuar
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Servicio CheckSystem no disponible, esperando...')
            
        # Llama periódicamente al servicio cada 3 segundos
        self.timer = self.create_timer(3.0, self.send_request)

    def send_request(self):
        # Crea la petición (vacía según nuestra definición de CheckSystem.srv)
        self.req = CheckSystem.Request()
        
        # Realiza la llamada asíncrona al servicio
        self.future = self.cli.call_async(self.req)
        
        # Agrega un callback que se ejecutará cuando el servidor responda
        self.future.add_done_callback(self.callback_response)
        self.get_logger().info('Enviando petición de evaluación de estado al Nodo Monitor...')

    def callback_response(self, future):
        try:
            # Intenta obtener la respuesta del servidor
            response = future.result()
            # Imprime en consola la respuesta del servidor evaluada
            if response.seguro:
                self.get_logger().info(f'SISTEMA SEGURO: {response.mensaje}')
            else:
                self.get_logger().warning(f'SISTEMA BLOQUEADO: {response.mensaje}')
        except Exception as e:
            self.get_logger().error(f'La llamada al servicio falló: {e}')

def main(args=None):
    rclpy.init(args=args)
    nodo = OperatorNode()
    rclpy.spin(nodo)
    nodo.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()