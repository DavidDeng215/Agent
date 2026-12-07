在demo_react_agent.py 文件中生成一个函数。作用是基于参数对内部数组内容进行查询。后续将作为openai tool call调用
函数名: get_info_on_ball_game(game_name:str). 
内容: 
* 含了有一个数组
* 数组中静态编写了一些系列关于球类运动的结构。其字典结构包含主要的参数：name(str)、description(str)、team_members(int)、players_on_field(int).
* 并且提供一个基于game_name 参数对 以上这个数据 name的模糊查询功能. 查询到后将整个字段进行函数返回.
* 约束：team_members 一定大于等于 players_on_field
* 数组只要是体育运动的球类
