from agents import Agent, Runner
from pydantic import BaseModel

import setting.local_setting
import asyncio

class Data(BaseModel):
    name: str
    gender: str
    age: int
    deeds: str
    
    
agent = Agent(
    name="AI助手",
    instructions="你是一个AI 助手，使用中文进行对话",
    output_type=Data
)

async def main():
    result = await Runner.run(agent, "介绍一位名人")
    
    obj: Data = result.final_output
    print(f"姓名： {obj.name} \n 年龄：{obj.age} \n 性别： {obj.gender} \n 事迹：{obj.deeds}")
    
    print(result.to_input_list)
    

if __name__ == '__main__':
    asyncio.run(main=main())