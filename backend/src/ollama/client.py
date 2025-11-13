print("✅✅✅ LOADING OLLAMA CLIENT (NOVEMBER 13, 2025) ✅✅✅")

"""
Ollama client for local LLM inference.
"""
import os
import json
from typing import Dict, Any, Optional, Iterator
import requests


class OllamaClient:
    """Client for interacting with local Ollama API."""

    def __init__(self, base_url: Optional[str] = None):
        """
        Initialize Ollama client.

        Args:
            base_url: Base URL for Ollama API
        """
        self.base_url = base_url or os.getenv("OLLAMA_API_URL", "http://localhost:11434")

    def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
        stream: bool = False,
        format: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate completion from Ollama model.

        Args:
            model: Model name
            prompt: Prompt text
            system: System message
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            stream: Whether to stream response
            format: Response format (e.g., "json") - tells Ollama to enforce JSON structure

        Returns:
            Response dictionary with 'text' field
        """
        print("!!!!!!!!!! OLLAMA GENERATE CALLED !!!!!!!!!!!")
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "temperature": temperature,
            "num_predict": max_tokens,
            "stream": stream,
        }

        if system:
            payload["system"] = system

        if format:
            payload["format"] = format

        try:
            if stream:
                return self._generate_streaming(url, payload)
            else:
                print(f"🔄 [OllamaClient] Calling model: {model} with payload:\n{json.dumps(payload, indent=2)}")
                response = requests.post(url, json=payload, timeout=120)
                print(f"🔍 [OllamaClient] Received response with status: {response.status_code}")
                response.raise_for_status()

                try:
                    data = response.json()
                    print(f"✅ [OllamaClient] Successfully parsed JSON response.")
                    if "error" in data:
                        print(f"❌ [OllamaClient] Ollama API returned an error: {data['error']}")
                        return {"text": "", "error": data["error"]}

                    full_text = data.get("response", "")
                    print(f"📝 [OllamaClient] Full response text received: {full_text}")
                    return {"text": full_text.strip(), "model": model, "done": data.get("done", False)}

                except json.JSONDecodeError as e:
                    print(f"❌ [OllamaClient] Failed to parse JSON response: {e}\nRaw text: {response.text}")
                    return {"text": "", "error": f"JSON parse error: {e}"}
        except requests.exceptions.RequestException as e:
            print(f"❌ [OllamaClient] Request failed: {e}")
            return {"text": "", "error": str(e)}

    def _generate_streaming(self, url: str, payload: Dict) -> Iterator[str]:
        """Handle streaming response."""
        response = requests.post(url, json=payload, stream=True, timeout=120)
        response.raise_for_status()

        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode("utf-8"))
                    if "response" in data:
                        yield data["response"]
                except json.JSONDecodeError:
                    continue

    def chat(
        self,
        model: str,
        messages: list,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> Dict[str, Any]:
        """
        Chat completion using Ollama.

        Args:
            model: Model name
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens

        Returns:
            Response dictionary
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }

        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()

            result = response.json()
            return {
                "text": result.get("message", {}).get("content", ""),
                "model": model,
                "done": True,
            }
        except requests.exceptions.RequestException as e:
            return {
                "text": "",
                "error": str(e),
                "model": model,
                "done": True,
            }

    def list_models(self) -> list:
        """List available models."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("models", [])
        except requests.exceptions.RequestException:
            return []

    def pull_model(self, model: str) -> bool:
        """
        Pull/download a model.

        Args:
            model: Model name to pull

        Returns:
            True if successful
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model},
                timeout=300,
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException:
            return False
