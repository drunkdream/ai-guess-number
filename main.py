import argparse
import asyncio
import os
import sys
from langchain.chat_models import init_chat_model
from agent import GuessNumberAgent


async def main():
    parser = argparse.ArgumentParser(description="AI猜数字游戏")
    parser.add_argument(
        "--llm-base-url",
        type=str,
        default=os.environ.get("LLM_BASE_URL"),
        help="LLM API的base URL"
    )
    parser.add_argument(
        "--llm-api-key",
        type=str,
        default=os.environ.get("LLM_API_KEY"),
        help="LLM API的访问密钥"
    )
    parser.add_argument(
        "--llm-model-name",
        type=str,
        default=os.environ.get("LLM_MODEL_NAME"),
        help="使用的LLM模型名称"
    )

    args = parser.parse_args()
    if not all([args.llm_base_url, args.llm_api_key, args.llm_model_name]):
        print(f"LLM API配置不完整，请检查LLM_BASE_URL、LLM_API_KEY、LLM_MODEL_NAME环境变量")
        return -1

    model = init_chat_model(
        model_provider="openai",
        model=args.llm_model_name,
        base_url=args.llm_base_url,
        api_key=args.llm_api_key
    )

    # 创建AI智能体
    agent = GuessNumberAgent(model)

    # 启动对话
    print("开始AI猜数字游戏！")
    print("AI将尝试猜出4个不重复的0-9数字，以xAyB格式反馈结果。")

    await agent.run()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
