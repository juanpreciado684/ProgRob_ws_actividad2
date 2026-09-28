// generated from rosidl_typesupport_fastrtps_c/resource/idl__type_support_c.cpp.em
// with input from robx7_interfaces:srv/SumarDosFlotantes.idl
// generated code does not contain a copyright notice
#include "robx7_interfaces/srv/detail/sumar_dos_flotantes__rosidl_typesupport_fastrtps_c.h"


#include <cassert>
#include <limits>
#include <string>
#include "rosidl_typesupport_fastrtps_c/identifier.h"
#include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "robx7_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "robx7_interfaces/srv/detail/sumar_dos_flotantes__struct.h"
#include "robx7_interfaces/srv/detail/sumar_dos_flotantes__functions.h"
#include "fastcdr/Cdr.h"

#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-parameter"
# ifdef __clang__
#  pragma clang diagnostic ignored "-Wdeprecated-register"
#  pragma clang diagnostic ignored "-Wreturn-type-c-linkage"
# endif
#endif
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif

// includes and forward declarations of message dependencies and their conversion functions

#if defined(__cplusplus)
extern "C"
{
#endif


// forward declare type support functions


using _SumarDosFlotantes_Request__ros_msg_type = robx7_interfaces__srv__SumarDosFlotantes_Request;

static bool _SumarDosFlotantes_Request__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const _SumarDosFlotantes_Request__ros_msg_type * ros_message = static_cast<const _SumarDosFlotantes_Request__ros_msg_type *>(untyped_ros_message);
  // Field name: a
  {
    cdr << ros_message->a;
  }

  // Field name: b
  {
    cdr << ros_message->b;
  }

  return true;
}

