# TaskBoard

System zarzadzania projektami i zadaniami rozwijany na laboratoriach przedmiotu
Podstawy programowania aplikacji webowych.

## Uruchomienie

PostgreSQL w kontenerze:

```bash
docker run -d --name taskboard-db \
  -e POSTGRES_USER=taskboard \
  -e POSTGRES_PASSWORD=taskboard \
  -e POSTGRES_DB=taskboard \
  -p 127.0.0.1:5432:5432 \
  -v taskboard-pgdata:/var/lib/postgresql \
  postgres:18
```

API:

```bash
uv sync
uv run alembic upgrade head
uv run python -m app.seed
uv run fastapi dev app/main.py
```

API i frontend dzialaja pod jednym adresem: http://127.0.0.1:8000/.
FastAPI serwuje pliki katalogu `frontend/`, wiec nie potrzeba osobnego serwera
frontendowego ani konfiguracji `TASKBOARD_CORS_ORIGINS`. Vue 3 jest dolaczony
lokalnie w `frontend/vendor/vue.esm-browser.js`; aplikacja nie pobiera bibliotek
z CDN.

Kontrola kontraktu, przy uruchomionym API:

```bash
./check-api.sh
```

## Zasoby

| Metoda | Sciezka | Sukces | Bledy |
|---|---|---|---|
| GET | `/projects` | 200 | 401 |
| POST | `/projects` | 201 | 401, 409, 422 |
| GET | `/projects/{project_id}` | 200 | 401, 404 |
| PATCH | `/projects/{project_id}` | 200 | 401, 404, 409, 422 |
| DELETE | `/projects/{project_id}` | 204 | 401, 404, 409 |
| GET | `/projects/{project_id}/members` | 200 | 401, 403, 404 |
| POST | `/projects/{project_id}/members` | 201 | 401, 403, 409, 422 |
| DELETE | `/projects/{project_id}/members/{user_id}` | 204 | 401, 403, 404, 409 |
| POST | `/auth/register` | 201 | 409, 422 |
| POST | `/auth/login` | 200 | 401, 422 |
| GET | `/auth/me` | 200 | 401 |
| POST | `/auth/logout` | 204 | |
| GET | `/users` | 200 | 401 |
| GET | `/users/{user_id}` | 200 | 401, 404 |
| GET | `/tasks` | 200 | 401, 422 |
| POST | `/tasks` | 201 | 400, 401, 409, 422 |
| GET | `/tasks/{task_id}` | 200 | 401, 404 |
| PATCH | `/tasks/{task_id}` | 200 | 400, 401, 404, 409, 422 |
| DELETE | `/tasks/{task_id}` | 204 | 401, 404 |

Parametry `GET /tasks`: `status`, `project_id`, `assignee_id`, `limit` (1-100, domyslnie 20), `offset` (domyslnie 0).

Pomocnicze: `GET /`, `GET /health`, dokumentacja `GET /docs`.

### Decyzje projektowe

- Zadanie nalezy do projektu. Relacje wyraza filtr `GET /tasks?project_id=1`, a nie zagniezdzenie `/projects/1/tasks`.
- Zadanie zmieniamy przez PATCH. PUT zostal usuniety.
- Uzytkownicy sa tylko do odczytu. Tworzenie kont wymaga rejestracji (zajecia 8).
- Tytul zadania jest unikalny w obrebie projektu.
- Projektu z zadaniami nie mozna usunac (409).
- Dostep do projektu i jego zadan wynika z czlonkostwa. Brak czlonkostwa w istniejacym projekcie daje 403.
- Projekt tworzy sie z czlonkostwem roli `owner`; wlasciiciel zarzadza czlonkami.
- `401` oznacza brak zalogowanej sesji, a `403` zalogowanego uzytkownika bez wymaganej roli.
- Odwolanie w ciele zadania do nieistniejacego projektu lub uzytkownika to 422, a nie 404.
- Wszystkie bledy maja format Problem Details (RFC 9457).
- Rejestracja wymaga hasla o dlugosci 15-128 znakow; baza przechowuje tylko hash Argon2id.
- Endpointy danych wymagaja logowania; sesja jest przechowywana w ciasteczku HttpOnly, SameSite=Lax i Secure (konfigurowane przez `TASKBOARD_SESSION_COOKIE_SECURE`).
- Wylogowanie usuwa sesje z bazy i usuwa cookie, wiec skopiowany token przestaje dzialac.

## Frontend

| Plik | Odpowiedzialnosc |
|---|---|
| `frontend/index.html` | dokument HTML i punkt montowania aplikacji |
| `frontend/vendor/vue.esm-browser.js` | lokalna, przypieta wersja Vue 3 |
| `frontend/js/main.js` | uruchomienie aplikacji Vue |
| `frontend/js/App.js` | sprawdzanie sesji, stan projektow i zadan oraz formularz |
| `frontend/js/LoginForm.js` | logowanie i rejestracja |
| `frontend/js/TaskItem.js` | prezentacja zadania, zmiana statusu i usuwanie |
| `frontend/js/api.js` | komunikacja HTTP z API |

## Stan projektu

Dane projektow, uzytkownikow i zadan sa przechowywane w PostgreSQL. Schemat
jest tworzony migracjami Alembic, a operacje na danych wykorzystuja sesje
SQLAlchemy i transakcje. Rejestracja kont zapisuje hash hasla, a tabela
`sessions` jest przygotowana do sesji serwerowych.
`app/storage.py` nie jest juz czescia aplikacji.
