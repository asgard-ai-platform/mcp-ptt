"""Step 1: validate selected connector runtime and auth mode."""

from config.settings import PTT_CONNECTOR, PTT_PASSWORD, PTT_USERNAME


def test_connection() -> bool:
    if PTT_CONNECTOR == "pyptt":
        try:
            import PyPtt  # noqa: F401
        except Exception as exc:
            print(f"PyPtt import failed: {exc}")
            return False
        print("Connector: pyptt")
    else:
        print("Connector: web")

    if PTT_USERNAME == "guest" and PTT_PASSWORD == "":
        print("Guest mode enabled.")
    else:
        print(f"Credential mode enabled for user '{PTT_USERNAME}'.")
    return True


if __name__ == "__main__":
    ok = test_connection()
    raise SystemExit(0 if ok else 1)
