"""HTTP client for SEC EDGAR with retry, rate limiting, and config loading."""

import os
import time

import requests

MAX_RETRIES = 3
BASE_BACKOFF = 2
REQUEST_DELAY = 0.5
TIMEOUT = 30


class ConfigError(Exception):
    """Raised when required configuration is missing."""


def load_user_agent(env_path: str | None = None) -> str:
    """Load SEC_USER_AGENT from .env file or environment.

    Resolution order:
    1. SEC_USER_AGENT environment variable (if already set)
    2. .env file at *env_path* (defaults to .env in cwd)

    Raises ConfigError if not found or still contains placeholder text.
    """
    agent = os.environ.get("SEC_USER_AGENT", "").strip()
    if not agent:
        env_path = env_path or os.path.join(os.getcwd(), ".env")
        if os.path.isfile(env_path):
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("SEC_USER_AGENT"):
                        _, _, val = line.partition("=")
                        agent = val.strip().strip('"').strip("'")
                        break
    if not agent or "example.com" in agent:
        raise ConfigError(
            "SEC_USER_AGENT is not configured. "
            "Copy .env.example to .env and set your identity. "
            "See: https://www.sec.gov/os/accessing-edgar-data"
        )
    return agent


def create_session(user_agent: str | None = None, env_path: str | None = None) -> requests.Session:
    """Build a requests.Session configured for SEC EDGAR access."""
    ua = user_agent or load_user_agent(env_path)
    sess = requests.Session()
    sess.headers["User-Agent"] = ua
    ca = os.environ.get("REQUESTS_CA_BUNDLE")
    if ca:
        sess.verify = ca
    return sess


def request_with_retry(
    session: requests.Session,
    method: str,
    url: str,
    **kwargs,
) -> requests.Response:
    """Execute an HTTP request with exponential-backoff retry on transient errors."""
    last_exc: Exception | None = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            resp = session.request(method, url, timeout=TIMEOUT, **kwargs)
            if resp.status_code == 429:
                wait = int(resp.headers.get("Retry-After", BASE_BACKOFF * 2**attempt))
                time.sleep(wait)
                continue
            if resp.status_code >= 500 and attempt < MAX_RETRIES:
                time.sleep(BASE_BACKOFF * 2**attempt)
                continue
            return resp
        except (requests.ConnectionError, requests.Timeout) as e:
            last_exc = e
            if attempt < MAX_RETRIES:
                time.sleep(BASE_BACKOFF * 2**attempt)
    if last_exc:
        raise last_exc
    raise RuntimeError(f"Request to {url} failed after {MAX_RETRIES + 1} attempts")


def throttle() -> None:
    """Sleep for the configured inter-request delay."""
    time.sleep(REQUEST_DELAY)
