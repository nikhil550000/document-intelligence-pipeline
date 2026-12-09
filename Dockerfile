# Two images from one file. `worker` has no OCR and no machine learning
# libraries, which keeps it small. `scan-worker` adds Docling and its models, and
# takes only the uploads that have no text layer.
FROM python:3.13.17-slim AS base

COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/uv

WORKDIR /app
# Compiled once here, so a worker does not compile at every start.
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
ENV PATH="/app/.venv/bin:$PATH"
# Not root, so a library going wrong on a contract cannot change the installed code.
RUN useradd --no-create-home docintel

# The dependencies first: they change less often than the code, so these layers
# are built again only when the lock file changes. Each `uv sync` keeps its
# downloads in a build cache, outside the image, which they would double.
COPY pyproject.toml uv.lock ./


FROM base AS worker
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-install-project
COPY README.md LICENSE ./
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev
# A worker reads the model prices; the rest of a run's configuration is in
# the run's row.
COPY configs/prices.toml ./configs/prices.toml
USER docintel
CMD ["docintel", "worker"]


FROM base AS scan-worker
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --group docling --no-install-project
# The models are part of the image, so a worker downloads nothing when it starts.
ENV DOCLING_ARTIFACTS_PATH=/app/models
RUN docling-tools models download --output-dir /app/models layout tableformer
# RapidOCR's models are published on modelscope.cn alone, which does not always
# answer, so they come from a copy beside the code, checked against the hashes
# RapidOCR itself pins for them.
COPY --from=ocr-models *.onnx /app/models/RapidOcr/
RUN cd /app/models/RapidOcr && sha256sum --check --strict <<EOF
e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c  ch_ppocr_mobile_v2.0_cls_mobile.onnx
090f04abcd9d9a7498bc4ebf677e4cb9bdce1fe4197ddb7e529f1ef44e1ff94f  PP-OCRv6_det_small.onnx
6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884  PP-OCRv6_rec_small.onnx
EOF
COPY README.md LICENSE ./
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --group docling
COPY configs/prices.toml ./configs/prices.toml
USER docintel
CMD ["docintel", "worker", "--scans"]
