// generated from rosidl_typesupport_introspection_cpp/resource/idl__type_support.cpp.em
// with input from robx7_interfaces:srv/SumarDosFlotantes.idl
// generated code does not contain a copyright notice

#include "array"
#include "cstddef"
#include "string"
#include "vector"
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_interface/macros.h"
#include "robx7_interfaces/srv/detail/sumar_dos_flotantes__struct.hpp"
#include "rosidl_typesupport_introspection_cpp/field_types.hpp"
#include "rosidl_typesupport_introspection_cpp/identifier.hpp"
#include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace robx7_interfaces
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void SumarDosFlotantes_Request_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) robx7_interfaces::srv::SumarDosFlotantes_Request(_init);
}

void SumarDosFlotantes_Request_fini_function(void * message_memory)
{
  auto typed_message = static_cast<robx7_interfaces::srv::SumarDosFlotantes_Request *>(message_memory);
  typed_message->~SumarDosFlotantes_Request();
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember SumarDosFlotantes_Request_message_member_array[2] = {
  {
    "a",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(robx7_interfaces::srv::SumarDosFlotantes_Request, a),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "b",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(robx7_interfaces::srv::SumarDosFlotantes_Request, b),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers SumarDosFlotantes_Request_message_members = {
  "robx7_interfaces::srv",  // message namespace
  "SumarDosFlotantes_Request",  // message name
  2,  // number of fields
  sizeof(robx7_interfaces::srv::SumarDosFlotantes_Request),
  SumarDosFlotantes_Request_message_member_array,  // message members
  SumarDosFlotantes_Request_init_function,  // function to initialize message memory (memory has to be allocated)
  SumarDosFlotantes_Request_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t SumarDosFlotantes_Request_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &SumarDosFlotantes_Request_message_members,
  get_message_typesupport_handle_function,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace robx7_interfaces


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<robx7_interfaces::srv::SumarDosFlotantes_Request>()
{
  return &::robx7_interfaces::srv::rosidl_typesupport_introspection_cpp::SumarDosFlotantes_Request_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, robx7_interfaces, srv, SumarDosFlotantes_Request)() {
  return &::robx7_interfaces::srv::rosidl_typesupport_introspection_cpp::SumarDosFlotantes_Request_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

// already included above
// #include "array"
// already included above
// #include "cstddef"
// already included above
// #include "string"
// already included above
// #include "vector"
// already included above
// #include "rosidl_runtime_c/message_type_support_struct.h"
// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "robx7_interfaces/srv/detail/sumar_dos_flotantes__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/field_types.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace robx7_interfaces
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void SumarDosFlotantes_Response_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) robx7_interfaces::srv::SumarDosFlotantes_Response(_init);
}

void SumarDosFlotantes_Response_fini_function(void * message_memory)
{
  auto typed_message = static_cast<robx7_interfaces::srv::SumarDosFlotantes_Response *>(message_memory);
  typed_message->~SumarDosFlotantes_Response();
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember SumarDosFlotantes_Response_message_member_array[1] = {
  {
    "suma",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(robx7_interfaces::srv::SumarDosFlotantes_Response, suma),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers SumarDosFlotantes_Response_message_members = {
  "robx7_interfaces::srv",  // message namespace
  "SumarDosFlotantes_Response",  // message name
  1,  // number of fields
  sizeof(robx7_interfaces::srv::SumarDosFlotantes_Response),
  SumarDosFlotantes_Response_message_member_array,  // message members
  SumarDosFlotantes_Response_init_function,  // function to initialize message memory (memory has to be allocated)
  SumarDosFlotantes_Response_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t SumarDosFlotantes_Response_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &SumarDosFlotantes_Response_message_members,
  get_message_typesupport_handle_function,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace robx7_interfaces


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<robx7_interfaces::srv::SumarDosFlotantes_Response>()
{
  return &::robx7_interfaces::srv::rosidl_typesupport_introspection_cpp::SumarDosFlotantes_Response_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, robx7_interfaces, srv, SumarDosFlotantes_Response)() {
  return &::robx7_interfaces::srv::rosidl_typesupport_introspection_cpp::SumarDosFlotantes_Response_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

#include "rosidl_runtime_c/service_type_support_struct.h"
// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_cpp/service_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"
// already included above
// #include "robx7_interfaces/srv/detail/sumar_dos_flotantes__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/service_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/service_type_support_decl.hpp"

namespace robx7_interfaces
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

// this is intentionally not const to allow initialization later to prevent an initialization race
static ::rosidl_typesupport_introspection_cpp::ServiceMembers SumarDosFlotantes_service_members = {
  "robx7_interfaces::srv",  // service namespace
  "SumarDosFlotantes",  // service name
  // these two fields are initialized below on the first access
  // see get_service_type_support_handle<robx7_interfaces::srv::SumarDosFlotantes>()
  nullptr,  // request message
  nullptr  // response message
};

static const rosidl_service_type_support_t SumarDosFlotantes_service_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &SumarDosFlotantes_service_members,
  get_service_typesupport_handle_function,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace robx7_interfaces


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_service_type_support_t *
get_service_type_support_handle<robx7_interfaces::srv::SumarDosFlotantes>()
{
  // get a handle to the value to be returned
  auto service_type_support =
    &::robx7_interfaces::srv::rosidl_typesupport_introspection_cpp::SumarDosFlotantes_service_type_support_handle;
  // get a non-const and properly typed version of the data void *
  auto service_members = const_cast<::rosidl_typesupport_introspection_cpp::ServiceMembers *>(
    static_cast<const ::rosidl_typesupport_introspection_cpp::ServiceMembers *>(
      service_type_support->data));
  // make sure that both the request_members_ and the response_members_ are initialized
  // if they are not, initialize them
  if (
    service_members->request_members_ == nullptr ||
    service_members->response_members_ == nullptr)
  {
    // initialize the request_members_ with the static function from the external library
    service_members->request_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::robx7_interfaces::srv::SumarDosFlotantes_Request
      >()->data
      );
    // initialize the response_members_ with the static function from the external library
    service_members->response_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::robx7_interfaces::srv::SumarDosFlotantes_Response
      >()->data
      );
  }
  // finally return the properly initialized service_type_support handle
  return service_type_support;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, robx7_interfaces, srv, SumarDosFlotantes)() {
  return ::rosidl_typesupport_introspection_cpp::get_service_type_support_handle<robx7_interfaces::srv::SumarDosFlotantes>();
}

#ifdef __cplusplus
}
#endif
