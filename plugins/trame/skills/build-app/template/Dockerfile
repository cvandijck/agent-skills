# Apache serves the page, and wslink's launcher starts a process per browser session, as one trame
# process shares its state between all its browsers. Layers run from what changes least to most.
# Pin both images by digest and let Dependabot bump them.
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM public.ecr.aws/docker/library/ubuntu:24.04

# The server never draws, so it needs no OpenGL, but VTK's render window crashes without libX11.
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        apache2 ca-certificates curl libx11-6 python3.12 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_NO_DEV=1 UV_PYTHON=/usr/bin/python3.12 \
    PATH="/app/.venv/bin:$PATH"

# Dependencies in a layer of their own, rebuilt only when uv.lock changes
COPY pyproject.toml uv.lock ./
RUN --mount=from=uv,source=/uv,target=/usr/local/bin/uv \
    --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project

# VTK's browser build, or every new session would download it; and the page, which trame generates.
# Apache serves the build from the package, so the page's own copies go. The browser fetches only
# the 32-bit archive; trame-vtklocal checks that the other files exist, so they can be empty.
RUN python -m trame_vtklocal.wasm download \
    && python -m trame.tools.www --client-type vue3 --output /app/www \
    && rm -r www/__trame_vtklocal_*/wasm* www/__trame_vtklocal_wasm \
    && find .venv/lib/python3.12/site-packages/trame_vtklocal/module/serve/wasm* -type f \
        ! -path '*/wasm32/*/vtk-wasm.tgz' -exec truncate --size 0 {} + \
    && sed -i 's#<title>.*</title>#<title>My App</title>#' www/index.html

COPY . .
RUN --mount=from=uv,source=/uv,target=/usr/local/bin/uv \
    --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

RUN useradd --create-home app
USER app
EXPOSE 8080
ENTRYPOINT ["/app/docker/start.sh"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD curl --fail --silent --output /dev/null http://localhost:8080/ || exit 1
