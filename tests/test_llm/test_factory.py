"""Tests for configuration loading."""

import os
from pathlib import Path

from ai_docgen.config import AppConfig, LLMConfig, load_config


def test_default_config():
    """Test that default config loads without errors."""
    config = AppConfig()
    assert config.llm.provider == "openai"
    assert config.llm.model == "gpt-4o"
    assert config.llm.temperature == 0.3
    assert config.rag.chunking.chunk_size == 1000
    assert config.rag.retriever.top_k == 5
    assert config.output.format == "all"


def test_load_config_from_yaml(tmp_path):
    """Test loading config from a YAML file."""
    yaml_file = tmp_path / "test.yaml"
    yaml_file.write_text(
        "llm:\n"
        "  provider: ollama\n"
        "  model: mistral\n"
        "  temperature: 0.5\n"
    )
    config = load_config(config_path=yaml_file)
    assert config.llm.provider == "ollama"
    assert config.llm.model == "mistral"
    assert config.llm.temperature == 0.5


def test_load_config_with_overrides(tmp_path):
    """Test that CLI overrides take precedence."""
    yaml_file = tmp_path / "test.yaml"
    yaml_file.write_text("llm:\n  provider: openai\n")
    config = load_config(
        config_path=yaml_file,
        overrides={"llm": {"provider": "anthropic", "model": "claude"}},
    )
    assert config.llm.provider == "anthropic"
    assert config.llm.model == "claude"


def test_config_env_override():
    """Test that environment variables override YAML defaults."""
    os.environ["AIDOCS_LLM__PROVIDER"] = "ollama"
    try:
        config = AppConfig()
        assert config.llm.provider == "ollama"
    finally:
        del os.environ["AIDOCS_LLM__PROVIDER"]


def test_llm_config_schema():
    """Verify LLM config structure."""
    config = AppConfig()
    assert hasattr(config.llm, "openai")
    assert hasattr(config.llm, "anthropic")
    assert hasattr(config.llm, "ollama")
    assert config.llm.openai.api_key_env == "OPENAI_API_KEY"
    assert config.llm.anthropic.api_key_env == "ANTHROPIC_API_KEY"
    assert config.llm.ollama.base_url == "http://localhost:11434"
