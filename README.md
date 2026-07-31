# IMDB-style REST API (Django + Django REST Framework)

A small but complete REST API that models an IMDB / streaming watchlist. It's
built as a learning project to show how the core pieces of Django REST Framework
fit together:

| Concept | Where it lives |
|---|---|
| **Models** | `watchlist/models.py` (`StreamPlatform`, `Movie`, `Review`) |
| **Serializers + validations** | `watchlist/serializers.py` |
| **Views** | `watchlist/views.py` (ViewSet + generic class-based views) |
| **Authentication** | Token auth (`register` / `login`) |
| **Permissions** | `watchlist/permissions.py` (admin-only writes, author-only edits) |
| **Routing** | `watchlist/urls.py`, `imdb_project/urls.py` |
| **Tests** | `watchlist/tests.py` |

## Data model

```
StreamPlatform (Netflix, Prime Video, ...)
      │ 1
      │
      │ N
   Movie (title, storyline, avg_rating, ...)
      │ 1
      │
      │ N
   Review (rating 1-5, description, review_user)
```

- A `Movie` belongs to one `StreamPlatform`.
- A `Review` belongs to one `Movie` and one `User`.
- A user can review a given movie **only once** (`unique_together`), and the
  movie's `avg_rating` / `number_rating` are updated automatically on new reviews.

## Setup

```bash
cd django-imdb-restapi
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser        # for admin writes + /admin
python manage.py runserver
```

The API is served under `http://127.0.0.1:8000/api/`.
The browsable API and Django admin are also available at `/api-auth/` and `/admin/`.

## Authentication

This project uses **DRF Token Authentication**.

1. Register (returns a token immediately):

```bash
curl -X POST http://127.0.0.1:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"StrongPass123!","password2":"StrongPass123!"}'
```

2. Or log in an existing user to get a token:

```bash
curl -X POST http://127.0.0.1:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","password":"StrongPass123!"}'
```

3. Send the token on protected requests:

```bash
-H "Authorization: Token <your-token>"
```

## Endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/api/register/` | public | Create user, returns token |
| POST | `/api/login/` | public | Returns token |
| GET | `/api/platforms/` | public | List platforms |
| POST/PUT/DELETE | `/api/platforms/`, `/api/platforms/{id}/` | admin | Manage platforms |
| GET | `/api/movies/` | public | List movies (`?platform=1&title=inc`) |
| POST | `/api/movies/` | admin | Create movie |
| GET/PUT/DELETE | `/api/movies/{id}/` | read: public / write: admin | Movie detail |
| GET | `/api/movies/{id}/reviews/` | public | List a movie's reviews |
| POST | `/api/movies/{id}/reviews/create/` | authenticated | Add a review (once per user) |
| GET/PUT/DELETE | `/api/reviews/{id}/` | read: public / write: author or admin | Review detail |

## Validation rules (examples)

- `rating` must be between **1 and 5** (model + serializer validators).
- A movie's `title` and `storyline` cannot be identical (object-level `validate`).
- Registration checks password confirmation, email uniqueness, and runs Django's
  password strength validators.
- One review per user per movie is enforced at both the DB and view level.

## Permissions summary

- **`IsAuthenticatedOrReadOnly`** is the global default.
- **`IsAdminOrReadOnly`** — only staff users can create/edit platforms & movies.
- **`IsReviewUserOrReadOnly`** — only a review's author (or an admin) can edit/delete it.

## Running the tests

```bash
source venv/bin/activate
python manage.py test
```

## Quick end-to-end example

```bash
# 1. register and capture the token
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"StrongPass123!","password2":"StrongPass123!"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['token'])")

# 2. post a review (auth required)
curl -X POST http://127.0.0.1:8000/api/movies/1/reviews/create/ \
  -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"rating":5,"description":"Mind-bending!"}'
```
