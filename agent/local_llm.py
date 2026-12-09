"""Cliente simples do llama-server com API /v1/chat/completions."""
import json
import urllib.error
import urllib.request

class LocalLLMError(RuntimeError):
    """Erro de comunicação com o motor local."""

class LocalLLM:
    def __init__(self, url, timeout=180):
        self.url = url.rstrip("/")
        self.timeout = timeout

    def _request(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.url + path,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST" if data is not None else "GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:300]
            raise LocalLLMError(f"Servidor local: HTTP {error.code}. {detail}") from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise LocalLLMError(
                "Servidor não encontrado. Inicie o llama-server em " + self.url
            ) from error
        except (ValueError, UnicodeDecodeError) as error:
            raise LocalLLMError("O servidor retornou uma resposta inválida.") from error

    def health(self):
        return self._request("/health")

    def chat(self, model, messages):
        result = self._request("/v1/chat/completions", {
            "model": model,
            "messages": messages,
            "stream": False,
            "temperature": 0.5,
            "max_tokens": 128,
        })
        try:
            content = result["choices"][0]["message"]["content"]
            if isinstance(content, list):
                content = " ".join(p.get("text", "") for p in content if isinstance(p, dict))
            content = content.strip()
            if content:
                return content
        except (KeyError, IndexError, TypeError, AttributeError):
            pass
        raise LocalLLMError("O modelo não retornou uma resposta de texto.")
