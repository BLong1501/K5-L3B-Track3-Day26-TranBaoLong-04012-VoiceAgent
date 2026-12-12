"""Smoke test phần Pipecat: dựng service và context mà không cần mạng hay mic.

Fail ở đây thường do (1) đổi provider mà chưa cập nhật services.py, hoặc
(2) nâng version Pipecat làm đổi API.
"""

from __future__ import annotations

import pytest

from voice_agent.config import load_config
from voice_agent.prompts import build_system_prompt
from voice_agent.services import build_llm, build_stt, build_tts, build_vad
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler


def test_bot_module_imports():
    import voice_agent.bot as bot

    assert callable(bot.bot)


@pytest.mark.parametrize(
    ("overrides", "stt_cls", "llm_cls", "tts_cls"),
    [
        ({}, "OpenAISTTService", "OpenAILLMService", "OpenAIRealtimeTTSService"),
        (
            {
                "LLM_PROVIDER": "anthropic",
                "ANTHROPIC_API_KEY": "sk-ant-test",
                "STT_PROVIDER": "deepgram",
                "DEEPGRAM_API_KEY": "dg-test",
                "STT_MODEL": "",
                "TTS_PROVIDER": "cartesia",
                "CARTESIA_API_KEY": "ck-test",
                "TTS_MODEL": "",
                "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121",
            },
            "DeepgramSTTService",
            "AnthropicLLMService",
            "CartesiaTTSService",
        ),
    ],
)
def test_service_factory(base_env, overrides, stt_cls, llm_cls, tts_cls):
    cfg = load_config({**base_env, **overrides})
    cfg.validate()
    assert type(build_stt(cfg)).__name__ == stt_cls
    assert type(build_llm(cfg, build_system_prompt(cfg))).__name__ == llm_cls
    assert type(build_tts(cfg)).__name__ == tts_cls
    assert build_vad(cfg) is not None


def test_openai_compatible_base_url(base_env):
    cfg = load_config({**base_env, "LLM_BASE_URL": "http://localhost:11434/v1"})
    llm = build_llm(cfg, "x")
    assert "localhost:11434" in str(llm._client.base_url)


@pytest.mark.parametrize(
    ("extra", "expected_host"),
    [
        ({"ANTHROPIC_BASE_URL": "https://proxy.example.com"}, "proxy.example.com"),
        (
            {
                "ANTHROPIC_BASE_URL": "https://proxy.example.com",
                "LLM_BASE_URL": "https://gateway.example.org",
            },
            "gateway.example.org",
        ),
    ],
)
def test_anthropic_base_url(base_env, extra, expected_host):
    """Proxy tương thích Anthropic: LLM_BASE_URL ưu tiên hơn ANTHROPIC_BASE_URL."""
    env = {**base_env, "LLM_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "sk-ant-test", **extra}
    cfg = load_config(env)
    assert expected_host in cfg.anthropic_base_url()
    assert expected_host in str(build_llm(cfg, "x")._client.base_url)


def test_anthropic_base_url_ignored_for_openai_llm(base_env):
    cfg = load_config({**base_env, "LLM_BASE_URL": "http://localhost:11434/v1"})
    assert cfg.anthropic_base_url() == ""


def test_tool_registers_on_llm(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    llm = build_llm(cfg, "x")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))
    assert llm.has_function(SEARCH_KNOWLEDGE)
    assert knowledge_tool_schema().name == SEARCH_KNOWLEDGE


async def test_tool_handler_returns_result(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    captured = {}

    class Params:
        arguments = {"query": "câu hỏi"}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_knowledge_handler(kb, cfg)(Params())
    assert captured["found"] is True


def test_system_prompt_enforces_voice_and_grounding(base_env):
    prompt = build_system_prompt(load_config({**base_env, "AGENT_NAME": "Mai"}))
    assert "Mai" in prompt
    assert SEARCH_KNOWLEDGE in prompt
    assert "markdown" in prompt


def test_system_prompt_forbids_refusing_before_tool_call(base_env):
    """Đo thật: Haiku hay tự từ chối khi chưa gọi tool, nên prompt phải cấm điều đó."""
    prompt = build_system_prompt(load_config(base_env))
    assert "Không bao giờ từ chối khi chưa gọi tool" in prompt
    assert "found=false" in prompt


def test_latency_observer_wired_into_bot():
    import inspect

    import voice_agent.bot as bot

    source = inspect.getsource(bot.run_bot)
    assert "UserBotLatencyObserver" in source
    assert "on_latency_measured" in source


def test_system_prompt_ignores_injected_context(base_env):
    """Đo thật (phiên 3bd85479): proxy chèn ngày giờ vào ngữ cảnh, bot đã đọc giờ cho người dùng."""
    prompt = build_system_prompt(load_config(base_env))
    assert "ngày giờ hiện tại" in prompt


def test_system_prompt_forbids_text_before_tool_and_negative_claims():
    from voice_agent.config import AgentConfig
    from voice_agent.prompts import build_system_prompt

    prompt = build_system_prompt(AgentConfig())
    assert "không\n   nói gì trước khi gọi tool" in prompt
    assert "không được khẳng định điều ngược lại" in prompt
    assert "vẫn gọi tool rồi từ chối" in prompt
