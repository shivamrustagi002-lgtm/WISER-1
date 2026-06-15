import os
import json
from groq import Groq
from dotenv import load_dotenv
from typing import Type, TypeVar, List, Dict
from pydantic import BaseModel

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

T = TypeVar("T", bound=BaseModel)

def generate_structured_data(messages: List[Dict[str, str]], model_class: Type[T], retries: int = 1) -> T:
    attempt = 0
    last_error = None
    
    while attempt <= retries:
        try:
            response = client.chat.completions.create(
                messages=messages,
                model="llama-3.3-70b-versatile",
                temperature=0.1,
                # Explicitly requesting JSON mode
                response_format={"type": "json_object"},
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            return model_class(**data)
        except Exception as e:
            last_error = e
            attempt += 1
            if attempt <= retries:
                print(f"Warning: Failed to parse JSON. Retrying... (Attempt {attempt}/{retries})")
            else:
                break
                
    raise Exception(f"Failed to generate structured data after {retries + 1} attempts. Error: {last_error}")

def chat_completion(messages: List[Dict[str, str]]) -> str:
    """Standard chat completion for free-form questions and discussion."""
    try:
        response = client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error communicating with AI: {e}"
