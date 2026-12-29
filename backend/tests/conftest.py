"""Tests must not load large models, use the internet or spend the Gemini quota."""

import os

os.environ["EMBEDDING_MODEL"] = ""
os.environ["GEMINI_API_KEY"] = ""
