FROM python:3.15-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/

# Use the (same) system Python across both stages
ENV UV_PYTHON_DOWNLOADS=0
# Precompile python at container build time
ENV UV_COMPILE_BYTECODE=1
# Shut up uv warnings about being unable to hard link from cache to working dir
ENV UV_LINK_MODE=copy

ENV PYTHONOPTIMIZE=1

WORKDIR /app

# First, grab just the deps metadata.
COPY .python-version pyproject.toml uv.lock /app/

# Use that to install our dependencies first, to improve build caching
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-editable

# Then, grab our actual code
COPY . /app

# And pull our own code into the venv.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable


FROM python:3.15-slim

ENV PYTHONOPTIMIZE=1

# Since we installed into the venv, that's all we need at this point!
# We're not even keeping uv around, it did all we needed it to do.
COPY --from=builder /app/.venv /app/.venv

# Run the application via its venv-bootstrapping runner script.
# see src/gcp_alert2discord/server.py for what that does.
CMD ["/app/.venv/bin/gcp-alert2discord"]

