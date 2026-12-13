"""Adapter base class and registry.

Each data broker has a YAML config (in adapters/) plus an optional Python
adapter module. The YAML describes the opt-out channel (web form, email,
URL with fields); the Python adapter implements the actual removal logic
for brokers that need scripted interaction.
"""
from __future__ import annotations

import abc
import importlib.util
import os
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class OptOutRequest:
    """Normalized input passed to an adapter for one person."""
    full_name: str
    email: Optional[str] = None
    phones: list[str] = field(default_factory=list)
    addresses: list[dict] = field(default_factory=list)  # {street, city, state, zip, country}
    date_of_birth: Optional[str] = None
    ssn_last4: Optional[str] = None
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptOutResult:
    status: str  # "completed", "failed", "needs_manual"
    message: str = ""
    confirmation_url: Optional[str] = None
    manual_steps: Optional[str] = None


class BrokerAdapter(abc.ABC):
    """Base class for data broker removal adapters."""

    slug: str = ""

    @abc.abstractmethod
    def request_removal(self, request: OptOutRequest) -> OptOutResult:
        """Attempt removal. Implementations must not raise; return OptOutResult."""
        ...

    def supports(self, request: OptOutRequest) -> bool:
        """Return False if this adapter cannot handle the given PII set."""
        return True


class URLFormAdapter(BrokerAdapter):
    """Generic adapter for brokers with a simple opt-out URL + form fields.

    The YAML config provides:
      opt_out_url: "https://example.com/optout"
      method: GET|POST
      field_map:  {adapter_field: pii_field}
    """

    def __init__(self, config: dict):
        self.config = config
        self.slug = config.get("slug", "")

    def request_removal(self, request: OptOutRequest) -> OptOutResult:
        import requests

        url = self.config.get("opt_out_url")
        if not url:
            return OptOutResult(status="needs_manual", message="No opt-out URL configured")

        method = self.config.get("method", "POST").upper()
        field_map = self.config.get("field_map", {})
        payload = self._build_payload(request, field_map)

        try:
            if method == "GET":
                resp = requests.get(url, params=payload, timeout=30)
            else:
                resp = requests.post(url, data=payload, timeout=30)
            resp.raise_for_status()
            return OptOutResult(status="completed", message=f"Submitted to {self.slug}")
        except Exception as exc:
            return OptOutResult(status="failed", message=f"Request failed: {exc}")

    @staticmethod
    def _build_payload(request: OptOutRequest, field_map: Dict[str, str]) -> dict:
        payload = {}
        for adapter_field, pii_field in field_map.items():
            val = getattr(request, pii_field, None)
            if val is not None:
                payload[adapter_field] = val if isinstance(val, str) else str(val)
        # Include address fields flattened if mapped
        for adapter_field, pii_field in field_map.items():
            if pii_field == "addresses" and request.addresses:
                addr = request.addresses[0]
                for k, v in addr.items():
                    payload[f"{adapter_field}_{k}"] = v
        return payload


def load_adapter(config: dict) -> BrokerAdapter:
    """Instantiate the right adapter for a broker config dict."""
    adapter_type = config.get("adapter_type", "url_form")
    if adapter_type == "url_form":
        return URLFormAdapter(config)
    # Try loading a custom Python adapter module
    module_path = config.get("adapter_module")
    if module_path and os.path.exists(module_path):
        spec = importlib.util.spec_from_file_location("custom_adapter", module_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore
        cls = getattr(mod, "Adapter", None)
        if cls:
            return cls(config)  # type: ignore
    # Fallback: URL form
    return URLFormAdapter(config)