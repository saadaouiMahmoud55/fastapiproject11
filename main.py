from typing import List

from fastapi import FastAPI, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Allow the Angular frontend (localhost:4200) to call this API during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Article(BaseModel):
    """Modèle Pydantic représentant un article (accessoire téléphonique).

    Attributes:
        id: identifiant unique de l'article
        nom: nom de l'article
        prix: prix en euros
        description: brève description
    """

    id: int
    nom: str
    prix: float
    description: str


# Données en mémoire (liste d'exemples). Pour une vraie application,
# on remplacerait cela par une base de données.
articles: List[Article] = [
    Article(id=1, nom="Coque iPhone 13", prix=25.0, description="Coque transparente silicone"),
    Article(id=2, nom="Chargeur Samsung 25W", prix=40.0, description="Chargeur rapide original"),
    Article(id=3, nom="Ecouteurs Bluetooth", prix=60.0, description="Ecouteurs sans fil avec micro"),
]


@app.get("/articles", response_model=List[Article])
def get_articles():
    """Retourne la liste complète des articles."""
    return articles


@app.get("/articles/{article_id}", response_model=Article)
def get_article(article_id: int):
    """Retourne un article par son `article_id` ou lève une 404 si introuvable."""
    for article in articles:
        if article.id == article_id:
            return article
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article non trouvé")


@app.post("/articles", status_code=status.HTTP_201_CREATED, response_model=Article)
def add_article(article: Article):
    """Ajoute un nouvel article en mémoire. Vérifie l'unicité de l'ID."""
    # Vérifier que l'ID n'existe pas déjà
    if any(a.id == article.id for a in articles):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un article avec cet id existe déjà",
        )
    articles.append(article)
    return article


@app.put("/articles/{article_id}", response_model=Article)
async def update_article(article_id: int, request: Request):
    """Met à jour un article existant. Lit le JSON reçu et le valide.

    Cette version asynchrone lit explicitement le corps pour diagnostiquer
    d'éventuelles erreurs de parsing côté client (utiles pour le débogage).
    """
    try:
        body = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Erreur parsing JSON: {exc}")

    # Construire un Article à partir du JSON reçu (cela validera les types)
    try:
        updated_article = Article(**body)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Validation error: {exc}")

    for index, article in enumerate(articles):
        if article.id == article_id:
            updated = updated_article.copy()
            updated.id = article_id
            articles[index] = updated
            return updated
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article non trouvé")


@app.delete("/articles/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_article(article_id: int):
    """Supprime un article existant. Retourne 204 No Content si succès."""
    for article in articles:
        if article.id == article_id:
            articles.remove(article)
            return
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article non trouvé")