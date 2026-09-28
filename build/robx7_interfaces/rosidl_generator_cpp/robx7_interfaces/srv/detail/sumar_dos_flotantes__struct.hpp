// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from robx7_interfaces:srv/SumarDosFlotantes.idl
// generated code does not contain a copyright notice

#ifndef ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__STRUCT_HPP_
#define ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Request __attribute__((deprecated))
#else
# define DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Request __declspec(deprecated)
#endif

namespace robx7_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct SumarDosFlotantes_Request_
{
  using Type = SumarDosFlotantes_Request_<ContainerAllocator>;

  explicit SumarDosFlotantes_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->a = 0.0f;
      this->b = 0.0f;
    }
  }

  explicit SumarDosFlotantes_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->a = 0.0f;
      this->b = 0.0f;
    }
  }

  // field types and members
  using _a_type =
    float;
  _a_type a;
  using _b_type =
    float;
  _b_type b;

  // setters for named parameter idiom
  Type & set__a(
    const float & _arg)
  {
    this->a = _arg;
    return *this;
  }
  Type & set__b(
    const float & _arg)
  {
    this->b = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Request
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Request
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const SumarDosFlotantes_Request_ & other) const
  {
    if (this->a != other.a) {
      return false;
    }
    if (this->b != other.b) {
      return false;
    }
    return true;
  }
  bool operator!=(const SumarDosFlotantes_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct SumarDosFlotantes_Request_

// alias to use template instance with default allocator
using SumarDosFlotantes_Request =
  robx7_interfaces::srv::SumarDosFlotantes_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace robx7_interfaces


#ifndef _WIN32
# define DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Response __attribute__((deprecated))
#else
# define DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Response __declspec(deprecated)
#endif

namespace robx7_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct SumarDosFlotantes_Response_
{
  using Type = SumarDosFlotantes_Response_<ContainerAllocator>;

  explicit SumarDosFlotantes_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->suma = 0.0f;
    }
  }

  explicit SumarDosFlotantes_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->suma = 0.0f;
    }
  }

  // field types and members
  using _suma_type =
    float;
  _suma_type suma;

  // setters for named parameter idiom
  Type & set__suma(
    const float & _arg)
  {
    this->suma = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Response
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__robx7_interfaces__srv__SumarDosFlotantes_Response
    std::shared_ptr<robx7_interfaces::srv::SumarDosFlotantes_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const SumarDosFlotantes_Response_ & other) const
  {
    if (this->suma != other.suma) {
      return false;
    }
    return true;
  }
  bool operator!=(const SumarDosFlotantes_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct SumarDosFlotantes_Response_

// alias to use template instance with default allocator
using SumarDosFlotantes_Response =
  robx7_interfaces::srv::SumarDosFlotantes_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace robx7_interfaces

namespace robx7_interfaces
{

namespace srv
{

struct SumarDosFlotantes
{
  using Request = robx7_interfaces::srv::SumarDosFlotantes_Request;
  using Response = robx7_interfaces::srv::SumarDosFlotantes_Response;
};

}  // namespace srv

}  // namespace robx7_interfaces

#endif  // ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__STRUCT_HPP_
