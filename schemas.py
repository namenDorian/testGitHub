"""
schemas.py : les CONTRATS de l'API (modèles Pydantic).

Ne pas confondre :
  - models.py  -> la forme des TABLES en base de données
  - schemas.py -> la forme du JSON reçu / renvoyé par l'API

Pour chaque ressource on a généralement :
  XxxCreate : JSON attendu pour POST (et PUT : remplacement complet)
  XxxUpdate : JSON attendu pour PATCH (tous les champs sont optionnels)
  XxxRead   : JSON renvoyé au client (inclut l'id généré par la base)

Pydantic valide automatiquement : type, longueur, bornes, format e-mail...
En cas d'erreur, FastAPI répond tout seul 422 avec le détail.
"""
from datetime import time

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import RoomType, Weekday


# ----------------------------------------------------------------- Professeurs
class ProfessorCreate(BaseModel):
    first_name: str = Field(min_length=2, max_length=50, examples=["Issa"])
    last_name: str = Field(min_length=2, max_length=50, examples=["Compaoré"])
    email: EmailStr = Field(examples=["issa.compaore@bit.bf"])
    department: str = Field(min_length=2, max_length=80, examples=["Informatique"])


class ProfessorUpdate(BaseModel):
    """PATCH : on n'envoie que les champs à modifier."""
    first_name: str | None = Field(default=None, min_length=2, max_length=50)
    last_name: str | None = Field(default=None, min_length=2, max_length=50)
    email: EmailStr | None = None
    department: str | None = Field(default=None, min_length=2, max_length=80)


class ProfessorRead(ProfessorCreate):
    id: int
    # from_attributes=True : Pydantic peut lire directement un objet SQLAlchemy
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------- Salles
class RoomCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50, examples=["Salle B101"])
    building: str = Field(min_length=1, max_length=50, examples=["Bâtiment B"])
    capacity: int = Field(gt=0, le=1000, examples=[40])  # gt=0 : strictement positif
    room_type: RoomType = RoomType.classroom


class RoomUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=50)
    building: str | None = Field(default=None, min_length=1, max_length=50)
    capacity: int | None = Field(default=None, gt=0, le=1000)
    room_type: RoomType | None = None


class RoomRead(RoomCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------------------- Cours
class CourseCreate(BaseModel):
    # Pattern : 2 à 4 lettres majuscules puis 1 à 4 chiffres (INF201, MAT2...)
    code: str = Field(pattern=r"^[A-Z]{2,4}[0-9]{1,4}$", examples=["INF201"])
    title: str = Field(min_length=3, max_length=120, examples=["Algorithmique avancée"])
    credits: int = Field(ge=1, le=30, examples=[6])
    expected_students: int = Field(default=30, ge=1, le=500)
    professor_id: int = Field(examples=[1])


class CourseUpdate(BaseModel):
    code: str | None = Field(default=None, pattern=r"^[A-Z]{2,4}[0-9]{1,4}$")
    title: str | None = Field(default=None, min_length=3, max_length=120)
    credits: int | None = Field(default=None, ge=1, le=30)
    expected_students: int | None = Field(default=None, ge=1, le=500)
    professor_id: int | None = None


class CourseRead(CourseCreate):
    id: int
    professor: ProfessorRead  # le professeur est renvoyé imbriqué dans le cours
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------- Séances
class SessionCreate(BaseModel):
    course_id: int = Field(examples=[5])
    room_id: int = Field(examples=[4])
    day: Weekday = Field(examples=["wednesday"])
    # Pydantic convertit "08:00" en objet datetime.time
    start_time: time = Field(examples=["08:00"])
    end_time: time = Field(examples=["10:00"])


class SessionUpdate(BaseModel):
    course_id: int | None = None
    room_id: int | None = None
    day: Weekday | None = None
    start_time: time | None = None
    end_time: time | None = None


class SessionRead(BaseModel):
    id: int
    day: Weekday
    start_time: time
    end_time: time
    course: CourseRead  # cours + professeur imbriqués
    room: RoomRead      # salle imbriquée
    model_config = ConfigDict(from_attributes=True)
