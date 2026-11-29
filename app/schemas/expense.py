from pydantic import BaseModel, Field
from datetime import datetime
class ExpensesRequestDto(BaseModel):
    
    title: str = Field(...,description="The title of expenses")
    amount: float = Field(...,description="The amount of expenses")
    description: str | None = Field(default=None, description="The description of expenses")
    show: bool = True 


class ExpensesResponseDto(BaseModel):
    id: int = Field(...,description="The id of the expenses")
    title: str= Field(...,description="The title pf the expenses")
    amount: float = Field(...,description="The amount of the expenses")
    description: str | None = Field(default=None, description="The description of the expenses")
    show: bool = Field(...,description="Whether the expenses should be shown")
    created_at: datetime = Field(...,description="The creation ate of the expenses")


    model_config={
        "from_attributes":True
    }