import asyncio
 
from agents import Agent, Runner
 
import setting.local_setting
 
agent_a = Agent(
     name="AI 助手",
     instructions="你是一个友好的AI 助手，使用中文进行问答",
)

agent_b = Agent(
    name="AI 助手",
    instructions="对前一个 Agent 回答进行扩展补充"
)

async def main():
    result = await Runner.run(agent_a, "月亮围绕地球，还是地球围绕太阳")
    result_agent_str = result.final_output
    print(f"agent_a : {result_agent_str}")
    
    result = await Runner.run(agent_b, result_agent_str)
    result_agent_str = result.final_output
    print(f"agent_b : {result_agent_str}")
    
    

if __name__ == '__main__':
    asyncio.run(main=main())