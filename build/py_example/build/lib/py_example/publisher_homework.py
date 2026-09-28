import rclpy
from rclpy.node import Node
from std_msgs.msg import String

# Definición de la clase del nodo heredando de rclpy.node.Node
class PublisherPy(Node):
    def __init__(self):
        # Se inicializa el nodo con el nombre 'noticias_carlos_py'
        super().__init__('noticias_carlos_py')
        
        # Se crea el publicador indicando el tipo de mensaje, el topic y la cola
        self.publisher_ = self.create_publisher(String, 'TraficoZMG', 10)
        
        # Se crea un timer para ejecutar la función callback cada 5.0 segundos
        self.timer = self.create_timer(5.0, self.timer_callback)
        # Una variable para llevar el conteo de los mensajes
        self.i = 0

    # Función callback que se ejecuta cada vez que el timer expira
    def timer_callback(self):
        msg = String()
        # Se construye el mensaje
        msg.data = f'Noticias de trafico de carlos (Python) - Mensaje: {self.i}'
        # Imprime en consola para depuración
        self.get_logger().info(f'Publicando: "{msg.data}"')
        # Publica el mensaje en el topic
        self.publisher_.publish(msg)
        self.i += 1

def main(args=None):
    # Inicializa la librería de ROS 2 para Python
    rclpy.init(args=args)
    # Crea una instancia del nodo
    node = PublisherPy()
    # Mantiene el nodo ejecutándose de manera continua
    rclpy.spin(node)
    
    # Destruye el nodo explícitamente y apaga ROS 2
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()