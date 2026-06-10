"""MCP tool tests."""
from src.mcp.tools import ToolRegistry
from src.mcp.server import MCPServer

class TestToolRegistry:
    def test_list(self):
        r = ToolRegistry()
        assert len(r.list_tools()) > 0

class TestMCPServer:
    def test_session(self):
        s = MCPServer()
        sid = s.create_session("test")
        assert sid is not None
