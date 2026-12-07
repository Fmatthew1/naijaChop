Build a REST API for a food business called **NaijaChop**. The API should allow users to manage meals and customer orders.

Users should be able to create, retrieve, update, filter and delete meals. They should also be able to place food orders, retrieve order information, update existing orders and cancel orders.

All data must be stored in Python lists and dictionaries (in-memory storage).

## 5. Pydantic Requirements

Create appropriate Pydantic models for handling meal creation, updates, responses and orders.

Your models should include:

- Meal creation and update models.
- Customer information model.
- Delivery address model.
- Ordered meal model.
- Order creation and update models.
- Order response model.

Use nested Pydantic models when defining customer information, delivery addresses and ordered meals within an order.

### Field Validation

Implement suitable validation rules, including:

- Meal names must contain at least 2 characters.
- Meal prices must be greater than zero.
- Meal descriptions should not be empty.
- Meal availability must be a boolean.
- Customer names must not be empty.
- Customer email addresses must be valid.
- Ordered meal quantities must be greater than zero.

## 6. Business Logic Requirements

Your API should implement the following rules:

1. Every meal and order must have a unique ID.
2. Customers can only order meals that exist and are available.
3. An order must contain at least one meal.
4. The total amount of an order should be calculated based on the prices and quantities of the selected meals.
5. Orders should have a default status of `pending`.
6. When an order is cancelled, its status should be updated to `cancelled`.
7. Customers should not be able to order unavailable meals.

## 7. Error Handling

Your API should:

- Return `404 Not Found` when a meal or order does not exist.
- Return appropriate HTTP status codes for successful operations.
- Reject invalid request data using Pydantic validation.
- Return meaningful error messages when a customer attempts to order an unavailable or non-existent meal.
- Handle attempts to update or delete records that do not exist.

## 8. Technical Requirements

- Use FastAPI to build the API.
- Use Pydantic for request validation and response models.
- Use Python lists and dictionaries for in-memory storage.
- Implement GET, POST, PUT and DELETE operations.
- Use path parameters and query parameters appropriately.
- Use nested Pydantic models where necessary.
- Use HTTPException or appropriate response handling for errors.
- Organise your code properly and use meaningful variable and function names.
