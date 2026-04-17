"""MCP client for communicating with SIFT server or mock data."""
import json
import asyncio
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from app.config import USE_MOCK_MCP, MCP_SERVER_HOST, MCP_SERVER_PORT
from app.mcp.functions import MCP_FUNCTIONS
from app.mcp.mock_data_loader import MockDataLoader

class MCPClient:
    """Client for MCP server communication."""
    
    def __init__(self, use_mock: bool = USE_MOCK_MCP):
        self.use_mock = use_mock
        self.server_host = MCP_SERVER_HOST
        self.server_port = MCP_SERVER_PORT
        self.mock_loader = MockDataLoader() if use_mock else None
    
    async def call_function(
        self, 
        function_name: str, 
        params: Dict[str, Any],
        case_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Call an MCP function and return structured result."""
        if function_name not in MCP_FUNCTIONS:
            raise ValueError(f"Unknown MCP function: {function_name}")
        
        function_def = MCP_FUNCTIONS[function_name]
        
        # Validate parameters against schema
        try:
            params_schema = function_def["params_schema"]
            if params_schema != dict:
                validated_params = params_schema(**params)
                params = validated_params.dict()
        except Exception as e:
            raise ValueError(f"Invalid parameters for {function_name}: {e}")
        
        if self.use_mock:
            return await self._call_mock_function(function_name, params, case_path)
        else:
            return await self._call_real_function(function_name, params)
    
    async def _call_mock_function(
        self, 
        function_name: str, 
        params: Dict[str, Any],
        case_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Call mock MCP function using pre-recorded data."""
        if not self.mock_loader:
            raise RuntimeError("Mock loader not initialized")
        
        # Add artificial delay to simulate real tool execution
        await asyncio.sleep(0.5)
        
        result = self.mock_loader.get_mock_result(function_name, params, case_path)
        
        # Add metadata
        result["_metadata"] = {
            "function_name": function_name,
            "params": params,
            "mock": True,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return result
    
    async def _call_real_function(
        self, 
        function_name: str, 
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Call real MCP function via network."""
        # For hackathon, this would connect to actual SIFT MCP server
        # For now, raise an error since we're in demo mode
        raise NotImplementedError(
            "Real MCP client not implemented for hackathon. "
            "Set USE_MOCK_MCP=true to use demo data."
        )
    
    def get_function_info(self, function_name: str) -> Dict[str, Any]:
        """Get information about an MCP function."""
        if function_name not in MCP_FUNCTIONS:
            raise ValueError(f"Unknown MCP function: {function_name}")
        
        return MCP_FUNCTIONS[function_name]
    
    def list_functions(self) -> Dict[str, Dict[str, Any]]:
        """List all available MCP functions."""
        return MCP_FUNCTIONS
    
    def get_functions_for_phase(self, phase: str) -> Dict[str, Dict[str, Any]]:
        """Get functions available for a specific investigation phase."""
        return {
            name: info 
            for name, info in MCP_FUNCTIONS.items() 
            if info.get("phase") == phase
        }