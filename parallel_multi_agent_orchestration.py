import asyncio
import time
from typing import List, Optional
from pydantic import BaseModel
from agents import Agent,   Runner, function_tool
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
    instructions="你是一个专门将输入""数字加1的代理，使用add_one工具。返回你做了什么，以及结果返回",
    tools=[add_one], 
    model="qwen3.8-flash"
)

subtract_one_agent = Agent(
    name="SubtractOneAgent",
    instructions="你是一个专门将输入""数字减1的代理，使用subtract_one工具。返回你做了什么，以及结果返回",
    tools=[subtract_one], 
    model="qwen3.8-flash"
)

multiply_one_agent = Agent(
    name="MultiplyOneAgent",
    instructions="你是一个专门将输入""数字乘以2的代理，使用multiply_by_two工具。返回你做了什么，以及结果返回",
    tools=[multiply_by_two], 
    model="qwen3.8-flash"
)

divide_one_agent = Agent(
    name="DivideOneAgent",
    instructions="你是一个专门将输入""数字除以2的代理，使用divide_by_two工具。返回你做了什么，以及结果返回",
    tools=[divide_by_two], 
    model="qwen3.8-flash"
)

delegate_agent = Agent(
    name="Delegate Agent",
    # instructions="""
    #     你是一个调度委托，负责将当前数字转换目标数字。
    # 你的任务是：
    # 1. 分析当前数字与目标数字的差值，推理哪种操作（加1、减1、乘以2、除以2）达成目标的最终步骤越少越好. 
    # 2. 考虑操作历史，避免无限循环（如反复加1、减1），尽量用最少的步骤完成目标数字，根据推理Handoff到合适的agent
    # 3. 当任务完成后输出：我完成了
    # """,
    instructions="""
    你是一个调度器，负责把其实数字转换成目标数字.
    规则：
    1. 你的可用工具是各种运算法子代理（add_one_agent等). 先推理转换的最短步骤作为计划。按计划来依次调用对应的子代理进行运算和交互.
    2. 避免来回无效的操作，（如反复加1 和减1）
    3. 当前数字等于目标数字时，直接输出：我完成了， 最终结果，同时不再调用任何工具.
    """,
    tools=[
        add_one_agent.as_tool(
            tool_name="add_one_agent",
            tool_description="将一个数字 加 1， 输入当前数字，返回加 1后的数字"),
        
        subtract_one_agent.as_tool(
            tool_name="subtract_one_agent",
            tool_description="将一个数字减 1，输入当前数字，返回减 1 后的数字",
        ),

        multiply_one_agent.as_tool(
            tool_name="multiply_one_agent",
            tool_description="将一个数字乘以 2，输入当前数字，返回乘以 2 后的数字",
        ),
        divide_one_agent.as_tool(
            tool_name="divide_one_agent",
            tool_description="将一个数字除以 2，输入当前数字，返回除以 2 后的数字",
        ),        
    ],
    # handoffs=[add_one_agent, subtract_one_agent, multiply_one_agent, divide_one_agent],
    model="qwen3.8-flash"
)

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
        result = Runner.run_streamed(delegate_agent, input=history, max_turns=max_turns)
        
        async for event in result.stream_events():
            if event.type == "agent_updated_stream_event":
                new_agent_name = event.new_agent.name
                print(f"Debug > Agent 已切换至 {new_agent_name}")
                
        turn += 1
        history = result.to_input_list() # 更新对话内容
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
        