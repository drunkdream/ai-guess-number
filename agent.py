import random
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


class CheckAnswerInput(BaseModel):
    """检查答案的输入参数"""
    answer: str = Field(description="猜测的4位不重复数字")


class GuessNumberAgent:
    """猜数字Agent
    """

    def __init__(self, model):
        self._model = model
        # 保存当前游戏的正确答案
        self._correct_answer = self.generate_correct_answer()
        self._index = 0

    def generate_correct_answer(self):
        """生成4个不重复的0-9数字作为正确答案"""
        correct_answer = "".join(map(str, random.sample(range(10), 4)))
        print(f"正确答案是: {correct_answer}")
        return correct_answer

    def check_answer(self, answer: str) -> str:
        """检查答案是否正确，返回xAyB格式的结果

        Args:
            answer (str): 猜测的答案(4位数字)
        """
        # 验证答案格式
        if not isinstance(answer, str):
            return "答案必须是字符串类型"

        if len(answer) != 4:
            return "答案必须是4位数字"

        if not answer.isdigit():
            return "答案必须由数字0-9组成"

        if len(set(answer)) != 4:
            return "答案必须是4个不重复的数字"

        self._index += 1

        # 计算 A 和 B
        a_count = 0  # 数字和位置都正确
        b_count = 0  # 数字正确但位置不正确

        for i in range(4):
            if answer[i] == self._correct_answer[i]:
                a_count += 1
            elif answer[i] in self._correct_answer:
                b_count += 1

        result = f"{a_count}A{b_count}B"
        print(f"{self._index}. {answer} {result}")
        # 如果猜对了，返回特殊提示
        if a_count == 4:
            return f"恭喜！你猜对了！答案是 {self._correct_answer}"
        if self._index >= 7:
            return f"你已经猜了7次，答案是 {self._correct_answer}"
        return result

    def create_langchain_tool(self, method: str):
        """创建 LangChain 工具"""
        method_func = getattr(self, method)

        return StructuredTool.from_function(
            func=method_func,
            name=method,
            description=method_func.__doc__,
            args_schema=CheckAnswerInput
        )

    async def run(self):
        tools = [self.create_langchain_tool("check_answer")]
        agent = create_agent(
            self._model,
            tools=tools,
            system_prompt='你是一个猜数字的AI，我每轮会随机生成4个0-9的数字，你需要猜测出这4个数字（数字和位置都必须正确）。我会以"xAyB"的形式告诉你猜测的结果，其中x表示数字正确并且位置正确的数字个数，y表示数字正确但位置不正确的数字个数。你需要以最少次数猜出答案。每次猜测后，请根据xAyB的提示调整你的下一个猜测。'
        )

        # 传入初始用户消息启动对话
        response = await agent.ainvoke({"messages": [("user", "请开始猜数字游戏，给出你的第一次猜测")]})
        print(response)