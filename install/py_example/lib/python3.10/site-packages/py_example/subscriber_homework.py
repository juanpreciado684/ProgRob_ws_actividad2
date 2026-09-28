import rclpy
from rclpy.node import Node
from std_msgs.msg import String

# Definición de la clase del nodo
class SubscriberPy(Node):
    def __init__(self):
        # Nombramos el nodo con el nombre de 'Usuario_2026_py'
        super().__init__('Usuario_2026_py')
        
        # Se crea la suscripción definiendo el tipo de dato, topic y la función callback
        self.subscription = self.create_subscription(
            String,
            'TraficoZMG',
            self.listener_callback,
            10)
        # Se previene que el recolector de basura elimine la variable de suscripción
        self.subscription  

    # Esta función se activa automáticamente cada que llega un mensaje al topic
    def listener_callback(self, msg):
        # Extrae la data del mensaje y la imprime en la consola
        self.get_logger().info(f'Recibido (en Python): "{msg.data}"')

def main(args=None):
    # Inicializa ROS 2
    rclpy.init(args=args)
    # Instancia el nodo
    node = SubscriberPy()
    # Mantiene el nodo activo escuchando el topic indefinidamente
    rclpy.spin(node)
    
    # Limpia y apaga ROS 2
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()