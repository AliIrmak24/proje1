from pydantic import BaseModel, Field, model_validator
from typing import List, Literal, Optional

class ReadingSource(BaseModel):
    title: str
    author: str
    url: str
    license: str

class KeyWord(BaseModel):
    word: str
    translation: str

class ReadingQuestion(BaseModel):
    question: str
    options: List[str] = Field(min_length=2, max_length=4)
    answer: int

    @model_validator(mode="after")
    def answer_in_options(self):
        if not 0 <= self.answer < len(self.options):
            raise ValueError("Cevap, şıklardan biri olmalı")
        return self

class ReadingArticle(BaseModel):
    id: str
    title: str
    turkish_title: str
    level: Literal["A1", "A2", "B1", "B2", "C1", "C2"]
    category: str
    content: str  # Paragraflar boş satırla ayrılır
    turkish_summary: str
    key_words: List[KeyWord]
    questions: List[ReadingQuestion] = Field(min_length=1)
    source: Optional[ReadingSource] = None  # Boşsa SözEğitim için yazılmış özgün metindir
