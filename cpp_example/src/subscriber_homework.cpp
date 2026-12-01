// Librerías necesarias
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

// La clase hereda de rclcpp::Node
class SubscriberCpp : public rclcpp::Node
{
private:
    // Un puntero para la suscripción
    rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;

public:
    // El constructor del nodo, se le asignó el nombre de "Usuario_2026"
    SubscriberCpp() : Node("Usuario_2026")
    {
        // Se crea la suscripción al topic "TraficoZMG", con cola de 10
        sub_ = create_subscription<std_msgs::msg::String>("TraficoZMG", 10,
            [this](const std_msgs::msg::String::SharedPtr msg) // Callback que reacciona al recibir datos
            {
                // Imprime en consola el contenido del mensaje recibido
                RCLCPP_INFO(get_logger(), "Recibido (en C++): '%s'", msg->data.c_str());
            }
        );
    }
};

int main(int argc, char *argv[])
{
    // Inicializa ROS 2
    rclcpp::init(argc, argv);
    // Crea la instancia del nodo suscriptor
    auto node = std::make_shared<SubscriberCpp>();
    // spin() bloquea el hilo principal y se queda escuchando continuamente nuevos mensajes
    rclcpp::spin(node);
    // Apaga ROS 2 al detener la ejecución (Ctrl+C)
    rclcpp::shutdown();
    return 0;
}