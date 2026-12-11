from __future__ import annotations

import logging

import uvicorn

from .config import load_from_environ
from .http import build_http_app
from .logging import create_logger
from .server import build_server


def main() -> None:
    settings = load_from_environ()
    logger = create_logger(settings.log_level)
    server = build_server(settings)
    if settings.mcp_transport == "http":
        app = build_http_app(settings, server)
        logger.info(
            "starting HTTP transport",
            extra={"host": settings.mcp_http_host, "port": settings.mcp_http_port},
        )
        uvicorn.run(
            app,
            host=settings.mcp_http_host,
            port=settings.mcp_http_port,
            log_config=None,
            access_log=False,
        )
        return
    server.run("stdio")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
