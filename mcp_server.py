import os

from fastmcp import FastMCP

mcp = FastMCP("MCP Demo")

@mcp.tool
def ls():
    """列出当前目中的文件名"""
    return os.listdir(".")

if __name__ == '__main__':
    mcp.run()