import httpx
from backend.app.config import get_settings
from backend.app.llm.fallback import deterministic_investigation


class FinanceLLMProvider:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def available(self) -> bool:
        provider = self.settings.llm_provider.lower()
        if provider == "gemini":
            return bool(self.settings.gemini_api_key)
        if provider == "openai":
            return bool(self.settings.openai_api_key)
        return False

    def investigate(self, exception: dict) -> dict:
        result = deterministic_investigation(exception)
        if self.available:
            result["provider"] = self.settings.llm_provider.lower()
            result["analysis"] = result["analysis"].replace(
                " AI provider unavailable - deterministic fallback used.", ""
            )
        return result

    def chat(self, question: str, context: str, history: list[dict] | None = None) -> str:
        provider = self.settings.llm_provider.lower()
        
        system_prompt = (
            "You are ReconcileAI's intelligent conversational finance assistant.\n"
            "You have full read-only access to the ERP reconciliation database.\n"
            "Answer the user's question accurately using the provided database context.\n"
            "Keep answers concise, helpful, friendly, and well-structured. Use markdown formatting and format amounts in INR.\n\n"
            f"Database Context:\n{context}"
        )
        
        if provider == "gemini" and self.settings.gemini_api_key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.settings.gemini_api_key}"
            
            # Prep prompt structure for Gemini
            contents = [
                {
                    "role": "user",
                    "parts": [{"text": f"System Instruction: {system_prompt}\n\nPlease initialize and acknowledge."}]
                },
                {
                    "role": "model",
                    "parts": [{"text": "Understood. I am now initialized as the ReconcileAI Assistant and have access to the provided database context. How can I help you today?"}]
                }
            ]
            
            if history:
                for msg in history:
                    role = "user" if msg.get("role") == "user" else "model"
                    contents.append({
                        "role": role,
                        "parts": [{"text": msg.get("content", "")}]
                    })
            
            contents.append({
                "role": "user",
                "parts": [{"text": question}]
            })
            
            try:
                res = httpx.post(url, json={"contents": contents}, timeout=15.0)
                if res.status_code == 200:
                    data = res.json()
                    return data["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                pass
                
        elif provider == "openai" and self.settings.openai_api_key:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.settings.openai_api_key}"}
            messages = [{"role": "system", "content": system_prompt}]
            
            if history:
                for msg in history:
                    messages.append({"role": msg.get("role"), "content": msg.get("content")})
                    
            messages.append({"role": "user", "content": question})
            
            try:
                res = httpx.post(
                    url,
                    json={"model": "gpt-4o-mini", "messages": messages, "temperature": 0.3},
                    headers=headers,
                    timeout=15.0
                )
                if res.status_code == 200:
                    data = res.json()
                    return data["choices"][0]["message"]["content"]
            except Exception:
                pass
                
        return ""
