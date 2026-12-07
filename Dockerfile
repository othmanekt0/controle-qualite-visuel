FROM python:3.11-slim AS build
WORKDIR /source
COPY . .
RUN python -m pip wheel --no-deps --wheel-dir /wheel .

FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 CQ_BASE_LOTS=/data/rapports.sqlite3
COPY --from=build /wheel/ /wheel/
RUN python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.8.0+cpu torchvision==0.23.0+cpu \
 && python -m pip install /wheel/*.whl \
 && useradd --create-home --uid 10001 controle \
 && mkdir /data && chown controle:controle /data
WORKDIR /home/controle
USER controle
VOLUME ["/data"]
EXPOSE 8012
ENTRYPOINT ["controle-qualite"]
CMD ["api", "--host", "0.0.0.0", "--port", "8012"]
