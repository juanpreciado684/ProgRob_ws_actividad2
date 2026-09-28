// Librerías necesarias
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

// La clase hereda de rclcpp::Node para convertirse en un nodo de ROS 2
class PublisherCpp : public rclcpp::Node
{
private:
    // Un puntero para el publicador
    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
    // Un pntero para el temporizador que controlará la publicación periódica (cada 5 segundos)
    rclcpp::TimerBase::SharedPtr timer_;
    // Un contador para enumerar los mensajes enviados
    size_t count_; 

public:
    // El constructor del nodo, se le asignó el nombre de "noticias_carlos2"
    PublisherCpp() : Node("noticias_carlos2"), count_(0)
    {
        // Se crea el publicador con el topic "TraficoZMG" y un tamaño de cola de 10
        pub_ = create_publisher<std_msgs::msg::String>("TraficoZMG", 10);
        RCLCPP_INFO(get_logger(), "Noticias carlos ha iniciado (C++).");
        
        // Se configura un timer que se ejecuta cada 5 segundos (periodo de publicación)
        timer_ = create_wall_timer(
            std::chrono::seconds(5),
            [this]() { // LA Función lambda (callback) que se ejecuta al expirar el timer
                auto message = std_msgs::msg::String();
                // Se arma el mensaje concatenando el texto y el contador
                message.data = "Noticias de trafico de carlos (C++) - Mensaje: " + std::to_string(count_++);
                // Se imprime en la consola del nodo lo que se va a enviar
                RCLCPP_INFO(get_logger(), "Publicando: '%s'", message.data.c_str());
                // Se publica el mensaje en el topic
                pub_->publish(message);
            }
        );
    }
};

int main(int argc, char *argv[])
{
    // Inicializa las comunicaciones de ROS 2
    rclcpp::init(argc, argv);
    // Instancia el nodo
    auto node = std::make_shared<PublisherCpp>();
    // spin() mantiene el nodo vivo y procesando callbacks (como el timer) infinitamente
    rclcpp::spin(node);
    // Apaga ROS 2 al detener la ejecución (Ctrl+C)
    rclcpp::shutdown();
    return 0;
}