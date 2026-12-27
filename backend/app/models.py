import uuid
from datetime import date, datetime
from typing import Optional
from sqlalchemy import (
    JSON,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .database import Base

JSONType = JSON().with_variant(JSONB(), "postgresql")

def _new_uuid() -> str:
    return str(uuid.uuid4())

class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = (
        CheckConstraint(
            "difficulty IS NULL OR difficulty IN ('leicht', 'mittel', 'schwer')",
            name="ck_recipes_difficulty"
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    instructions: Mapped[list[str]] = mapped_column(JSONType, nullable=False)
    sauce_instructions: Mapped[Optional[list[str]]] = mapped_column(JSONType, nullable=True, default=list)

    calories: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    prep_time: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cook_time: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    servings: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Source 
    source: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    difficulty: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )
    recipe_tags: Mapped[list["RecipeTag"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )
    tags: Mapped[list["Tag"]] = relationship(
        secondary="recipe_tags",
        viewonly=True,
    )
    meal_plan_entries: Mapped[list["MealPlanEntry"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )
    cook_logs: Mapped[list["CookLog"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )

class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    name: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="ingredient"
    )

class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    name: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    recipe_tags: Mapped[list["RecipeTag"]] = relationship(
        back_populates="tag", cascade="all, delete-orphan"
    )
    recipes: Mapped[list["Recipe"]] = relationship(
        secondary="recipe_tags",
        viewonly=True,
    )

class Unit(Base):
    __tablename__ = "units"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="unit"
    )

class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    recipe_id: Mapped[str] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True)
    ingredient_id: Mapped[str] = mapped_column(String(36), ForeignKey("ingredients.id", ondelete="RESTRICT"), primary_key=True)
    unit_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("units.id", ondelete="SET NULL"), nullable=True)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)

    recipe: Mapped["Recipe"] = relationship(
        back_populates="recipe_ingredients"
    )
    ingredient: Mapped["Ingredient"] = relationship(
        back_populates="recipe_ingredients"
    )
    unit: Mapped[Optional["Unit"]] = relationship(
        back_populates="recipe_ingredients"
    )

class RecipeTag(Base):
    __tablename__ = "recipe_tags"

    recipe_id: Mapped[str] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[str] = mapped_column(String(36), ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)

    recipe: Mapped["Recipe"] = relationship(back_populates="recipe_tags")
    tag: Mapped["Tag"] = relationship(back_populates="recipe_tags")

class MealPlanEntry(Base):
    __tablename__ = "meal_plan_entries"
    __table_args__ = (
        CheckConstraint(
            "meal_type IN ('Frühstück', 'Mittag', 'Abend', 'Snack')",
            name="ck_meal_plan_meal_type",
        ),
        CheckConstraint(
            "status IN ('geplant', 'gekocht', 'ausgelassen')",
            name="ck_meal_plan_status",
        ),
        Index("ix_meal_plan_date_status", "planned_date", "status"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    recipe_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("recipes.id", ondelete="CASCADE"), index=True, nullable=False
    )
    planned_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    meal_type: Mapped[str] = mapped_column(String(20), nullable=False, default="Abend")
    servings: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="geplant")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    recipe: Mapped["Recipe"] = relationship(back_populates="meal_plan_entries")
    cook_log: Mapped[Optional["CookLog"]] = relationship(
        back_populates="meal_plan_entry", uselist=False
    )

class CookLog(Base):
    __tablename__ = "cook_logs"
    __table_args__ = (
        CheckConstraint(
            "rating IS NULL OR (rating >= 1 AND rating <= 5)",
            name="ck_cook_logs_rating",
        ),
        Index("ix_cook_logs_recipe_cooked_at", "recipe_id", "cooked_at"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True,
    default=_new_uuid)
    recipe_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("recipes.id", ondelete="CASCADE"), index=True,
        nullable=False
    )
    meal_plan_entry_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("meal_plan_entries.id", ondelete="SET NULL"),
        unique=True,
        nullable=True,
    )
    cooked_at: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    servings: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    recipe: Mapped["Recipe"] = relationship(back_populates="cook_logs")
    meal_plan_entry: Mapped[Optional["MealPlanEntry"]] = relationship(
        back_populates="cook_log"
    )
