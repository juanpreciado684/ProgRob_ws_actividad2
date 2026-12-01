cmake_minimum_required(VERSION 3.8)
project(cpp_example)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 1. Encontrar las dependencias 
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(example_interfaces REQUIRED)
find_package(robx7_interfaces REQUIRED)

# 2. Declarar el ejecutable (nombre_del_nodo ruta/al/archivo.cpp)
add_executable(test_node src/test_node.cpp)
add_executable(example_publisher src/example_publisher.cpp)
add_executable(example_subscriber src/example_subscriber.cpp)
add_executable(service_client src/example_service_client.cpp)
add_executable(service_server src/example_service_server.cpp)
add_executable(custom_publisher_cpp src/custom_publisher.cpp)
add_executable(custom_subscriber_cpp src/custom_subscriber.cpp)
add_executable(custom_server_cpp src/custom_service_server.cpp)
add_executable(custom_client_cpp src/custom_service_client.cpp)
add_executable(publisher_homework_cpp src/publisher_homework.cpp)
add_executable(subscriber_homework_cpp src/subscriber_homework.cpp)
add_executable(number_publisher_cpp src/number_publisher.cpp)
add_executable(example_client_cpp src/example_client.cpp)


# 3. Vincular las dependencias al ejecutable
ament_target_dependencies(test_node rclcpp)
ament_target_dependencies(example_publisher rclcpp std_msgs)
ament_target_dependencies(example_subscriber rclcpp std_msgs)
ament_target_dependencies(service_client rclcpp example_interfaces)
ament_target_dependencies(service_server rclcpp example_interfaces)
ament_target_dependencies(custom_publisher_cpp rclcpp robx7_interfaces)
ament_target_dependencies(custom_subscriber_cpp rclcpp robx7_interfaces)
ament_target_dependencies(custom_server_cpp rclcpp robx7_interfaces)
ament_target_dependencies(custom_client_cpp rclcpp robx7_interfaces)
ament_target_dependencies(publisher_homework_cpp rclcpp std_msgs)
ament_target_dependencies(subscriber_homework_cpp rclcpp std_msgs)
ament_target_dependencies(number_publisher_cpp rclcpp std_msgs)
ament_target_dependencies(example_client_cpp rclcpp example_interfaces)

# 4. Instalar el ejecutable 
install(TARGETS
  test_node
  example_publisher
  example_subscriber 
  service_client     
  service_server
  custom_publisher_cpp
  custom_subscriber_cpp
  custom_client_cpp
  custom_server_cpp
  publisher_homework_cpp
  subscriber_homework_cpp
  number_publisher_cpp
  example_client_cpp
  
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()