"""
functions/executor.py
---------------------
Executes generated functions — mock mode for demo, live mode for production.
"""

import json
from typing import Any, Dict

import httpx
from rich.console import Console
from agents.models import CXAgentConfig, FunctionDefinition

console = Console()


class FunctionExecutor:
    def __init__(self, agent_config: CXAgentConfig, base_url: str = "", mock: bool = True):
        self.config   = agent_config
        self.base_url = base_url.rstrip("/")
        self.mock     = mock
        self._fn_map  = {fn.name: fn for fn in agent_config.functions}

    def execute(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if function_name not in self._fn_map:
            raise KeyError(f"Function '{function_name}' not found. Available: {list(self._fn_map.keys())}")
        fn = self._fn_map[function_name]
        if self.mock:
            return self._mock(fn, arguments)
        return self._live(fn, arguments)

    def list_functions(self):
        return list(self._fn_map.keys())

    def _mock(self, fn: FunctionDefinition, arguments: Dict[str, Any]) -> Dict[str, Any]:
        console.print(f"[dim][MOCK] {fn.name}({json.dumps(arguments, default=str)})[/dim]")
        if fn.mock_response:
            return fn.mock_response
        return {"status": "success", "function": fn.name, "args": arguments}

    def _live(self, fn: FunctionDefinition, arguments: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{fn.endpoint}"
        with httpx.Client(timeout=10.0) as client:
            if fn.method == "GET":
                r = client.get(url, params=arguments)
            else:
                r = client.post(url, json=arguments)
            r.raise_for_status()
            return r.json()
