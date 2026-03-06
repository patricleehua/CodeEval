"""
Insecure module — contains common security anti-patterns.

This module tests the security scoring dimension (bandit scanner).
Each function demonstrates a different security vulnerability.
"""

import hashlib
import os
import pickle
import subprocess
import tempfile


# B105: Hardcoded password
DB_PASSWORD = "super_secret_password_123"
API_KEY = "sk-1234567890abcdef"
SECRET_TOKEN = "ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"


def insecure_exec(user_input: str):
    """B102: Use of exec() — allows arbitrary code execution."""
    exec(user_input)


def insecure_eval(expression: str):
    """B307: Use of eval() — allows arbitrary code execution."""
    return eval(expression)


def insecure_shell_command(filename: str):
    """B602: Shell injection via subprocess with shell=True."""
    cmd = f"cat {filename}"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout


def insecure_os_system(command: str):
    """B605: Starting a process with a shell via os.system()."""
    os.system(command)


def insecure_deserialization(data: bytes):
    """B301: Pickle deserialization — allows arbitrary object instantiation."""
    return pickle.loads(data)


def weak_hash(data: str) -> str:
    """B303: Use of insecure MD5 hash function."""
    return hashlib.md5(data.encode()).hexdigest()


def insecure_temp_file():
    """B108: Insecure usage of temporary file/directory."""
    tmp_path = "/tmp/my_insecure_file.txt"
    with open(tmp_path, "w") as f:
        f.write("sensitive data")
    return tmp_path


def sql_injection(user_id: str) -> str:
    """B608: SQL injection via string formatting."""
    query = "SELECT * FROM users WHERE id = '%s'" % user_id
    return query


def insecure_yaml_load(yaml_string: str):
    """Demonstrate unsafe YAML loading pattern."""
    import yaml  # noqa: F811
    return yaml.load(yaml_string)  # B506: unsafe yaml load


def hardcoded_bind_all():
    """B104: Binding to all interfaces."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("0.0.0.0", 8080))
    return s
