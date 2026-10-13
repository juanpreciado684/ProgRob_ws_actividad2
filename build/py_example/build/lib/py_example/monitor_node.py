import rclpy
from rclpy.node import Node
 # Importación del servicio creado en robx7_interfaces
from robx7_interfaces.msg import HardwareStatus
from robx7_interfaces.srv import CheckSystem

class MonitorNode(Node):
    def __init__(self):
        super().__init__('monitor_node')
        
        # 1. Parámetros: Declara el parámetro estático 'umbral_temperatura' con valor por defecto de 50
        self.declare_parameter('umbral_temperatura', 50)
        
        # Lee el parámetro únicamente durante la inicialización del nodo
        self.umbral = self.get_parameter('umbral_temperatura').get_parameter_value().integer_value
        self.get_logger().info(f'Nodo Monitor iniciado. Umbral de temperatura estático configurado a: {self.umbral}')
        
        # 2. Suscriptor: Se suscribe al tópico 'hardware_status' para monitoreo continuo
        self.subscription = self.create_subscription(
            HardwareStatus,
            'hardware_status',
            self.listener_callback,
            10)
            
        # 3. Servidor de Servicio: Expone el servicio 'CheckSystem' para evaluar el sistema
        self.srv = self.create_service(CheckSystem, 'check_system', self.check_callback)
        
        # Variable para almacenar el último estado conocido del hardware
        self.ultimo_estado = None

    def listener_callback(self, msg):
        # Actualiza el último estado conocido cada vez que llega un mensaje
        self.ultimo_estado = msg
        
        # Evalúa si la temperatura supera el umbral configurado
        if msg.temperatura > self.umbral:
            # Imprime una advertencia en los logs de ROS si se supera el umbral
            self.get_logger().warning(f'¡ALERTA! La temperatura ({msg.temperatura}) supera el umbral de seguridad ({self.umbral}).')

    def check_callback(self, request, response):
        # Evalúa el último estado conocido cuando un cliente (Nodo Operador) realiza una petición
        if self.ultimo_estado is None:
            response.seguro = False
            response.mensaje = "Sin datos de hardware disponibles aún."
        else:
            # Lógica de seguridad: los motores deben estar listos y la temp debajo del umbral
            if self.ultimo_estado.motores_listos and self.ultimo_estado.temperatura <= self.umbral:
                response.seguro = True
                response.mensaje = "Autorización de movimiento concedida"
            else:
                response.seguro = False
                response.mensaje = "Bloqueo por temperatura alta o motores inactivos"
                
        self.get_logger().info(f'Petición de servicio recibida. Respondiendo: {response.mensaje}')
        return response

def main(args=None):
    rclpy.init(args=args)
    nodo = MonitorNode()
    rclpy.spin(nodo)
    nodo.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()