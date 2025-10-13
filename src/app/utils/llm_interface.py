import os
import shutil
import subprocess
import requests
import json


def query_ollama(prompt: str, model: str = "llama3.2:3b") -> str:
    dev_mock = os.getenv("DEV_MOCK_LLM", "0").lower() in ("1", "true", "yes")
    
    # Check if we're in Docker (Ollama container available) or local setup
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # If in Docker, use HTTP API
    if "ollama" in ollama_base_url or os.getenv("DOCKER_ENVIRONMENT"):
        return query_ollama_http(prompt, model, ollama_base_url)
    
    # Otherwise, try local ollama command
    ollama_path = shutil.which("ollama")
    if not ollama_path:
        msg = (
            "[ERRO] O comando 'ollama' não foi encontrado no PATH.\n"
            "Instale o cliente Ollama e assegure que 'ollama' está disponível no PATH,\n"
            "ou defina a variável de ambiente DEV_MOCK_LLM=1 para usar uma resposta mock durante o desenvolvimento."
        )
        if dev_mock:
            return f"[MOCK] Resposta simulada para o prompt: {prompt[:200]}"
        return msg

    try:
        result = subprocess.run(
            [ollama_path, "run", model],
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if result.returncode != 0:
            stderr = result.stderr.decode("utf-8", errors="ignore").strip()
            return f"[ERRO] Ollama retornou código {result.returncode}: {stderr}"

        output = result.stdout.decode("utf-8", errors="ignore").strip()
        return output
    except FileNotFoundError:
        return (
            "[ERRO] Não foi possível executar 'ollama' — ficheiro não encontrado."
        )
    except Exception as e:
        return f"[ERRO] Falha ao consultar o modelo: {e}"


def query_ollama_http(prompt: str, model: str, base_url: str) -> str:
    """Query Ollama using HTTP API (for Docker environments)"""
    try:
        # First, check if Ollama is available
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        if response.status_code != 200:
            return f"[ERRO] Ollama não está disponível em {base_url}"
        
        # Check if model exists
        available_models = response.json().get("models", [])
        model_names = [m.get("name", "") for m in available_models]
        
        if not any(model in name for name in model_names):
            return f"[ERRO] Modelo '{model}' não encontrado. Modelos disponíveis: {', '.join(model_names)}"
        
        # Generate response
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(
            f"{base_url}/api/generate", 
            json=payload, 
            timeout=60
        )
        
        if response.status_code != 200:
            return f"[ERRO] Ollama API retornou erro {response.status_code}: {response.text}"
        
        result = response.json()
        return result.get("response", "[ERRO] Resposta vazia do modelo")
        
    except requests.exceptions.ConnectionError:
        return f"[ERRO] Não foi possível conectar ao Ollama em {base_url}. Verifique se o serviço está a correr."
    except requests.exceptions.Timeout:
        return "[ERRO] Timeout ao consultar o modelo Ollama."
    except Exception as e:
        return f"[ERRO] Falha ao consultar Ollama via HTTP: {e}"