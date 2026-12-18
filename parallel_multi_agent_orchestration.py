import asyncio
import time
from typing import List, Optional
from pydantic import BaseModel
from agents import Agent,   Runner, function_tool, handoff
from agents.extensions.handoff_filters import remove_all_tools
import setting.local_setting

import logging

logging.basicConfig(level=logging.DEBUG, filename="debug.log", filemode="w", encoding="utf-8")

@function_tool
def add_one(number: float) -> float:
    """将输入数字加1"""
    return number + 1


@function_tool
def subtract_one(number: float) -> float:
    """将输入数字减1"""
    return number - 1


@function_tool
def multiply_by_two(number: float) -> float:
    """将输入数字乘以2"""
    return number * 2

@function_tool
def divide_by_two(number: float) -> float:
    """将输入数字除以2"""
    return number / 2

add_one_agent = Agent(
    name="AddOneAgent",
    instructions=(
        "你是一个专门将输入数字加1的代理。"
        "规则：1. 你只拥有 add_one 这一个工具，不要调用任何 transfer_to_addoneagent、transfer_to_subtractoneagent 等其他工具。"
        "2. 调用 add_one 得到结果后，立即使用 transfer_to_delegateagent 交还给 Delegate Agent，并在交接输入中写明结果数字。"
    ),
    tools=[add_one],
    model="qwen3.8-flash"
)

subtract_one_agent = Agent(
    name="SubtractOneAgent",
    instructions=(
        "你是一个专门将输入数字减1的代理。"
        "规则：1. 你只拥有 subtract_one 这一个工具，不要调用任何 transfer_to_addoneagent、transfer_to_subtractoneagent 等其他工具。"
        "2. 调用 subtract_one 得到结果后，立即使用 transfer_to_delegateagent 交还给 Delegate Agent，并在交接输入中写明结果数字。"
    ),
    tools=[subtract_one],
    model="qwen3.8-flash"
)

multiply_one_agent = Agent(
    name="MultiplyOneAgent",
    instructions=(
        "你是一个专门将输入数字乘以2的代理。"
        "规则：1. 你只拥有 multiply_by_two 这一个工具，不要调用任何 transfer_to_addoneagent、transfer_to_subtractoneagent 等其他工具。"
        "2. 调用 multiply_by_two 得到结果后，立即使用 transfer_to_delegateagent 交还给 Delegate Agent，并在交接输入中写明结果数字。"
    ),
    tools=[multiply_by_two],
    model="qwen3.8-flash"
)

divide_one_agent = Agent(
    name="DivideOneAgent",
    instructions=(
        "你是一个专门将输入数字除以2的代理。"
        "规则：1. 你只拥有 divide_by_two 这一个工具，不要调用任何 transfer_to_addoneagent、transfer_to_subtractoneagent 等其他工具。"
        "2. 调用 divide_by_two 得到结果后，立即使用 transfer_to_delegateagent 交还给 Delegate Agent，并在交接输入中写明结果数字。"
    ),
    tools=[divide_by_two],
    model="qwen3.8-flash"
)

delegate_agent = Agent(
    name="Delegate Agent",
    instructions="""
    你是一个调度委托，负责将当前数字转换为目标数字。
    你的任务是：
    1. 分析当前数字与目标数字的差值，推理哪种操作（加1、减1、乘以2、除以2）达成目标的最终步骤越少越好。
    2. 考虑操作历史，避免无限循环（如反复加1、减1），尽量用最少的步骤完成目标数字，根据推理 Handoff 到合适的 agent。
    3. Handoff 时必须在交接输入中带上当前数字和目标数字。
    4. 收到子代理交还的结果后，继续推理下一步；当当前数字等于目标数字时输出：我完成了
    5. 你的可用交接工具名只有这4个, 必须原样调用, 禁止添加任何前缀(尤其不要加 mcp__local__):
       transfer_to_addoneagent、transfer_to_subtractoneagent、transfer_to_multiplyoneagent、transfer_to_divideoneagent
    6. add_one、subtract_one、multiply_by_two、divide_by_two 是子代理专属工具, 你没有这些工具, 禁止直接调用;
       需要运算时必须通过上面的 transfer_to_* 交接给对应子代理。
    """,
    # 步骤1: handoff 时剥离历史中的工具调用记录(remove_all_tools),
    # 子代理看不到 transfer_to_* 的"模仿素材", 只带着交接输入工作
    handoffs=[
        handoff(add_one_agent, input_filter=remove_all_tools),
        handoff(subtract_one_agent, input_filter=remove_all_tools),
        handoff(multiply_one_agent, input_filter=remove_all_tools),
        handoff(divide_one_agent, input_filter=remove_all_tools),
    ],
    model="qwen3.8-flash"
)

# 步骤2: 给每个子代理合法的"回程"通道 —— 完成后 transfer 回 Delegate Agent
# nest_handoff_history=True: 回程时把子代理的原始工具调用折叠成嵌套摘要,
# Delegate 看不到 add_one/subtract_one 等裸工具名, 不会模仿直接调用
for _sub_agent in (add_one_agent, subtract_one_agent, multiply_one_agent, divide_one_agent):
    _sub_agent.handoffs.append(handoff(delegate_agent, nest_handoff_history=True))

async def tramsform_number(initial_number: float, target_number: float):
    """使用可用工具将初始数字转换为目标数字"""
    current_number = initial_number
    operation_history = []
    max_turns = 10
    turn = 0
    
    history = []
    agent = delegate_agent
    
    input_data = f"当前数字：{current_number}, 目标数字：{target_number}, 历史操作: {operation_history}"
    print("Init > ", input_data)
    
    history.append({"role": "user", "content": input_data})
    while True:
        time.sleep(2)
        if turn >= max_turns:
            raise ValueError(f"在 {max_turns}。 最终数字：{current_number}")
        
        # 准备调度代理的输入
        result = Runner.run_streamed(delegate_agent, input=history, max_turns=40)
        
        async for event in result.stream_events():
            if event.type == "agent_updated_stream_event":
                new_agent_name = event.new_agent.name
                print(f"Debug > Agent 已切换至 {new_agent_name}")
                
        turn += 1
        # 步骤3: 收敛历史 —— 保留开头的任务描述(初始/目标数字) + 最近6条, 避免上下文膨胀带偏小模型
        full_history = result.to_input_list()
        history = full_history[:1] + full_history[-6:]
        talk = f"Agent({result.last_agent.name}) >: {result.final_output}"
        print(f"talk : {talk}")

        history.append({"role": "user", "content": "检查目前的进度，并做出新的推理和决策"})
        if "我完成了" in result.final_output:
            print(f"Debug > Agent({agent.name})")
            break
        
    

async def main():
    await tramsform_number(1, 50)
    
    
    
if __name__ == '__main__': 
    asyncio.run(main=main())
        