from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.expenses import Expense
from app.schemas.expense import ExpensesRequestDto, ExpensesResponseDto
from app.schemas.api import ApiResponse

expenses_router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"]
)

# Create expenses
@expenses_router.post("/", status_code=status.HTTP_201_CREATED, response_model=ApiResponse)
def create_expense(
    expense_request_dto: ExpensesRequestDto, 
    db: Session = Depends(get_db)
):
    new_expense = Expense(
        title=expense_request_dto.title,
        description=expense_request_dto.description,
        amount=expense_request_dto.amount,
        show=expense_request_dto.show
    )

    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    print("New Expense created with id:", new_expense.id)

    expense_data = ExpensesResponseDto.model_validate(new_expense).model_dump(mode="json")

    return ApiResponse(
        status="success", 
        message="Expense created successfully",
        data={"expense": expense_data}
    )


# Get all Expenses
@expenses_router.get("/", response_model=ApiResponse, status_code=status.HTTP_200_OK)
def get_all_data(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    expense_data = [
        ExpensesResponseDto.model_validate(e).model_dump(mode="json")
        for e in expenses
    ]
    return ApiResponse(
        status="success",
        message="Expenses retrieved successfully",
        data={"expenses": expense_data}
    )


# search expenses (Specific routes like /search must be defined BEFORE /{expense_id})
@expenses_router.get("/search", response_model=ApiResponse)
def search_expenses(title: str, db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.title.ilike(f"%{title}%")).all()
    expense_data = [
        ExpensesResponseDto.model_validate(e).model_dump(mode="json")
        for e in expenses
    ]
    return ApiResponse(
        status="success",
        message="Expenses retrieved successfully",
        data={"expenses": expense_data}
    )


# Get Expense by id
@expenses_router.get("/{expense_id}", response_model=ApiResponse, status_code=status.HTTP_200_OK)
def get_data_by_id(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found"
        )
        
    expense_data = ExpensesResponseDto.model_validate(expense).model_dump(mode="json")
    
    return ApiResponse(
        status="success",
        message="Expense retrieved successfully",
        data={"expense": expense_data}
    )


# update expenses by id
@expenses_router.put("/{id}", response_model=ApiResponse, status_code=status.HTTP_200_OK)
def update_expense(id: int, expense_request_dto: ExpensesRequestDto, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == id).first()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    expense.title = expense_request_dto.title
    expense.description = expense_request_dto.description
    expense.amount = expense_request_dto.amount
    expense.show = expense_request_dto.show

    db.commit()
    db.refresh(expense)

    return ApiResponse(
        status="success",
        message="Expense updated successfully",
        data={"expense": ExpensesResponseDto.model_validate(expense).model_dump(mode="json")}
    )


# delete expense by id
@expenses_router.delete("/{id}", response_model=ApiResponse, status_code=status.HTTP_200_OK)
def delete_expense_by_id(id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == id).first()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    db.delete(expense)
    db.commit()

    return ApiResponse(
        status="success",
        message="Expense deleted successfully",
        data={"id": id}
    )
