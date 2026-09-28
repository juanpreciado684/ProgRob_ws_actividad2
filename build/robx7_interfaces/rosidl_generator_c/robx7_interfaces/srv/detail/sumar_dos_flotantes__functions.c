// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from robx7_interfaces:srv/SumarDosFlotantes.idl
// generated code does not contain a copyright notice
#include "robx7_interfaces/srv/detail/sumar_dos_flotantes__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

bool
robx7_interfaces__srv__SumarDosFlotantes_Request__init(robx7_interfaces__srv__SumarDosFlotantes_Request * msg)
{
  if (!msg) {
    return false;
  }
  // a
  // b
  return true;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Request__fini(robx7_interfaces__srv__SumarDosFlotantes_Request * msg)
{
  if (!msg) {
    return;
  }
  // a
  // b
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Request__are_equal(const robx7_interfaces__srv__SumarDosFlotantes_Request * lhs, const robx7_interfaces__srv__SumarDosFlotantes_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // a
  if (lhs->a != rhs->a) {
    return false;
  }
  // b
  if (lhs->b != rhs->b) {
    return false;
  }
  return true;
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Request__copy(
  const robx7_interfaces__srv__SumarDosFlotantes_Request * input,
  robx7_interfaces__srv__SumarDosFlotantes_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // a
  output->a = input->a;
  // b
  output->b = input->b;
  return true;
}

robx7_interfaces__srv__SumarDosFlotantes_Request *
robx7_interfaces__srv__SumarDosFlotantes_Request__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  robx7_interfaces__srv__SumarDosFlotantes_Request * msg = (robx7_interfaces__srv__SumarDosFlotantes_Request *)allocator.allocate(sizeof(robx7_interfaces__srv__SumarDosFlotantes_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(robx7_interfaces__srv__SumarDosFlotantes_Request));
  bool success = robx7_interfaces__srv__SumarDosFlotantes_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Request__destroy(robx7_interfaces__srv__SumarDosFlotantes_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    robx7_interfaces__srv__SumarDosFlotantes_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__init(robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  robx7_interfaces__srv__SumarDosFlotantes_Request * data = NULL;

  if (size) {
    data = (robx7_interfaces__srv__SumarDosFlotantes_Request *)allocator.zero_allocate(size, sizeof(robx7_interfaces__srv__SumarDosFlotantes_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = robx7_interfaces__srv__SumarDosFlotantes_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        robx7_interfaces__srv__SumarDosFlotantes_Request__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__fini(robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      robx7_interfaces__srv__SumarDosFlotantes_Request__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence *
robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * array = (robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence *)allocator.allocate(sizeof(robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__destroy(robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__are_equal(const robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * lhs, const robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!robx7_interfaces__srv__SumarDosFlotantes_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence__copy(
  const robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * input,
  robx7_interfaces__srv__SumarDosFlotantes_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(robx7_interfaces__srv__SumarDosFlotantes_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    robx7_interfaces__srv__SumarDosFlotantes_Request * data =
      (robx7_interfaces__srv__SumarDosFlotantes_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!robx7_interfaces__srv__SumarDosFlotantes_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          robx7_interfaces__srv__SumarDosFlotantes_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!robx7_interfaces__srv__SumarDosFlotantes_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


bool
robx7_interfaces__srv__SumarDosFlotantes_Response__init(robx7_interfaces__srv__SumarDosFlotantes_Response * msg)
{
  if (!msg) {
    return false;
  }
  // suma
  return true;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Response__fini(robx7_interfaces__srv__SumarDosFlotantes_Response * msg)
{
  if (!msg) {
    return;
  }
  // suma
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Response__are_equal(const robx7_interfaces__srv__SumarDosFlotantes_Response * lhs, const robx7_interfaces__srv__SumarDosFlotantes_Response * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // suma
  if (lhs->suma != rhs->suma) {
    return false;
  }
  return true;
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Response__copy(
  const robx7_interfaces__srv__SumarDosFlotantes_Response * input,
  robx7_interfaces__srv__SumarDosFlotantes_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // suma
  output->suma = input->suma;
  return true;
}

robx7_interfaces__srv__SumarDosFlotantes_Response *
robx7_interfaces__srv__SumarDosFlotantes_Response__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  robx7_interfaces__srv__SumarDosFlotantes_Response * msg = (robx7_interfaces__srv__SumarDosFlotantes_Response *)allocator.allocate(sizeof(robx7_interfaces__srv__SumarDosFlotantes_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(robx7_interfaces__srv__SumarDosFlotantes_Response));
  bool success = robx7_interfaces__srv__SumarDosFlotantes_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Response__destroy(robx7_interfaces__srv__SumarDosFlotantes_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    robx7_interfaces__srv__SumarDosFlotantes_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__init(robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  robx7_interfaces__srv__SumarDosFlotantes_Response * data = NULL;

  if (size) {
    data = (robx7_interfaces__srv__SumarDosFlotantes_Response *)allocator.zero_allocate(size, sizeof(robx7_interfaces__srv__SumarDosFlotantes_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = robx7_interfaces__srv__SumarDosFlotantes_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        robx7_interfaces__srv__SumarDosFlotantes_Response__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__fini(robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      robx7_interfaces__srv__SumarDosFlotantes_Response__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence *
robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * array = (robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence *)allocator.allocate(sizeof(robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__destroy(robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__are_equal(const robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * lhs, const robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!robx7_interfaces__srv__SumarDosFlotantes_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence__copy(
  const robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * input,
  robx7_interfaces__srv__SumarDosFlotantes_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(robx7_interfaces__srv__SumarDosFlotantes_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    robx7_interfaces__srv__SumarDosFlotantes_Response * data =
      (robx7_interfaces__srv__SumarDosFlotantes_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!robx7_interfaces__srv__SumarDosFlotantes_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          robx7_interfaces__srv__SumarDosFlotantes_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!robx7_interfaces__srv__SumarDosFlotantes_Response__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
