from itertools import count
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field, field_validator

app = FastAPI(
    title="NaijaChop Food Ordering API",
    description="A REST API for managing meals and customer food orders.",
    version="1.0.0",
)

meals: list[dict] = [
    {
        "id": 1,
        "name": "Jollof Rice",
        "description": "Delicious Nigerian party jollof rice",
        "price": 3500,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 2,
        "name": "Egusi Soup",
        "description": "Traditional Nigerian egusi soup",
        "price": 2500,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 3,
        "name": "Chicken Burger",
        "description": "Fresh burger with grilled chicken",
        "price": 4000,
        "category": "continental",
        "is_available": True,
    },
    {
        "id": 4,
        "name": "Meat Pie",
        "description": "Freshly baked Nigerian meat pie",
        "price": 1000,
        "category": "snacks",
        "is_available": False,
    },
]
orders: list[dict] = []
next_meal_id = count(start=max(meal["id"] for meal in meals) + 1)
next_order_id = count(1)


def non_empty_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("This field cannot be empty")
    return value


class MealCreate(BaseModel):
    name: str = Field(min_length=2)
    description: str = Field(min_length=1)
    price: float = Field(gt=0, allow_inf_nan=False)
    category: str = Field(min_length=1)
    is_available: bool = True

    @field_validator("name", "description", "category")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return non_empty_text(value)

    @field_validator("name")
    @classmethod
    def validate_name_length(cls, value: str) -> str:
        if len(value) < 2:
            raise ValueError("Meal name must contain at least 2 characters")
        return value


class MealUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2)
    description: str | None = Field(default=None, min_length=1)
    price: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    category: str | None = Field(default=None, min_length=1)
    is_available: bool | None = None

    @field_validator("name", "description", "category")
    @classmethod
    def validate_optional_text(cls, value: str | None) -> str | None:
        return non_empty_text(value) if value is not None else value

    @field_validator("name")
    @classmethod
    def validate_name_length(cls, value: str | None) -> str | None:
        if value is not None and len(value) < 2:
            raise ValueError("Meal name must contain at least 2 characters")
        return value


class MealResponse(BaseModel):
    id: int
    name: str
    description: str
    price: float
    category: str
    is_available: bool


class Customer(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    phone: str = Field(min_length=7)

    @field_validator("name", "phone")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return non_empty_text(value)


class DeliveryAddress(BaseModel):
    street: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=1)

    @field_validator("street", "city", "state")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return non_empty_text(value)


class OrderedMeal(BaseModel):
    meal_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


OrderStatus = Literal["pending", "processing", "completed", "cancelled"]


class OrderCreate(BaseModel):
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal] = Field(min_length=1)
    payment_method: str = Field(min_length=1)

    @field_validator("payment_method")
    @classmethod
    def validate_payment_method(cls, value: str) -> str:
        return non_empty_text(value)


class OrderUpdate(BaseModel):
    customer: Customer | None = None
    delivery_address: DeliveryAddress | None = None
    items: list[OrderedMeal] | None = Field(default=None, min_length=1)
    payment_method: str | None = None
    status: OrderStatus | None = None

    @field_validator("payment_method")
    @classmethod
    def validate_payment_method(cls, value: str | None) -> str | None:
        return non_empty_text(value) if value is not None else value


class OrderResponse(BaseModel):
    order_id: int
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal]
    total_amount: float
    payment_method: str
    status: OrderStatus


def get_meal_by_id(meal_id: int) -> dict | None:
    return next((meal for meal in meals if meal["id"] == meal_id), None)


def get_order_by_id(order_id: int) -> dict | None:
    return next((order for order in orders if order["order_id"] == order_id), None)


def calculate_total(items: list[OrderedMeal]) -> float:
    total = 0.0
    for item in items:
        meal = get_meal_by_id(item.meal_id)
        if meal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Meal with ID {item.meal_id} does not exist.",
            )
        if not meal["is_available"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Meal '{meal['name']}' is currently unavailable.",
            )
        total += meal["price"] * item.quantity
    return total


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Welcome to NaijaChop Food Ordering API", "status": "success"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy", "message": "NaijaChop API is running successfully"}


@app.get("/meals", response_model=list[MealResponse])
def get_all_meals(
    category: str | None = None,
    is_available: bool | None = None,
    search: str | None = None,
) -> list[dict]:
    result = meals.copy()
    if category:
        result = [
            meal for meal in result
            if meal["category"].lower() == category.strip().lower()
        ]
    if is_available is not None:
        result = [meal for meal in result if meal["is_available"] is is_available]
    if search:
        result = [
            meal for meal in result
            if search.strip().lower() in meal["name"].lower()
        ]
    return result


@app.get("/meals/{meal_id}", response_model=MealResponse)
def get_single_meal(meal_id: int) -> dict:
    meal = get_meal_by_id(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Meal not found")
    return meal


@app.post(
    "/meals",
    response_model=MealResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_meal(meal: MealCreate) -> dict:
    new_meal = {"id": next(next_meal_id), **meal.model_dump()}
    meals.append(new_meal)
    return new_meal


@app.put("/meals/{meal_id}", response_model=MealResponse)
def update_meal(meal_id: int, updated_data: MealUpdate) -> dict:
    meal = get_meal_by_id(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Meal not found")
    meal.update(updated_data.model_dump(exclude_unset=True, exclude_none=True))
    return meal


@app.delete("/meals/{meal_id}")
def delete_meal(meal_id: int) -> dict[str, str | int]:
    meal = get_meal_by_id(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Meal not found")
    meals.remove(meal)
    return {"message": "Meal deleted successfully", "meal_id": meal_id}


@app.get("/orders", response_model=list[OrderResponse])
def get_all_orders(
    order_status: str | None = Query(default=None, alias="status"),
    customer_email: str | None = None,
) -> list[dict]:
    result = orders.copy()
    if order_status:
        result = [
            order for order in result
            if order["status"].lower() == order_status.strip().lower()
        ]
    if customer_email:
        result = [
            order for order in result
            if order["customer"]["email"].lower() == customer_email.strip().lower()
        ]
    return result


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_single_order(order_id: int) -> dict:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order(order_data: OrderCreate) -> dict:
    total = calculate_total(order_data.items)
    new_order = {
        "order_id": next(next_order_id),
        "customer": order_data.customer.model_dump(),
        "delivery_address": order_data.delivery_address.model_dump(),
        "items": [item.model_dump() for item in order_data.items],
        "total_amount": total,
        "payment_method": order_data.payment_method,
        "status": "pending",
    }
    orders.append(new_order)
    return new_order


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(order_id: int, updated_data: OrderUpdate) -> dict:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    update_fields = updated_data.model_dump(exclude_unset=True, exclude_none=True)
    if "items" in update_fields:
        new_items = [OrderedMeal(**item) for item in update_fields.pop("items")]
        order["total_amount"] = calculate_total(new_items)
        order["items"] = [item.model_dump() for item in new_items]
    order.update(update_fields)
    return order


@app.delete("/orders/{order_id}", response_model=OrderResponse)
def cancel_order(order_id: int) -> dict:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    order["status"] = "cancelled"
    return order
