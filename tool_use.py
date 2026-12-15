from agents import Agent, Runner, function_tool
import asyncio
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


agent = Agent(
    name="dww 的 AI助手",
    instructions="你是一名AI 助手，用中文来和我对话",
    tools=[get_weather]
)


async def main():
    result = await Runner.run(agent, "")
    print(f"答： {result.final_output}")
    
    
    
if __name__ == '__main__':
    asyncio.run(main=main())