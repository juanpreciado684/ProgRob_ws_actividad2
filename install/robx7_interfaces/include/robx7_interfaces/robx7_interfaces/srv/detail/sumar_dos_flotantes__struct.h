// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from robx7_interfaces:srv/SumarDosFlotantes.idl
// generated code does not contain a copyright notice

#ifndef ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__STRUCT_H_
#define ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/SumarDosFlotantes in the package robx7_interfaces.
typedef struct robx7_interfaces__srv__SumarDosFlotantes_Request
{
  float a;
  float b;
} robx7_interfaces__srv__SumarDosFlotantes_Request;

// Struct for a sequence of robx7_interfaces__srv__SumarDosFlotantes_Request.
typedef struct robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence
{
  robx7_interfaces__srv__SumarDosFlotantes_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence;


// Constants defined in the message

/// Struct defined in srv/SumarDosFlotantes in the package robx7_interfaces.
typedef struct robx7_interfaces__srv__SumarDosFlotantes_Response
{
  float suma;
} robx7_interfaces__srv__SumarDosFlotantes_Response;

// Struct for a sequence of robx7_interfaces__srv__SumarDosFlotantes_Response.
typedef struct robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence
{
  robx7_interfaces__srv__SumarDosFlotantes_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // ROBX7_INTERFACES__SRV__DETAIL__SUMAR_DOS_FLOTANTES__STRUCT_H_
