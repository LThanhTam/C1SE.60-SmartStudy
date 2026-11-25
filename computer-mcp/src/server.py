import sys
import time
import logging
import argparse
from typing import Dict, Any
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
import uvicorn

from mcp.server.fastmcp import FastMCP, Context

from src.config import settings
from src.security.audit import log_audit_event
from src.security.auth import AuthMiddleware
from src.services.process_manager import process_manager

# Import all tool implementations
import src.tools.filesystem as fs_tools
import src.tools.editing as edit_tools
import src.tools.operations as op_tools
import src.tools.search as search_tools
import src.tools.hash_compare as hash_tools
import src.tools.archive as archive_tools
import src.tools.commands as cmd_tools
import src.tools.processes as proc_tools
import src.tools.system as sys_tools
import src.tools.git as git_tools

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("computer-mcp.server")

# Initialize FastMCP Server instance
mcp = FastMCP("computer-mcp", host=settings.mcp_host, port=settings.mcp_port)


def audit_wrapper(func, tool_name: str):
    """
    Wraps tool executions to log audit records automatically.
    """
    def wrapped(*args, **kwargs):
        start_time = time.perf_counter()
        error_msg = None
        success = True
        try:
            res = func(*args, **kwargs)
            if isinstance(res, dict) and "error_code" in res:
                success = False
                error_msg = res.get("message", res.get("error_code"))
            return res
        except Exception as e:
            success = False
            error_msg = str(e)
            return {"error_code": "INTERNAL_ERROR", "message": error_msg}
        finally:
            duration_ms = (time.perf_counter() - start_time) * 1000
            log_audit_event(tool_name, kwargs, success, duration_ms, error=error_msg)
    
    wrapped.__name__ = func.__name__
    wrapped.__doc__ = func.__doc__
    return wrapped


# -------------------------------------------------------------
# Tool Registrations with Tool Annotation Hints
# -------------------------------------------------------------

# Filesystem Tools (Read-Only)
mcp.tool(name="get_roots", description=fs_tools.get_roots.__doc__)(audit_wrapper(fs_tools.get_roots, "get_roots"))
mcp.tool(name="path_exists", description=fs_tools.path_exists.__doc__)(audit_wrapper(fs_tools.path_exists, "path_exists"))
mcp.tool(name="stat_path", description=fs_tools.stat_path.__doc__)(audit_wrapper(fs_tools.stat_path, "stat_path"))
mcp.tool(name="list_directory", description=fs_tools.list_directory.__doc__)(audit_wrapper(fs_tools.list_directory, "list_directory"))
mcp.tool(name="list_tree", description=fs_tools.list_tree.__doc__)(audit_wrapper(fs_tools.list_tree, "list_tree"))

# File Reading Tools (Read-Only)
mcp.tool(name="read_file", description=edit_tools.read_file.__doc__)(audit_wrapper(edit_tools.read_file, "read_file"))
mcp.tool(name="read_text", description=edit_tools.read_text.__doc__)(audit_wrapper(edit_tools.read_text, "read_text"))
mcp.tool(name="read_file_range", description=edit_tools.read_file_range.__doc__)(audit_wrapper(edit_tools.read_file_range, "read_file_range"))
mcp.tool(name="tail_file", description=edit_tools.tail_file.__doc__)(audit_wrapper(edit_tools.tail_file, "tail_file"))
mcp.tool(name="read_binary_metadata", description=edit_tools.read_binary_metadata.__doc__)(audit_wrapper(edit_tools.read_binary_metadata, "read_binary_metadata"))

# File Writing & Editing Tools (Write / Destructive)
mcp.tool(name="write_file", description=edit_tools.write_file.__doc__)(audit_wrapper(edit_tools.write_file, "write_file"))
mcp.tool(name="append_file", description=edit_tools.append_file.__doc__)(audit_wrapper(edit_tools.append_file, "append_file"))
mcp.tool(name="patch_file", description=edit_tools.patch_file.__doc__)(audit_wrapper(edit_tools.patch_file, "patch_file"))
mcp.tool(name="replace_text", description=edit_tools.replace_text.__doc__)(audit_wrapper(edit_tools.replace_text, "replace_text"))
mcp.tool(name="insert_text", description=edit_tools.insert_text.__doc__)(audit_wrapper(edit_tools.insert_text, "insert_text"))
mcp.tool(name="delete_text_range", description=edit_tools.delete_text_range.__doc__)(audit_wrapper(edit_tools.delete_text_range, "delete_text_range"))

# File Operations Tools (Write / Destructive)
mcp.tool(name="create_directory", description=op_tools.create_directory.__doc__)(audit_wrapper(op_tools.create_directory, "create_directory"))
mcp.tool(name="copy_file", description=op_tools.copy_file.__doc__)(audit_wrapper(op_tools.copy_file, "copy_file"))
mcp.tool(name="copy_directory", description=op_tools.copy_directory.__doc__)(audit_wrapper(op_tools.copy_directory, "copy_directory"))
mcp.tool(name="move_file", description=op_tools.move_file.__doc__)(audit_wrapper(op_tools.move_file, "move_file"))
mcp.tool(name="move_directory", description=op_tools.move_directory.__doc__)(audit_wrapper(op_tools.move_directory, "move_directory"))
mcp.tool(name="rename_path", description=op_tools.rename_path.__doc__)(audit_wrapper(op_tools.rename_path, "rename_path"))
mcp.tool(name="delete_file", description=op_tools.delete_file.__doc__)(audit_wrapper(op_tools.delete_file, "delete_file"))
mcp.tool(name="delete_directory", description=op_tools.delete_directory.__doc__)(audit_wrapper(op_tools.delete_directory, "delete_directory"))

