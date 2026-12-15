from agents import Agent, RawResponsesStreamEvent, RunItemStreamEvent, Runner
from openai.types.responses import ResponseOutputText
from typing import cast

import setting.local_setting
import asyncio

agent = Agent(name="AI 助手", instructions="你是一个demo AI助手，尽可能使用中文来进行问答. 如碰到专业名词依旧可以保留英文")

async def main():
    result = Runner.run_streamed(agent, "你自己瞎编一个中国故事，至少50字")
    
    async for event in result.stream_events():
        if isinstance(event, RawResponsesStreamEvent):
            if event.data.type == "raw_response_event":
                print(event.data.output, end="", flush=True)
            elif event.data.type == "raw_response_event":
                print(f"\033[90m{event.data.delta}\033[0m", end="", flush=True)
                
        if isinstance(event, RunItemStreamEvent):
            if event.type == "run_item_stream_event":
                print(f"content : {event.item.type}")
                if event.item.type == "message_output_item":
                    if isinstance(event.item.raw_item.content[0], ResponseOutputText):
                        print(f"{event.item.raw_item.content[0].text}")
                # print(f"event : {event}")
            
        # print(event)
    print(f"agent 输出： {result.final_output}")
    # 一边生成 一遍输出.
    
    
    
if __name__ == '__main__':
    asyncio.run(main())