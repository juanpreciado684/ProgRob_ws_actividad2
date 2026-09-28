// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from robx7_interfaces:srv/SumarDosFlotantes.idl
// generated code does not contain a copyright notice

#ifndef ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__TRAITS_HPP_
#define ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "robx7_interfaces/srv/detail/sumar_dos_flotantes__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace robx7_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const SumarDosFlotantes_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: a
  {
    out << "a: ";
    rosidl_generator_traits::value_to_yaml(msg.a, out);
    out << ", ";
  }

  // member: b
  {
    out << "b: ";
    rosidl_generator_traits::value_to_yaml(msg.b, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const SumarDosFlotantes_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: a
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "a: ";
    rosidl_generator_traits::value_to_yaml(msg.a, out);
    out << "\n";
  }

  // member: b
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "b: ";
    rosidl_generator_traits::value_to_yaml(msg.b, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const SumarDosFlotantes_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace robx7_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use robx7_interfaces::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const robx7_interfaces::srv::SumarDosFlotantes_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  robx7_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use robx7_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const robx7_interfaces::srv::SumarDosFlotantes_Request & msg)
{
  return robx7_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<robx7_interfaces::srv::SumarDosFlotantes_Request>()
{
  return "robx7_interfaces::srv::SumarDosFlotantes_Request";
}

template<>
inline const char * name<robx7_interfaces::srv::SumarDosFlotantes_Request>()
{
  return "robx7_interfaces/srv/SumarDosFlotantes_Request";
}

template<>
struct has_fixed_size<robx7_interfaces::srv::SumarDosFlotantes_Request>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<robx7_interfaces::srv::SumarDosFlotantes_Request>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<robx7_interfaces::srv::SumarDosFlotantes_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace robx7_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const SumarDosFlotantes_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: suma
  {
    out << "suma: ";
    rosidl_generator_traits::value_to_yaml(msg.suma, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const SumarDosFlotantes_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: suma
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "suma: ";
    rosidl_generator_traits::value_to_yaml(msg.suma, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const SumarDosFlotantes_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace robx7_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use robx7_interfaces::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const robx7_interfaces::srv::SumarDosFlotantes_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  robx7_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use robx7_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const robx7_interfaces::srv::SumarDosFlotantes_Response & msg)
{
  return robx7_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<robx7_interfaces::srv::SumarDosFlotantes_Response>()
{
  return "robx7_interfaces::srv::SumarDosFlotantes_Response";
}

template<>
inline const char * name<robx7_interfaces::srv::SumarDosFlotantes_Response>()
{
  return "robx7_interfaces/srv/SumarDosFlotantes_Response";
}

template<>
struct has_fixed_size<robx7_interfaces::srv::SumarDosFlotantes_Response>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<robx7_interfaces::srv::SumarDosFlotantes_Response>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<robx7_interfaces::srv::SumarDosFlotantes_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<robx7_interfaces::srv::SumarDosFlotantes>()
{
  return "robx7_interfaces::srv::SumarDosFlotantes";
}

template<>
inline const char * name<robx7_interfaces::srv::SumarDosFlotantes>()
{
  return "robx7_interfaces/srv/SumarDosFlotantes";
}

template<>
struct has_fixed_size<robx7_interfaces::srv::SumarDosFlotantes>
  : std::integral_constant<
    bool,
    has_fixed_size<robx7_interfaces::srv::SumarDosFlotantes_Request>::value &&
    has_fixed_size<robx7_interfaces::srv::SumarDosFlotantes_Response>::value
  >
{
};

template<>
struct has_bounded_size<robx7_interfaces::srv::SumarDosFlotantes>
  : std::integral_constant<
    bool,
    has_bounded_size<robx7_interfaces::srv::SumarDosFlotantes_Request>::value &&
    has_bounded_size<robx7_interfaces::srv::SumarDosFlotantes_Response>::value
  >
{
};

template<>
struct is_service<robx7_interfaces::srv::SumarDosFlotantes>
  : std::true_type
{
};

template<>
struct is_service_request<robx7_interfaces::srv::SumarDosFlotantes_Request>
  : std::true_type
{
};

template<>
struct is_service_response<robx7_interfaces::srv::SumarDosFlotantes_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__TRAITS_HPP_