static bool _SumarDosFlotantes_Request__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  _SumarDosFlotantes_Request__ros_msg_type * ros_message = static_cast<_SumarDosFlotantes_Request__ros_msg_type *>(untyped_ros_message);
  // Field name: a
  {
    cdr >> ros_message->a;
  }

  // Field name: b
  {
    cdr >> ros_message->b;
  }

  return true;
}  // NOLINT(readability/fn_size)

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_robx7_interfaces
size_t get_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Request(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _SumarDosFlotantes_Request__ros_msg_type * ros_message = static_cast<const _SumarDosFlotantes_Request__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // field.name a
  {
    size_t item_size = sizeof(ros_message->a);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }
  // field.name b
  {
    size_t item_size = sizeof(ros_message->b);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

static uint32_t _SumarDosFlotantes_Request__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Request(
      untyped_ros_message, 0));
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_robx7_interfaces
size_t max_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Request(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;

  // member: a
  {
    size_t array_size = 1;

    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // member: b
  {
    size_t array_size = 1;

    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = robx7_interfaces__srv__SumarDosFlotantes_Request;
    is_plain =
      (
      offsetof(DataType, b) +
      last_member_size
      ) == ret_val;
  }

  return ret_val;
}

static size_t _SumarDosFlotantes_Request__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Request(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_SumarDosFlotantes_Request = {
  "robx7_interfaces::srv",
  "SumarDosFlotantes_Request",
  _SumarDosFlotantes_Request__cdr_serialize,
  _SumarDosFlotantes_Request__cdr_deserialize,
  _SumarDosFlotantes_Request__get_serialized_size,
  _SumarDosFlotantes_Request__max_serialized_size
};

static rosidl_message_type_support_t _SumarDosFlotantes_Request__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_SumarDosFlotantes_Request,
  get_message_typesupport_handle_function,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, robx7_interfaces, srv, SumarDosFlotantes_Request)() {
  return &_SumarDosFlotantes_Request__type_support;
}

#if defined(__cplusplus)
}
#endif

// already included above
// #include <cassert>
// already included above
// #include <limits>
// already included above
// #include <string>
// already included above
// #include "rosidl_typesupport_fastrtps_c/identifier.h"
// already included above
// #include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
// already included above
// #include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
// already included above
// #include "robx7_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
// already included above
// #include "robx7_interfaces/srv/detail/sumar_dos_flotantes__struct.h"
// already included above
// #include "robx7_interfaces/srv/detail/sumar_dos_flotantes__functions.h"
// already included above
// #include "fastcdr/Cdr.h"

#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-parameter"
# ifdef __clang__
#  pragma clang diagnostic ignored "-Wdeprecated-register"
#  pragma clang diagnostic ignored "-Wreturn-type-c-linkage"
# endif
#endif
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif

// includes and forward declarations of message dependencies and their conversion functions

#if defined(__cplusplus)
extern "C"
{
#endif


// forward declare type support functions


using _SumarDosFlotantes_Response__ros_msg_type = robx7_interfaces__srv__SumarDosFlotantes_Response;

static bool _SumarDosFlotantes_Response__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const _SumarDosFlotantes_Response__ros_msg_type * ros_message = static_cast<const _SumarDosFlotantes_Response__ros_msg_type *>(untyped_ros_message);
  // Field name: suma
  {
    cdr << ros_message->suma;
  }

  return true;
}

static bool _SumarDosFlotantes_Response__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  _SumarDosFlotantes_Response__ros_msg_type * ros_message = static_cast<_SumarDosFlotantes_Response__ros_msg_type *>(untyped_ros_message);
  // Field name: suma
  {
    cdr >> ros_message->suma;
  }

  return true;
}  // NOLINT(readability/fn_size)

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_robx7_interfaces
size_t get_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Response(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _SumarDosFlotantes_Response__ros_msg_type * ros_message = static_cast<const _SumarDosFlotantes_Response__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // field.name suma
  {
    size_t item_size = sizeof(ros_message->suma);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

static uint32_t _SumarDosFlotantes_Response__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Response(
      untyped_ros_message, 0));
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_robx7_interfaces
size_t max_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Response(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;

  // member: suma
  {
    size_t array_size = 1;

    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = robx7_interfaces__srv__SumarDosFlotantes_Response;
    is_plain =
      (
      offsetof(DataType, suma) +
      last_member_size
      ) == ret_val;
  }

  return ret_val;
}

static size_t _SumarDosFlotantes_Response__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_robx7_interfaces__srv__SumarDosFlotantes_Response(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_SumarDosFlotantes_Response = {
  "robx7_interfaces::srv",
  "SumarDosFlotantes_Response",
  _SumarDosFlotantes_Response__cdr_serialize,
  _SumarDosFlotantes_Response__cdr_deserialize,
  _SumarDosFlotantes_Response__get_serialized_size,
  _SumarDosFlotantes_Response__max_serialized_size
};

static rosidl_message_type_support_t _SumarDosFlotantes_Response__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_SumarDosFlotantes_Response,
  get_message_typesupport_handle_function,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, robx7_interfaces, srv, SumarDosFlotantes_Response)() {
  return &_SumarDosFlotantes_Response__type_support;
}

#if defined(__cplusplus)
}
#endif

#include "rosidl_typesupport_fastrtps_cpp/service_type_support.h"
#include "rosidl_typesupport_cpp/service_type_support.hpp"
// already included above
// #include "rosidl_typesupport_fastrtps_c/identifier.h"
// already included above
// #include "robx7_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "robx7_interfaces/srv/sumar_dos_flotantes.h"

#if defined(__cplusplus)
extern "C"
{
#endif

static service_type_support_callbacks_t SumarDosFlotantes__callbacks = {
  "robx7_interfaces::srv",
  "SumarDosFlotantes",
  ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, robx7_interfaces, srv, SumarDosFlotantes_Request)(),
  ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, robx7_interfaces, srv, SumarDosFlotantes_Response)(),
};

static rosidl_service_type_support_t SumarDosFlotantes__handle = {
  rosidl_typesupport_fastrtps_c__identifier,
  &SumarDosFlotantes__callbacks,
  get_service_typesupport_handle_function,
};

const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, robx7_interfaces, srv, SumarDosFlotantes)() {
  return &SumarDosFlotantes__handle;
}

#if defined(__cplusplus)
}
#endif
