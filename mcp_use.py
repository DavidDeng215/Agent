import asyncio
from agents import Agent, Runner, function_tool
from agents.mcp import MCPServerStdio
import requests


url = "https://api.open-meteo.com/v1/forecast"

@function_tool
def get_weather(latitude, longitude):
    """根据指定的坐标获取目的地温度的摄氏度"""
    response = requests.get(url=url, params={
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
    })
    data = response.json()
    return f"{data['current']['temperature_2m']}℃"


async def main():
    async with MCPServerStdio(
        name="这是一个mcp demo",
        params= {
            "command": "python",
            "args": ["mcp_server.py"]
        }
    ) as mcp_server:
        agent = Agent(
            name="dww 的 AI助手",
            instructions="你是一名AI 助手，用中文来和我对话",
            tools=[get_weather],
            mcp_servers=[mcp_server]
        )
        result = await Runner.run(agent, "查看当前目录的文件明细和个数")
        print(f"result : {result.final_output}")
        


if __name__ == '__main__':
    asyncio.run(main())