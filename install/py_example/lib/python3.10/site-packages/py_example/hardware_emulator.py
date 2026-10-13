import rclpy
from rclpy.node import Node
from robx7_interfaces.msg import HardwareStatus # Importación del mensaje de HardwareStatus
import random

class HardwareEmulator(Node):
    def __init__(self):
        # Inicializa el nodo con el nombre 'hardware_emulator'
        super().__init__('hardware_emulator')
        
        # Crea un publicador en el tópico 'hardware_status' con una cola de 10 mensajes
        self.publisher_ = self.create_publisher(HardwareStatus, 'hardware_status', 10)
        
        # Crea un temporizador para ejecutar la función timer_callback a 1 Hz (cada 1.0 segundos)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.get_logger().info('Nodo Emulador de Hardware iniciado. Publicando a 1 Hz.')

    def timer_callback(self):
        # Instancia un objeto del mensaje HardwareStatus
        msg = HardwareStatus()
        
        # Simula variaciones de temperatura aleatorias entre 20 y 100 grados
        msg.temperatura = random.randint(20, 100)
        
        # Lógica simple: los motores están listos si la temperatura es menor a 80
        msg.motores_listos = msg.temperatura < 80
        
        # Asigna un mensaje descriptivo dependiendo del estado simulado
        if msg.temperatura >= 80:
            msg.debug_msg = "Calentando"
        elif not msg.motores_listos:
            msg.debug_msg = "Fallo de sensor"
        else:
            msg.debug_msg = "Operación normal"
            
        # Publica el mensaje en el tópico
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publicando: Temp={msg.temperatura}, Motores={msg.motores_listos}, Msg="{msg.debug_msg}"')

def main(args=None):
    rclpy.init(args=args)
    nodo = HardwareEmulator()
    rclpy.spin(nodo)
    nodo.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()