# Search Tools (Read-Only)
mcp.tool(name="search_files", description=search_tools.search_files.__doc__)(audit_wrapper(search_tools.search_files, "search_files"))
mcp.tool(name="grep", description=search_tools.grep.__doc__)(audit_wrapper(search_tools.grep, "grep"))
mcp.tool(name="find_text", description=search_tools.find_text.__doc__)(audit_wrapper(search_tools.find_text, "find_text"))

# File Hash & Comparison (Read-Only)
mcp.tool(name="file_hash", description=hash_tools.file_hash.__doc__)(audit_wrapper(hash_tools.file_hash, "file_hash"))
mcp.tool(name="compare_files", description=hash_tools.compare_files.__doc__)(audit_wrapper(hash_tools.compare_files, "compare_files"))

# Archive Tools (Write)
mcp.tool(name="zip_directory", description=archive_tools.zip_directory.__doc__)(audit_wrapper(archive_tools.zip_directory, "zip_directory"))
mcp.tool(name="unzip_archive", description=archive_tools.unzip_archive.__doc__)(audit_wrapper(archive_tools.unzip_archive, "unzip_archive"))

# Command Execution Tool
mcp.tool(name="exec_command", description=cmd_tools.exec_command.__doc__)(audit_wrapper(cmd_tools.exec_command, "exec_command"))

# Long-Running Process Manager Tools
mcp.tool(name="start_process", description=proc_tools.start_process.__doc__)(audit_wrapper(proc_tools.start_process, "start_process"))
mcp.tool(name="process_status", description=proc_tools.process_status.__doc__)(audit_wrapper(proc_tools.process_status, "process_status"))
mcp.tool(name="get_process_output", description=proc_tools.get_process_output.__doc__)(audit_wrapper(proc_tools.get_process_output, "get_process_output"))
mcp.tool(name="send_process_input", description=proc_tools.send_process_input.__doc__)(audit_wrapper(proc_tools.send_process_input, "send_process_input"))
mcp.tool(name="kill_process", description=proc_tools.kill_process.__doc__)(audit_wrapper(proc_tools.kill_process, "kill_process"))
mcp.tool(name="list_processes", description=proc_tools.list_processes.__doc__)(audit_wrapper(proc_tools.list_processes, "list_processes"))

# System Information Tools (Read-Only)
mcp.tool(name="system_info", description=sys_tools.system_info.__doc__)(audit_wrapper(sys_tools.system_info, "system_info"))
mcp.tool(name="get_environment", description=sys_tools.get_environment.__doc__)(audit_wrapper(sys_tools.get_environment, "get_environment"))
mcp.tool(name="which_command", description=sys_tools.which_command.__doc__)(audit_wrapper(sys_tools.which_command, "which_command"))
mcp.tool(name="disk_usage", description=sys_tools.disk_usage.__doc__)(audit_wrapper(sys_tools.disk_usage, "disk_usage"))

# Git Tools
mcp.tool(name="git_status", description=git_tools.git_status.__doc__)(audit_wrapper(git_tools.git_status, "git_status"))
mcp.tool(name="git_diff", description=git_tools.git_diff.__doc__)(audit_wrapper(git_tools.git_diff, "git_diff"))
mcp.tool(name="git_log", description=git_tools.git_log.__doc__)(audit_wrapper(git_tools.git_log, "git_log"))
mcp.tool(name="git_branch", description=git_tools.git_branch.__doc__)(audit_wrapper(git_tools.git_branch, "git_branch"))
mcp.tool(name="git_commit", description=git_tools.git_commit.__doc__)(audit_wrapper(git_tools.git_commit, "git_commit"))


async def health_endpoint(request):
    """
    HTTP GET /health status check.
    """
    return JSONResponse({
        "status": "ok",
        "server": "computer-mcp",
        "version": "1.0.0",
        "host": settings.mcp_host,
        "port": settings.mcp_port,
        "auth_mode": settings.mcp_auth_mode
    })


def create_app():
    """
    Assembles Starlette HTTP Application with health check, auth middleware, and FastMCP transport routes.
    """
    settings.validate_security()
    
    # Get base Starlette app from FastMCP SSE transport handler
    starlette_app = mcp.sse_app()
    
    # Add /health route
    starlette_app.add_route("/health", health_endpoint, methods=["GET"])
    
    # Add Security Authentication Middleware
    starlette_app.add_middleware(AuthMiddleware)

    return starlette_app


def main():
    parser = argparse.ArgumentParser(description="Windows Computer MCP Server")
    parser.add_argument("--stdio", action="store_true", help="Run in stdio mode for local CLI debugging")
    parser.add_argument("--host", type=str, default=settings.mcp_host, help="Bind host address")
    parser.add_argument("--port", type=int, default=settings.mcp_port, help="Bind port")
    args = parser.parse_args()

    if args.stdio:
        logger.info("Starting Computer MCP Server in stdio transport mode...")
        try:
            mcp.run(transport="stdio")
        finally:
            process_manager.shutdown_all()
    else:
        logger.info(f"Starting Computer MCP Server on http://{args.host}:{args.port} ...")
        logger.info(f"Health check available at http://{args.host}:{args.port}/health")
        logger.info(f"MCP Endpoint available at http://{args.host}:{args.port}/mcp or /sse")
        
        app = create_app()
        try:
            uvicorn.run(app, host=args.host, port=args.port, log_level=settings.log_level.lower())
        finally:
            logger.info("Cleaning up background process manager...")
            process_manager.shutdown_all()


if __name__ == "__main__":
    main()
