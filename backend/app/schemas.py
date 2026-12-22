from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional, Literal
from datetime import date, datetime


# Ingredient Schemas
class IngredientBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class IngredientCreate(IngredientBase):
    pass


class IngredientUpdate(IngredientBase):
    pass


class IngredientRead(IngredientBase):
    id: str
    model_config = ConfigDict(from_attributes=True)

# Unit Schemas
class UnitBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)

class UnitCreate(UnitBase):
    pass

class UnitUpdate(UnitBase):
    pass

class UnitRead(UnitBase):
    id: str
    model_config = ConfigDict(from_attributes=True)

# Tag Schemas
class TagBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class TagCreate(TagBase):
    pass

class TagUpdate(TagBase):
    pass

class TagRead(TagBase):
    id: str
    model_config = ConfigDict(from_attributes=True)

RecipeDifficulty = Literal["leicht", "mittel", "schwer"]
MealType = Literal["Frühstück", "Mittag", "Abend", "Snack"]
MealPlanStatus = Literal["geplant", "gekocht", "ausgelassen"]

# RecipeIngredient Schemas
class RecipeIngredientInput(BaseModel):
    """Coming IN (inside POST /recipes/ or PUT /recipes/{id})."""
    ingredient_name: str = Field(min_length=1, max_length=255)
    quantity: float = Field(gt=0)
    unit_name: Optional[str] = Field(default=None, max_length=50)


class RecipeIngredientRead(BaseModel):
    """Going OUT (inside GET /recipes/ and GET /recipes/{id})."""
    ingredient: IngredientRead
    quantity: float
    unit: Optional[UnitRead] = None
    model_config = ConfigDict(from_attributes=True)


# Recipe Schemas 
class RecipeBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    instructions: list[str] = Field(min_length=1)
    sauce_instructions: Optional[list[str]] = Field(default_factory=list)
    calories: Optional[int] = Field(default=None, ge=0)
    prep_time: Optional[int] = Field(default=None, ge=0)
    cook_time: Optional[int] = Field(default=None, ge=0)
    servings: Optional[int] = Field(default=None, gt=0)
    source: Optional[str] = Field(default=None, max_length=100)
    source_url: Optional[str] = Field(default=None, max_length=500)
    external_id: Optional[str] = Field(default=None, max_length=100)
    image_url: Optional[str] = Field(default=None, max_length=500)
    difficulty: Optional[RecipeDifficulty] = None


class _RecipeWriteMixin(BaseModel):
    """Shared input fields + validation for Create and Update."""
    tags: list[str] = Field(default_factory=list)
    ingredients: list[RecipeIngredientInput] = Field(default_factory=list)
    @field_validator("ingredients")
    @classmethod
    def no_duplicate_ingredients(
        cls, items: list[RecipeIngredientInput]
    ) -> list[RecipeIngredientInput]:
        seen: set[str] = set()
        for item in items:
            key = item.ingredient_name.strip().lower()
            if key in seen:
                raise ValueError(
			f"Duplicate ingredient in recipe: '{item.ingredient_name}'"
                )
            seen.add(key)
        return items

class RecipeCreate(RecipeBase, _RecipeWriteMixin):
    pass

class RecipeUpdate(RecipeBase):
    pass

class RecipeSummary(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    calories: Optional[int] = None
    prep_time: Optional[int] = None
    cook_time: Optional[int] = None
    servings: Optional[int] = None
    source: Optional[str] = None
    image_url: Optional[str] = None
    difficulty: Optional[RecipeDifficulty] = None
    tags: list[TagRead] = Field(default_factory=list)
    cook_count: int = 0
    last_cooked_at: Optional[date] = None
    avg_rating: Optional[float] = None
    model_config = ConfigDict(from_attributes=True)

class RecipeRead(RecipeBase):
    id: str
    created_at: datetime
    updated_at: datetime
    ingredients: list[RecipeIngredientRead] = Field(default_factory=list)
    tags: list[TagRead] = Field(default_factory=list)
    cook_count: int = 0
    last_cooked_at: Optional[date] = None
    avg_rating: Optional[float] = None
    model_config = ConfigDict(from_attributes=True)
