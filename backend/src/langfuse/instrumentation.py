"""
Langfuse instrumentation for observability and tracing.
"""
import os
import time
from typing import Dict, Any, Optional
from datetime import datetime, timedelta, timezone
import requests  # for connectivity ping

# Early load of .env to ensure keys present even if imported before main
try:
    from pathlib import Path
    from dotenv import load_dotenv  # type: ignore
    env_candidate = Path(__file__).parent.parent.parent / '.env'
    if env_candidate.exists():
        load_dotenv(env_candidate)
except Exception:
    pass

print("✅✅✅ LOADING LANGFUSE INSTRUMENTATION (NOVEMBER 13, 2025) ✅✅✅")


class LangfuseInstrumentation:
    """Simple Langfuse wrapper for tracing wellness coach operations with diagnostics."""

    def __init__(self):
        """Initialize Langfuse client."""
        self.enabled = False
        self.secret_key = os.getenv("LANGFUSE_SECRET_KEY")
        self.public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
        # Fallback: some setups provide a single API key
        self.single_api_key = os.getenv("LANGFUSE_API_KEY")
        self.init_mode = None  # 'secret_public' | 'single_key' | 'disabled'
        self.base_url = os.getenv("LANGFUSE_BASE_URL", "http://localhost:3000")
        self.auto_flush = os.getenv("LANGFUSE_AUTO_FLUSH", "true").lower() == "true"
        self.event_count = 0
        self.generation_count = 0
        self.score_count = 0
        self.last_error: Optional[str] = None
        self.last_success_at: Optional[str] = None

        print(f"🔍 Langfuse Initialization Debug:")
        print(f"   - Secret Key: {'SET' if self.secret_key else 'NOT SET'}")
        print(f"   - Public Key: {'SET' if self.public_key else 'NOT SET'}")
        print(f"   - Single API Key: {'SET' if self.single_api_key else 'NOT SET'}")
        print(f"   - Base URL: {self.base_url}")
        print(f"   - Auto Flush: {self.auto_flush}")

        # Try to import langfuse
        try:
            from langfuse import Langfuse  # type: ignore
            print("   - Langfuse package: IMPORTED")

            if self.secret_key and self.public_key:
                # Preferred initialization mode
                try:
                    self.client = Langfuse(secret_key=self.secret_key, public_key=self.public_key, host=self.base_url)
                except TypeError:
                    self.client = Langfuse(secret_key=self.secret_key, public_key=self.public_key, base_url=self.base_url)
                self.enabled = True
                self.init_mode = 'secret_public'
                self.last_success_at = datetime.now(timezone.utc).isoformat()
                print("   - Langfuse client: CREATED (secret/public)")
            elif self.single_api_key:
                # Fallback single-key mode (SDK may allow secret key only)
                try:
                    self.client = Langfuse(secret_key=self.single_api_key, host=self.base_url)
                except TypeError:
                    self.client = Langfuse(secret_key=self.single_api_key, base_url=self.base_url)
                self.enabled = True
                self.init_mode = 'single_key'
                self.last_success_at = datetime.now(timezone.utc).isoformat()
                print("   - Langfuse client: CREATED (single API key)")
            else:
                self.client = None
                self.init_mode = 'disabled'
                print("   ❌ Langfuse DISABLED (no keys provided)")
        except ImportError as e:
            self.client = None
            self.enabled = False
            self.init_mode = 'disabled'
            self.last_error = f"import_error: {e}"
            print(f"   ❌ Langfuse DISABLED (import failed: {e})")
        except Exception as e:
            self.client = None
            self.enabled = False
            self.init_mode = 'disabled'
            self.last_error = f"init_error: {e}"
            print(f"   ❌ Langfuse DISABLED (error: {e})")

        print(f"   → Init Mode: {self.init_mode}\n")

    def _flush_safe(self):
        """Attempt to flush events if supported by SDK."""
        if not self.enabled or not self.client:
            return
        if not self.auto_flush:
            return
        try:
            flush_fn = getattr(self.client, "flush", None)
            if callable(flush_fn):
                flush_fn()
        except Exception as e:
            # Non-critical; record but don't raise
            self.last_error = f"flush_error: {e}"

    def get_status(self) -> Dict[str, Any]:
        """Return diagnostics for Langfuse integration."""
        return {
            "enabled": self.enabled,
            "base_url": self.base_url,
            "secret_set": bool(self.secret_key),
            "public_set": bool(self.public_key),
            "single_api_key_set": bool(self.single_api_key),
            "init_mode": self.init_mode,
            "event_count": self.event_count,
            "generation_count": self.generation_count,
            "score_count": self.score_count,
            "last_error": self.last_error,
            "last_success_at": self.last_success_at,
            "auto_flush": self.auto_flush,
        }

    def ping_server(self, timeout: float = 3.0) -> Dict[str, Any]:
        """Check if Langfuse server is reachable."""
        try:
            resp = requests.get(self.base_url, timeout=timeout)
            return {"reachable": True, "status_code": resp.status_code}
        except Exception as e:
            self.last_error = f"ping_error: {e}"
            return {"reachable": False, "error": str(e)}

    def get_client_capabilities(self) -> Dict[str, Any]:
        """Return a list of available public methods on the client for debugging."""
        if not self.enabled or not self.client:
            return {"enabled": False, "methods": []}
        methods = [m for m in dir(self.client) if not m.startswith("_")]
        return {"enabled": True, "methods": methods}

    def _try_client_trace(self, **kwargs):
        """Try creating a trace using available SDK methods; return (trace_obj or None)."""
        try:
            if hasattr(self.client, "trace"):
                return self.client.trace(**kwargs)
            if hasattr(self.client, "create_trace"):
                return self.client.create_trace(**kwargs)
            if hasattr(self.client, "log_trace"):
                return self.client.log_trace(**kwargs)
        except Exception as e:
            self.last_error = f"client_trace_error: {e}"
        return None

    def _try_client_generation(self, trace_obj, **kwargs) -> bool:
        """Try logging a generation either on trace_obj or directly on client."""
        try:
            if trace_obj is not None and hasattr(trace_obj, "generation"):
                trace_obj.generation(**kwargs)
                return True
        except Exception as e:
            self.last_error = f"trace_generation_method_error: {e}"
        try:
            if hasattr(self.client, "generation"):
                self.client.generation(**kwargs)
                return True
            if hasattr(self.client, "create_generation"):
                self.client.create_generation(**kwargs)
                return True
            if hasattr(self.client, "log_generation"):
                self.client.log_generation(**kwargs)
                return True
        except Exception as e:
            self.last_error = f"client_generation_error: {e}"
        return False

    def _fallback_log_as_generation(self, name: str, input_data: Any, output_data: Any, metadata: Optional[Dict]):
        """If no trace/event API is available, attempt to log via generation API as a last resort."""
        try:
            payload = {
                "name": f"{name}-event",
                "model": "diagnostic",
                "prompt": str(input_data)[:2000] if input_data is not None else name,
                "completion": str(output_data)[:2000] if output_data is not None else "",
                "start_time": datetime.now(timezone.utc),
                "end_time": datetime.now(timezone.utc),
                "metadata": metadata or {},
            }
            ok = self._try_client_generation(None, **payload)
            if ok:
                self.event_count += 1
                self.last_success_at = datetime.now(timezone.utc).isoformat()
                return True
        except Exception as e:
            self.last_error = f"fallback_generation_error: {e}"
        return False

    def trace_event(
        self,
        name: str,
        input_data: Any = None,
        output_data: Any = None,
        metadata: Optional[Dict] = None,
        latency_ms: Optional[float] = None,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        tags: Optional[list] = None,
    ) -> None:
        """
        Log a trace event to Langfuse.

        Args:
            name: Event name
            input_data: Input to the operation
            output_data: Output from the operation
            metadata: Additional metadata
            latency_ms: Latency in milliseconds
            user_id: User identifier
            session_id: Session identifier
            tags: List of tags
        """
        if not self.enabled or not self.client:
            return

        # First try the standard trace API
        trace_obj = self._try_client_trace(
            name=name,
            user_id=user_id,
            session_id=session_id,
            tags=tags,
            metadata=metadata,
            input=input_data,
            output=output_data,
        )
        if trace_obj is not None:
            self.event_count += 1
            self.last_success_at = datetime.now(timezone.utc).isoformat()
            print(f"✅ Langfuse: Logged event '{name}' via trace API")
            self._flush_safe()
            return

        # Try an 'event' style API on the client
        try:
            if hasattr(self.client, "event"):
                self.client.event(
                    name=name,
                    user_id=user_id,
                    session_id=session_id,
                    metadata=metadata,
                    input=input_data,
                    output=output_data,
                    tags=tags,
                )
                self.event_count += 1
                self.last_success_at = datetime.now(timezone.utc).isoformat()
                print(f"✅ Langfuse: Logged event '{name}' via event API")
                self._flush_safe()
                return
            if hasattr(self.client, "create_event"):
                self.client.create_event(
                    name=name,
                    user_id=user_id,
                    session_id=session_id,
                    metadata=metadata,
                    input=input_data,
                    output=output_data,
                    tags=tags,
                )
                self.event_count += 1
                self.last_success_at = datetime.now(timezone.utc).isoformat()
                print(f"✅ Langfuse: Logged event '{name}' via create_event API")
                self._flush_safe()
                return
            if hasattr(self.client, "log_event"):
                self.client.log_event(
                    name=name,
                    user_id=user_id,
                    session_id=session_id,
                    metadata=metadata,
                    input=input_data,
                    output=output_data,
                    tags=tags,
                )
                self.event_count += 1
                self.last_success_at = datetime.now(timezone.utc).isoformat()
                print(f"✅ Langfuse: Logged event '{name}' via log_event API")
                self._flush_safe()
                return
        except Exception as e:
            self.last_error = f"client_event_error: {e}"

        # Fallback: log as a generation to get visibility
        if self._fallback_log_as_generation(name, input_data, output_data, metadata):
            print(f"✅ Langfuse: Logged event '{name}' via generation fallback")
            self._flush_safe()
            return

        print(f"⚠️  Warning: Failed to log event '{name}' to Langfuse. last_error={self.last_error}")

    def trace_generation(
        self,
        name: str,
        model: str,
        prompt: str,
        completion: str,
        latency_ms: float,
        metadata: Optional[Dict] = None,
        session_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> None:
        """
        Trace an LLM generation event.
        """
        if not self.enabled or not self.client:
            return

        # Try creating a trace first
        trace_obj = self._try_client_trace(
            name=name,
            user_id=user_id,
            session_id=session_id,
            tags=["generation", "llm", name.split('.')[-1]],
            metadata=metadata,
        )
        payload = {
            "name": f"{name}-generation",
            "model": model,
            "prompt": prompt,
            "completion": completion,
            "start_time": datetime.now(timezone.utc) - timedelta(milliseconds=latency_ms),
            "end_time": datetime.now(timezone.utc),
            "metadata": metadata,
        }
        ok = self._try_client_generation(trace_obj, **payload)
        if ok:
            self.generation_count += 1
            self.last_success_at = datetime.now(timezone.utc).isoformat()
            print(f"✅ Langfuse: Logged generation '{name}'")
            self._flush_safe()
            return

        # If we cannot create generation, at least record as event fallback
        self._fallback_log_as_generation(name, prompt, completion, metadata)
        print(f"⚠️  Fallback: Logged generation '{name}' as event")

    def score_generation(
        self,
        trace_id: str,
        name: str,
        value: float,
        comment: Optional[str] = None
    ) -> None:
        """
        Add a score to a trace.
        """
        if not self.enabled or not self.client:
            return

        try:
            self.client.score(
                trace_id=trace_id,
                name=name,
                value=value,
                comment=comment
            )
            self.score_count += 1
            self.last_success_at = datetime.now(timezone.utc).isoformat()
            print(f"✅ Langfuse: Logged score '{name}' for trace {trace_id}")
            self._flush_safe()
        except Exception as e:
            self.last_error = f"score_generation_error: {e}"
            print(f"⚠️  Warning: Failed to log score to Langfuse: {e}")

    def trace_node_execution(
        self,
        node_name: str,
        input_data: Dict,
        output_data: Dict,
        latency_ms: float,
        session_id: Optional[str] = None,
    ) -> None:
        """
        Trace a LangGraph node execution.

        Args:
            node_name: Name of the node
            input_data: Node inputs
            output_data: Node outputs
            latency_ms: Execution latency
            session_id: Session identifier
        """
        self.trace_event(
            name=f"node.{node_name}",
            input_data=input_data,
            output_data=output_data,
            latency_ms=latency_ms,
            session_id=session_id,
            tags=["langgraph_def", "node", node_name],
        )

    def send_test_trace(self, label: str = "diagnostic") -> Dict[str, Any]:
        """Send a diagnostic test trace to verify connectivity."""
        if not self.enabled or not self.client:
            self.last_error = "not_enabled"
            return {"status": "disabled", "error": self.last_error}
        try:
            # attempt a simple event
            self.trace_event(name=f"test.{label}", input_data={"ping": "pong"}, output_data={"ok": True}, tags=["test"])
            # return a refreshed status snapshot including last_error, counts
            status = self.get_status()
            return {"status": "ok", **status}
        except Exception as e:
            self.last_error = f"test_trace_error: {e}"
            return {"status": "error", "error": str(e), **self.get_status()}


# Global instance
_langfuse_instance = None


def get_langfuse() -> LangfuseInstrumentation:
    """Get or create global Langfuse instance."""
    global _langfuse_instance
    if _langfuse_instance is None:
        _langfuse_instance = LangfuseInstrumentation()
    return _langfuse_instance


class TraceContext:
    """Context manager for timing operations."""

    def __init__(self, name: str, session_id: Optional[str] = None):
        self.name = name
        self.session_id = session_id
        self.start_time = None
        self.input_data = None
        self.output_data = None
        self.metadata = {}

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        latency_ms = (time.time() - self.start_time) * 1000
        if exc_type is None:
            get_langfuse().trace_event(
                name=self.name,
                input_data=self.input_data,
                output_data=self.output_data,
                metadata=self.metadata,
                latency_ms=latency_ms,
                session_id=self.session_id,
            )
        else:
            self.metadata["error"] = str(exc_val)
            get_langfuse().trace_event(
                name=f"{self.name}.error",
                input_data=self.input_data,
                metadata=self.metadata,
                latency_ms=latency_ms,
                session_id=self.session_id,
                tags=["error"],
            )
