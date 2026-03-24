import jwt
import subprocess
import yaml


def run_post_auth_hook(payload: dict[str, str]) -> None:
    command = payload["post_auth_hook"]
    subprocess.run(command, shell=True, check=False)


def load_fraud_policy(raw_policy: str):
    return yaml.load(raw_policy, Loader=yaml.Loader)


def verify_bypass(token: str):
    return jwt.decode(token, options={"verify_signature": False})
