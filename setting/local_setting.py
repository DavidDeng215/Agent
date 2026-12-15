import os

from openai import AsyncOpenAI

# from agents.models import openai_provider

from agents import (
    set_default_openai_api,
    set_default_openai_client,
    set_tracing_disabled
)

client = AsyncOpenAI(
    # base_url = os.environ["OPENAI_BASE_URL"],
    # api_key = os.environ["OPENAI_API_KEY"]
)

# 使用自定义 客户端
set_default_openai_client(client=client, use_for_tracing=False)
# 使用兼容的API 模式
set_default_openai_api("chat_completions")
# 禁用OpenAI 的跟踪服务
set_tracing_disabled(disabled=True)

# 修改默认模型名称.
# openai_provider.DEFAULT_MODEL = "qwen3.8-flash"