
from openai import OpenAI
import json


def get_info_on_ball_game(game_name: str):
    ball_games = [
        {
            "name": "篮球 (Basketball)",
            "description": "两队通过投篮得分对抗的球类运动。",
            "team_members": 12,
            "players_on_field": 5,
        },
        {
            "name": "足球 (Football)",
            "description": "两队以将球射入对方球门为目标的球类运动。",
            "team_members": 23,
            "players_on_field": 11,
        },
        {
            "name": "排球 (Volleyball)",
            "description": "两队隔网击球，使球落入对方场地的球类运动。",
            "team_members": 12,
            "players_on_field": 6,
        },
        {
            "name": "棒球 (Baseball)",
            "description": "进攻方击球跑垒，防守方接球阻止得分的球类运动。",
            "team_members": 26,
            "players_on_field": 9,
        },
        {
            "name": "垒球 (Softball)",
            "description": "与棒球相似，使用较大球体且场地较小的球类运动。",
            "team_members": 20,
            "players_on_field": 9,
        },
        {
            "name": "网球 (Tennis)",
            "description": "运动员用球拍击球过网并争夺得分的球类运动。",
            "team_members": 2,
            "players_on_field": 1,
        },
        {
            "name": "羽毛球 (Badminton)",
            "description": "运动员用球拍击打羽毛球过网的球类运动。",
            "team_members": 2,
            "players_on_field": 1,
        },
        {
            "name": "乒乓球 (Table Tennis)",
            "description": "在球台上用球拍击打轻小乒乓球的球类运动。",
            "team_members": 2,
            "players_on_field": 1,
        },
        {
            "name": "橄榄球 (Rugby)",
            "description": "通过传球、跑动和踢球争取达阵得分的球类运动。",
            "team_members": 23,
            "players_on_field": 15,
        },
        {
            "name": "板球 (Cricket)",
            "description": "击球方跑动得分，投球和守备方设法出局的球类运动。",
            "team_members": 16,
            "players_on_field": 11,
        },
        {
            "name": "曲棍球 (Field Hockey)",
            "description": "运动员使用球棍控球并射门得分的球类运动。",
            "team_members": 20,
            "players_on_field": 11,
        },
        {
            "name": "冰球 (Ice Hockey)",
            "description": "运动员在冰面上用球杆击打冰球争取得分的运动。",
            "team_members": 23,
            "players_on_field": 6,
        },
        {
            "name": "手球 (Handball)",
            "description": "运动员用手传球和射门得分的室内团队球类运动。",
            "team_members": 16,
            "players_on_field": 7,
        },
        {
            "name": "水球 (Water Polo)",
            "description": "两队在水上传球并将球射入对方球门的球类运动。",
            "team_members": 13,
            "players_on_field": 7,
        },
        {
            "name": "高尔夫球 (Golf)",
            "description": "运动员用球杆击球，以较少杆数将球打入球洞的运动。",
            "team_members": 1,
            "players_on_field": 1,
        },
    ]

    keyword = game_name.strip().casefold()
    if not keyword:
        return []

    return [
        game for game in ball_games if keyword in game["name"].casefold()
    ]


client = OpenAI()

tools = [{
        "type": "function",
        "function": {
            "name": "get_info_on_ball_game",
            "description": "获取球类比赛的基本信息和人数规模",
            "parameters": {
                "type": "object",
                "properties": {
                    "game_name": {"type": "string"}
                },
                "required": ["latitude"],
                "additionalProperties": False
            },
            "strict": True
        }}]

system_prompt = """
你运行在一个思考、行动/操作、观察、反省/检查和回答的循环. 在循环结束时. 你输出最终的答案.
用“思考”来描述你对问问题的想法.
用“行动/操作“运行你可用的操作之一
”观察“将是运行这些操作的结果.
”反省/检查“是对观察后的结果进行批判性检查，如发现错误进行记录采用调整操作或操作参数来再次进行行动/操作.
”答案“是将反省/检查后确认无误后，将分析观察的结果的结果.
"""

message_history = []
message_history.append({"role": "system", "content": system_prompt})

def get_completion(msg):
    message_history.append(msg)
    response = client.chat.completions.create(
        model="qwen3.8-flash",
        messages=message_history,
        tools=tools
    )
    
    response_dict = dict(response.choices[0].message)
    message_history.append(response_dict)
    return response_dict


def single_agent(query: str):
    max_turns = 100
    current_turns = 1
    next_message = {"role": "user", "content": query}
    while current_turns <= max_turns:
        
        message = get_completion(next_message)
        print(f"模型输出 content : {message['content']}")
        print(f"模型输出 : {message}")
        
        if message['tool_calls']:
            func_call_id = message['tool_calls'][0].id
            func_kwargs = json.loads(message['tool_calls'][0].function.arguments)
            func_result = get_info_on_ball_game(**func_kwargs)
            
            print(f"观察: {func_result}")
            next_message = {"role": "tool", "tool_call_id": func_call_id, "content": str(func_result)}
        else:
            break


if __name__ == '__main__':
    query = "比赛场上，篮球队员人数乘以足球队员。这个结果是多少"
    single_agent(query=query)
    print("")
    