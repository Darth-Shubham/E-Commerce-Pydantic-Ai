# ClothStore AI

ClothStore AI is a clothing-store demo with a vanilla JavaScript storefront, a
FastAPI backend, MongoDB persistence, and an AI shopping assistant powered by
Pydantic AI and Groq.

## Features

- Browse products by category and price range; view product details.
- Add products to a guest cart, place orders, and clear the cart.
- Ask the AI assistant to search the product catalog using natural language.
- Manage inventory from the admin page, including image uploads and bulk
  generation of 500 demo products.
- View interactive API documentation and optional request/agent observability
  with Pydantic Logfire.

## Technology

- **Frontend:** HTML, CSS, and native JavaScript modules; no frontend build step.
- **Backend:** FastAPI and Uvicorn.
- **Database:** MongoDB via PyMongo.
- **AI:** Pydantic AI using Groq's `openai/gpt-oss-20b` model.
- **Observability:** Pydantic Logfire (enabled when a token is configured).

## Requirements

- Python 3.13 or newer for the project configuration in `pyproject.toml`.
- A MongoDB instance and its connection URI.
- A Groq API key to use the AI chat endpoint.
- A Pydantic Logfire token is optional.

## Run locally

1. Create a `.env` file in the project root:

   ```dotenv
   MONGO_URI=mongodb+srv://<username>:<password>@<cluster>/<database>
   GROQ_API_KEY=<your-groq-api-key>
   LOGFIRE_TOKEN=<your-logfire-token>
   ```

   `LOGFIRE_TOKEN` may be omitted if Logfire is not needed. Keep credentials
   private and do not commit `.env`.

2. Create and activate a virtual environment, then install dependencies:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

   On macOS or Linux, activate with `source .venv/bin/activate`.

3. Start the application:

   ```bash
   python main.py
   ```

4. Open <http://localhost:8000> for the storefront or
   <http://localhost:8000/docs> for the interactive API documentation.

The backend serves the frontend directly from `Frontend/`. The store does not
require an account: each browser uses a locally stored guest identifier for
its cart and orders. The admin page is also exposed without authentication;
use this demo only in a trusted environment.

## Run with Docker

The included `Dockerfile` builds the app and runs it on port 8000:

```bash
docker build -t clothstore-ai .
docker run --env-file .env -p 8000:8000 clothstore-ai
```

Configure `MONGO_URI` so it points to a MongoDB instance reachable from the
container.

## Main API routes

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/products` | List products; optionally filter with `category`, `min_price`, and `max_price`. |
| `POST` | `/products` | Create a product with multipart form fields and an image upload. |
| `PUT` | `/products/{id}` | Update product fields (multipart form data). |
| `DELETE` | `/products/{id}` | Delete one product. |
| `DELETE` | `/products` | Delete all products. |
| `POST` | `/products/bulk-generate-500` | Insert 500 demo clothing products. |
| `POST` | `/cart/add` | Add an item to a guest cart. |
| `GET` | `/cart/{user_email}` | Retrieve a guest cart. |
| `DELETE` | `/cart/delete/{user_email}/{product_name}` | Remove matching item(s) from a cart. |
| `DELETE` | `/cart/clear/{user_email}` | Clear a guest cart. |
| `POST` | `/orders` | Place an order. |
| `POST` | `/chat` | Send a chat message; returns text or matching catalog products. |

The catalog endpoints and admin operations do not require authentication.
`POST /products` expects `name`, `description`, `price`, and `category`, plus
an image file; `size` and `color` have defaults. Chat requests use JSON such
as `{"message": "Show me men's shirts under 2000"}`.

## Documentation

See the [documentation index](./docs/README.md) for the architecture and
backend, frontend, database, model, and deployment guides.
